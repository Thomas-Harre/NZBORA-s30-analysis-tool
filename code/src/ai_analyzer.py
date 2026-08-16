"""AI-powered legal case analysis using Claude API."""
import json
import logging
from typing import Dict, Optional, Any
from anthropic import Anthropic
import time
from datetime import datetime
import re

logger = logging.getLogger(__name__)

class LegalCaseAnalyzer:
    """Handles AI analysis of legal cases using Claude API."""
    
    def __init__(self, api_key: str, model: str = "claude-sonnet-4-20250514",
                 max_retries: int = 3, max_tokens: int = 16000,
                 temperature: float = 0.0, schema_version: str = "1.0"):
        self.client = Anthropic(api_key=api_key)
        self.model = model
        self.max_retries = max_retries
        # v2 emits per-factor quotes and a verbatim citation list, so the v1
        # ceiling of 4000 tokens truncates long appellate judgments.
        self.max_tokens = max_tokens
        # Deterministic by default. v1 ran at 0.1, which bought nothing and
        # made the extraction non-reproducible.
        self.temperature = temperature
        self.schema_version = schema_version
        
    def analyze_case(self, case_text: str, prompt_template: str) -> Optional[Dict[str, Any]]:
        """
        Analyze a legal case using Claude API.
        
        Args:
            case_text: The extracted text from the legal document
            prompt_template: The analysis prompt template
            
        Returns:
            Structured case analysis as dictionary, or None if analysis fails
        """
        if not case_text or not case_text.strip():
            logger.error("Empty case text provided for analysis")
            return None
            
        try:
            # Prepare the prompt with case text
            full_prompt = prompt_template.format(case_text=case_text)
            
            # Attempt analysis with retries
            for attempt in range(self.max_retries):
                try:
                    logger.info(f"Attempting case analysis (attempt {attempt + 1}/{self.max_retries})")
                    
                    # A retry at temperature 0 with an identical prompt reproduces
                    # the identical malformed output, so the first attempt's
                    # failure would simply repeat. Name the fault on retry.
                    prompt = full_prompt
                    if attempt > 0:
                        prompt += (
                            "\n\n---\nIMPORTANT: a previous attempt at this extraction "
                            "returned malformed JSON and could not be parsed. The usual "
                            "cause is an unescaped double quote inside a string value, "
                            "where a passage quoted from the judgment itself contains "
                            "quotation marks. Escape every double quote inside a string "
                            "as \\\" , or reproduce the judgment's internal quotation "
                            "marks as single quotes. Do not otherwise change the content "
                            "of the extraction. Return only valid, parseable JSON."
                        )

                    response = self.client.messages.create(
                        model=self.model,
                        max_tokens=self.max_tokens,
                        temperature=self.temperature,
                        messages=[
                            {
                                "role": "user",
                                "content": prompt
                            }
                        ]
                    )

                    # Extract JSON from response
                    result = self._extract_json_from_response(response.content[0].text)

                    if result:
                        meta = result.setdefault("analysis_metadata", {})
                        meta["processed_date"] = datetime.now().isoformat()
                        meta["model_used"] = self.model
                        meta["attempt_number"] = attempt + 1
                        meta["schema_version"] = result.get("schema_version", "1.0")
                        meta["temperature"] = self.temperature
                        meta["stop_reason"] = getattr(response, "stop_reason", None)

                        # The model's own reported confidence. PRESERVED, never overwritten.
                        # In schema v1 this was silently discarded and replaced by a
                        # completeness ratio; see _compute_completeness_score.
                        model_conf = meta.get("extraction_confidence")
                        if model_conf is None:
                            model_conf = meta.get("confidence_score")
                        meta["model_reported_confidence"] = model_conf

                        # Field-completeness ratio. This is NOT an accuracy estimate and
                        # must not be used as a review trigger on its own: it measures how
                        # many fields were populated, so a judgment that genuinely engaged
                        # few s30 factors scores low despite being extracted correctly.
                        meta["completeness_score"] = self._compute_completeness_score(result)

                        # Retained under the old key for backward compatibility with v1
                        # tooling, but it now carries the model's figure, not completeness.
                        meta["confidence_score"] = model_conf

                        if getattr(response, "stop_reason", None) == "max_tokens":
                            logger.warning("Response hit max_tokens - output may be truncated")

                        logger.info(
                            "Analysed case (model confidence=%s, completeness=%s)",
                            model_conf, meta["completeness_score"]
                        )
                        return result
                    else:
                        logger.warning(f"Failed to extract valid JSON from response (attempt {attempt + 1})")
                        
                except Exception as e:
                    logger.error(f"API call failed (attempt {attempt + 1}): {str(e)}")
                    if attempt < self.max_retries - 1:
                        time.sleep(2 ** attempt)  # Exponential backoff
                    
            logger.error("All analysis attempts failed")
            return None
            
        except Exception as e:
            logger.error(f"Error in analyze_case: {str(e)}")
            return None
    
    @staticmethod
    def _repair_json(json_str: str, max_fixes: int = 60) -> Optional[Dict[str, Any]]:
        """Parse JSON, repairing the errors this task actually produces.

        Schema 2.0 asks for verbatim quotation from judgments, and judgments are
        full of quotation marks. The dominant failure is therefore an unescaped
        double quote inside a string value - the model reproduces `he said "no"`
        without escaping, and the parser stops with "Expecting ',' delimiter".

        Rather than guess at the whole document, this drives repairs off the
        parser's own reported error position: escape the offending quote, try
        again, repeat. Also handles raw control characters inside strings and
        trailing commas. Returns None if it cannot be salvaged.
        """
        s = json_str
        for _ in range(max_fixes):
            try:
                return json.loads(s)
            except json.JSONDecodeError as e:
                pos = e.pos
                if pos is None or pos >= len(s):
                    return None
                msg = e.msg

                if "Expecting ',' delimiter" in msg or "Expecting ':' delimiter" in msg:
                    # The parser stopped just after a quote that terminated a
                    # string early. Walk back to it and escape it.
                    i = s.rfind('"', 0, pos)
                    if i <= 0 or s[i - 1] == "\\":
                        return None
                    s = s[:i] + '\\"' + s[i + 1:]
                    continue

                if "Invalid control character" in msg:
                    ch = s[pos]
                    s = s[:pos] + {"\n": "\\n", "\r": "\\r", "\t": "\\t"}.get(ch, " ") + s[pos + 1:]
                    continue

                if "Expecting property name" in msg or "Expecting value" in msg:
                    # Most often a trailing comma before } or ]
                    j = s.rfind(",", 0, pos)
                    if j > 0 and not s[j + 1:pos].strip():
                        s = s[:j] + s[j + 1:]
                        continue
                    return None

                return None
        return None

    def _extract_json_from_response(self, response_text: str) -> Optional[Dict[str, Any]]:
        """Extract and validate JSON from Claude's response."""
        try:
            # Strip a markdown fence if present, then take the outermost braces
            text = re.sub(r"^\s*```(?:json)?\s*|\s*```\s*$", "", response_text.strip())
            json_match = re.search(r'\{.*\}', text, re.DOTALL)

            if not json_match:
                logger.error("No JSON found in response")
                return None

            json_str = json_match.group(0)
            try:
                parsed_json = json.loads(json_str)
            except json.JSONDecodeError as e:
                logger.warning(f"JSON parse failed ({e.msg} at char {e.pos}); attempting repair")
                parsed_json = self._repair_json(json_str)
                if parsed_json is None:
                    logger.error("JSON repair failed")
                    logger.error(f"Problematic JSON string (first 500 chars): {json_str[:500]}")
                    return None
                logger.info("JSON repaired successfully")

            # Basic validation of required structure
            if self._validate_case_structure(parsed_json):
                return parsed_json
            else:
                logger.error("JSON structure validation failed")
                return None
                
        except json.JSONDecodeError as e:
            logger.error(f"JSON parsing error: {str(e)}")
            logger.error(f"Problematic JSON string (first 500 chars): {json_str[:500]}")
            return None
        except Exception as e:
            logger.error(f"Error extracting JSON: {str(e)}")
            return None
    
    def _validate_case_structure(self, data: Dict[str, Any]) -> bool:
        """Validate that the case data has required structure."""
        if str(data.get("schema_version", "")).startswith("2"):
            required_sections = [
                "case_identification",
                "charges_context",
                "procedural_posture",
                "evidence_details",
                "nzbora_analysis",
                "s30_2a_impropriety_finding",
                "s30_3_factors",
                "s30_2b_balance",
                "precedent_analysis",
                "outcome",
                "analysis_metadata",
            ]
        else:
            required_sections = [
                "case_identification",
                "charges_context",
                "evidence_details",
                "nzbora_analysis",
                "s30_3a_rights_intrusion",
                "s30_3b_nature_breach",
                "s30_3c_h_factors",
                "precedent_analysis",
                "outcome",
                "additional_context",
                "analysis_metadata"
            ]
        
        for section in required_sections:
            if section not in data:
                logger.error(f"Missing required section: {section}")
                return False
                
        # Check some critical fields
        case_id = data.get("case_identification", {})
        if not case_id.get("case_name") or not case_id.get("year"):
            logger.error("Missing critical case identification fields")
            return False
            
        return True
    
    def _compute_completeness_score(self, data: Dict[str, Any]) -> float:
        """Proportion of populated fields. NOT a confidence or accuracy estimate.

        Renamed from _calculate_confidence_score. Under schema v1 the value this
        returns was written to analysis_metadata.confidence_score, overwriting the
        model's own reported confidence, and was then used as the trigger for
        manual review (cases below 0.8). That was unsound in two ways:

          1. It measures completeness, not correctness, so it cannot detect a
             confidently wrong extraction.
          2. Values of "na" count as unfilled (see the exclusion list below), so a
             judgment that genuinely engaged few s30(3) factors scores low even
             when extracted perfectly. The resulting review sample is therefore
             non-random and correlated with a substantive variable of interest.

        Retained as a data-quality diagnostic only. Do not use it alone to select
        cases for manual review; use a random sample.
        """
        total_fields = 0
        filled_fields = 0
        
        def count_fields(obj, path=""):
            nonlocal total_fields, filled_fields
            
            if isinstance(obj, dict):
                for key, value in obj.items():
                    if key == "analysis_metadata":  # Skip metadata from scoring
                        continue
                    count_fields(value, f"{path}.{key}")
            elif isinstance(obj, list):
                total_fields += 1
                if obj and all(item for item in obj if item):  # Non-empty list with non-empty items
                    filled_fields += 1
            else:
                total_fields += 1
                if obj and str(obj).strip() not in ["", "na", "unknown", "not discussed"]:
                    filled_fields += 1
        
        count_fields(data)
        
        if total_fields == 0:
            return 0.0
            
        base_score = filled_fields / total_fields
        
        # Bonus points for key sections being complete
        bonus = 0.0
        
        # Check for key quotes (important for legal analysis)
        nzbora_quotes = data.get("nzbora_analysis", {}).get("key_quotes_nzbora_s30", [])
        if nzbora_quotes and any(
            isinstance(quote, dict) and quote.get("quote", "").strip() 
            for quote in nzbora_quotes
        ):
            bonus += 0.1
            
        # Check for precedent citations.
        # v1 shape: {"supreme_court": [...], "court_of_appeal": [...], ...}
        # v2 shape: [{"verbatim": ..., "case_name": ...}, ...]
        precedents_cited = data.get("precedent_analysis", {}).get("precedents_cited", {})
        has_precedents = False
        if isinstance(precedents_cited, list):
            has_precedents = any(
                (p.get("verbatim") or p.get("case_name") or "").strip()
                for p in precedents_cited if isinstance(p, dict)
            )
        elif isinstance(precedents_cited, dict):
            for court_level in ["supreme_court", "court_of_appeal", "high_court", "other_jurisdiction"]:
                court_precedents = precedents_cited.get(court_level, [])
                if isinstance(court_precedents, list) and any(
                        case.strip() for case in court_precedents if isinstance(case, str) and case):
                    has_precedents = True
                    break
        if has_precedents:
            bonus += 0.05

        # Check for clear outcome.
        # v1 recorded a bare boolean; v2 always uses a rulings array.
        outcome = data.get("outcome", {}) or {}
        rulings = outcome.get("admissibility_rulings")
        if isinstance(outcome.get("admissible"), bool):
            bonus += 0.05
        elif isinstance(rulings, list) and any(
                isinstance(r, dict) and isinstance(r.get("admissible"), bool) for r in rulings):
            bonus += 0.05
        
        final_score = min(1.0, base_score + bonus)
        return round(final_score, 2)
    
    def get_usage_stats(self) -> Dict[str, Any]:
        """Get API usage statistics (placeholder for future implementation)."""
        return {
            "model": self.model,
            "total_requests": "Not tracked",
            "total_tokens": "Not tracked",
            "average_confidence": "Not calculated"
        }
