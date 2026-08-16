"""Data validation and quality control for legal case analysis."""
import re
import json
import jsonschema
from typing import Dict, List, Any, Optional
import logging
from datetime import datetime
from .numerical_validator import NumericalValidator

logger = logging.getLogger(__name__)

class CaseDataValidator:
    """Handles validation and quality control of case analysis data."""
    
    def __init__(self):
        self.schema = self._create_case_schema()
        self.numerical_validator = NumericalValidator()
        
    def validate_case_data(self, case_data: Dict[str, Any], original_text: Optional[str] = None) -> Dict[str, Any]:
        """
        Validate case data against schema and return validation results.
        
        Args:
            case_data: The case analysis data to validate
            original_text: The original extracted text from the document (optional)
            
        Returns:
            Dictionary with validation results including errors and warnings
        """
        result = {
            "is_valid": False,
            "errors": [],
            "warnings": [],
            "quality_score": 0.0,
            "validation_date": datetime.now().isoformat()
        }
        
        try:
            # Schema validation, against the schema matching this record's version
            jsonschema.validate(instance=case_data, schema=self._schema_for(case_data))
            result["is_valid"] = True
            logger.info("Case data passed schema validation")
            
        except jsonschema.ValidationError as e:
            result["errors"].append(f"Schema validation error: {e.message}")
            logger.error(f"Schema validation failed: {e.message}")
        except Exception as e:
            result["errors"].append(f"Validation error: {str(e)}")
            logger.error(f"Validation error: {str(e)}")
        
        # Additional quality checks
        self._perform_quality_checks(case_data, result)
        
        # Numerical validation if original text is provided
        if original_text:
            numerical_validation = self.numerical_validator.validate_numerical_consistency(case_data, original_text)
            result["numerical_validation"] = numerical_validation
            
            # Add numerical warnings to main warnings list
            if numerical_validation.get("requires_review"):
                result["warnings"].extend(numerical_validation.get("confidence_flags", []))
            
            # Add specific numerical discrepancy warnings
            for discrepancy in numerical_validation.get("numerical_discrepancies", []):
                severity = discrepancy.get("severity", "moderate")
                field_path = discrepancy.get("field_path", "unknown")
                field_text = discrepancy.get("field_text", "")
                original_text_snippet = discrepancy.get("original_text", "not found")
                
                if severity == "high":
                    result["warnings"].append(
                        f"High numerical discrepancy in {field_path}: '{field_text}' vs original '{original_text_snippet}'"
                    )
                else:
                    result["warnings"].append(
                        f"Numerical discrepancy in {field_path}: '{field_text}' may not match original text"
                    )
        
        # Calculate quality score
        result["quality_score"] = self._calculate_quality_score(case_data, result)
        
        return result
    
    @staticmethod
    def _schema_version(case_data: Dict[str, Any]) -> str:
        """Return "2" for schema 2.0 records, "1" otherwise."""
        v = str(case_data.get("schema_version")
                or (case_data.get("analysis_metadata") or {}).get("schema_version") or "1.0")
        return "2" if v.startswith("2") else "1"

    def _schema_for(self, case_data: Dict[str, Any]) -> Dict[str, Any]:
        return self._create_case_schema_v2() if self._schema_version(case_data) == "2" \
            else self.schema

    def _create_case_schema_v2(self) -> Dict[str, Any]:
        """JSON schema for extraction schema 2.0.

        Deliberately looser than the v1 schema on leaf types: the point of v2 is
        that a factor may legitimately be absent (engaged false, direction null),
        and over-tight typing here would reject correct extractions. The
        substantive checks live in _check_v2_factor_quotes.
        """
        return {
            "type": "object",
            "required": [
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
            ],
            "properties": {
                "case_identification": {
                    "type": "object",
                    "required": ["case_name", "year", "citation", "court"],
                },
                "s30_3_factors": {
                    "type": "object",
                    "required": [
                        "a_right_importance", "b_nature_of_impropriety",
                        "c_nature_quality_of_evidence", "d_seriousness_of_offence",
                        "e_other_investigatory_techniques", "f_alternative_remedies",
                        "g_avoid_physical_danger", "h_urgency",
                    ],
                },
                "outcome": {
                    "type": "object",
                    "required": ["admissibility_rulings"],
                    "properties": {
                        "admissibility_rulings": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "required": ["evidence_category", "admissible"],
                            },
                        }
                    },
                },
                "precedent_analysis": {
                    "type": "object",
                    "required": ["precedents_cited"],
                    "properties": {"precedents_cited": {"type": "array"}},
                },
            },
        }

    def _create_case_schema(self) -> Dict[str, Any]:
        """Create JSON schema for case data validation (extraction schema 1.0)."""
        return {
            "type": "object",
            "required": [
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
            ],
            "properties": {
                "case_identification": {
                    "type": "object",
                    "required": ["case_name", "year", "citation", "court", "judge_name"],
                    "properties": {
                        "case_name": {"type": "string", "minLength": 1},
                        "year": {"type": "number", "minimum": 1990, "maximum": 2030},
                        "citation": {"type": "string", "minLength": 1},
                        "court": {"type": "string", "minLength": 1},
                        "judge_name": {"type": "string", "minLength": 1},
                        "counsel_crown": {"type": "string"},
                        "counsel_defence": {"type": "string"}
                    }
                },
                "charges_context": {
                    "type": "object",
                    "required": ["nature_of_charges", "prosecuting_authority"],
                    "properties": {
                        "nature_of_charges": {"type": "string", "minLength": 1},
                        "prosecuting_authority": {"enum": ["Crown", "Police", "Regulatory"]}
                    }
                },
                "evidence_details": {
                    "type": "object",
                    "required": ["type_of_evidence", "critical_to_crown_case"],
                    "properties": {
                        "type_of_evidence": {"type": "string", "minLength": 1},
                        "critical_to_crown_case": {"enum": ["tick", "cross", "na"]}
                    }
                },
                "nzbora_analysis": {
                    "type": "object",
                    "required": ["rights_breached", "judge_characterization", "key_quotes_nzbora_s30", "nzbora_automatic_trigger"],
                    "properties": {
                        "rights_breached": {"type": "array", "items": {"type": "string"}},
                        "judge_characterization": {"type": "string"},
                        "key_quotes_nzbora_s30": {
                            # Same prompt-revision split as `outcome`: the earlier
                            # run returned bare quote strings, the later one
                            # {quote, attribution} objects. Both occur in the corpus.
                            "type": "array",
                            "items": {
                                "anyOf": [
                                    {"type": "string", "minLength": 1},
                                    {
                                        "type": "object",
                                        "required": ["quote", "attribution"],
                                        "properties": {
                                            "quote": {"type": "string", "minLength": 1},
                                            "attribution": {"type": "string", "minLength": 1}
                                        }
                                    }
                                ]
                            }
                        },
                        "nzbora_automatic_trigger": {"type": "boolean"}
                    }
                },
               "outcome": {
                # The v1 corpus contains TWO outcome shapes, because the prompt was
                # revised between the District Court run (31 Aug 2025, flat
                # {"admissible": bool}) and the High Court / Court of Appeal /
                # Supreme Court runs (2 Sep 2025, nested "admissibility_rulings").
                # The committed schema only ever matched the later shape, so the
                # 292 flat records cannot be re-validated against it - their stored
                # is_valid flags were produced by a schema version no longer in the
                # repository. Accepting both shapes here makes `main.py validate`
                # usable over the archive without rewriting history.
                "type": "object",
                "anyOf": [
                    {"required": ["admissibility_rulings", "overall_case_status"]},
                    {"required": ["admissible"]},
                ],
                "properties": {
                    "admissible": {"type": "boolean"},
                    "admissibility_rulings": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "required": ["evidence_category", "admissible", "reason"],
                        "properties": {
                        "evidence_category": {"type": "string"},
                        "admissible": {"type": "boolean"},
                        "reason": {"type": "string"}
                        }
                    }
                    },
                    "overall_case_status": {
                    "type": "object",
                    "required": ["proceeded_to_trial"],
                    "properties": {
                        "proceeded_to_trial": {
                        "oneOf": [{"type": "boolean"}, {"enum": ["unknown"]}]
                        }
                    }
                    }
                }
                },
                "analysis_metadata": {
                    "type": "object",
                    "required": ["processed_date", "confidence_score"],
                    "properties": {
                        "processed_date": {"type": "string"},
                        "confidence_score": {"type": "number", "minimum": 0, "maximum": 1},
                        "reviewer_notes": {"type": "string"}
                    }
                }
            }
        }
    
    def _perform_quality_checks(self, case_data: Dict[str, Any], result: Dict[str, Any]) -> None:
        """Perform additional quality checks beyond schema validation."""
        
        # Check for empty or placeholder values
        self._check_placeholder_values(case_data, result)
        
        # Check for logical consistency
        self._check_logical_consistency(case_data, result)
        
        # Check citation format
        self._check_citation_format(case_data, result)
        
        # Check for required quotes
        self._check_required_quotes(case_data, result)
        
        # Check confidence score
        self._check_confidence_score(case_data, result)
    
    def _check_placeholder_values(self, case_data: Dict[str, Any], result: Dict[str, Any]) -> None:
        """Check for placeholder or empty values that should be filled."""
        placeholder_indicators = ["tbd", "todo", "placeholder", "fill in"]

        # Paths where "unknown" is a value the schema explicitly permits, not a
        # placeholder. In schema 2.0 `precedents_cited[].court` offers "unknown"
        # in its enum for cited authorities whose court cannot be determined from
        # the judgment - which is common and correct. Without this exemption the
        # warning fires on the majority of cases and drowns the real signals.
        # List indices are normalised to [] before matching.
        valid_unknown_paths = {
            "root.outcome.proceeded_to_trial",
            "root.precedent_analysis.precedents_cited[].court",
            "root.precedent_analysis.precedents_cited[].neutral_citation",
            "root.procedural_posture.lower_court_ruling_on_admissibility",
            "root.procedural_posture.appellant",
            "root.evidence_details.critical_to_prosecution_case",
            "root.s30_2a_impropriety_finding.basis",
        }

        def _generalise(path: str) -> str:
            return re.sub(r"\[\d+\]", "[]", path)

        def check_value(value, path):
            if isinstance(value, str):
                lower_val = value.lower().strip()
                generic = _generalise(path)
                # Check for empty string separately
                if not lower_val:
                    result["warnings"].append(f"Empty value detected at {path}")
                # Special handling for "unknown" - only flag if not in valid paths
                elif lower_val == "unknown" and generic not in valid_unknown_paths:
                    result["warnings"].append(f"Placeholder value detected at {path}: '{value}'")
                # Check for other placeholder indicators
                elif any(placeholder in lower_val for placeholder in placeholder_indicators):
                    result["warnings"].append(f"Placeholder value detected at {path}: '{value}'")
            elif isinstance(value, dict):
                for k, v in value.items():
                    check_value(v, f"{path}.{k}")
            elif isinstance(value, list):
                for i, item in enumerate(value):
                    check_value(item, f"{path}[{i}]")
        
        check_value(case_data, "root")
    
    def _check_logical_consistency(self, case_data: Dict[str, Any], result: Dict[str, Any]) -> None:
        """Check for logical inconsistencies in the data."""
        
        # If NZBORA is breached, there should be rights listed.
        # v1 lists plain strings; v2 lists {"provision", "description", "quote"}.
        nzbora = case_data.get("nzbora_analysis", {})
        rights_breached = nzbora.get("rights_breached", [])

        def _right_is_empty(r):
            if isinstance(r, str):
                return not r.strip()
            if isinstance(r, dict):
                return not (str(r.get("provision") or "").strip()
                            or str(r.get("description") or "").strip())
            return True

        if not rights_breached or all(_right_is_empty(r) for r in rights_breached):
            result["warnings"].append("No specific NZBORA rights identified as breached")

        if self._schema_version(case_data) == "2":
            # v2 has no separate key-quotes block; supporting quotes attach to the
            # individual s30(3) factors, which _check_v2_factor_quotes covers.
            return

        # If evidence is critical and NZBORA is breached, should have substantial analysis
        evidence = case_data.get("evidence_details", {})
        critical = evidence.get("critical_to_crown_case") == "tick"
        has_quotes = bool(nzbora.get("key_quotes_nzbora_s30", []))

        if critical and rights_breached and not has_quotes:
            result["warnings"].append("Critical evidence with NZBORA breach but no key quotes captured")
    
    def _check_citation_format(self, case_data: Dict[str, Any], result: Dict[str, Any]) -> None:
        """Check if citation follows expected format."""
        citation = case_data.get("case_identification", {}).get("citation", "")
        if not citation:
            return

        # Neutral citation ("[2007] NZCA 166") only became standard in New Zealand
        # in the mid-2000s. A judgment from before then legitimately has none, and
        # roughly a sixth of this corpus predates the change - so a bare check for
        # NZDC/NZCA/NZSC/NZHC flags correct extractions as malformed.
        legitimate = [
            r"\[\d{4}\]\s*NZ(DC|HC|CA|SC)\s*\d+",     # neutral citation
            r"\b(CA|SC)\s*\d+/\d{2,4}\b",             # appellate docket, e.g. CA230/06
            r"\bCRI[- ]?\d{4}[- ]?\d{3}[- ]?\d+\b",   # District/High Court criminal file
            r"\bCRN\s*\d{6,}\b",                       # older District Court record number
            r"\(\d{4}\)\s*\d+\s*(NZLR|CRNZ)\b",       # law report series
            r"\[\d{4}\]\s*\d*\s*(NZLR|CRNZ)\b",
        ]
        if not any(re.search(p, citation, re.I) for p in legitimate):
            result["warnings"].append(f"Citation format may be incorrect: '{citation}'")
    
    def _check_v2_factor_quotes(self, case_data: Dict[str, Any], result: Dict[str, Any]) -> None:
        """Every engaged s30(3) factor must carry a supporting verbatim quote.

        This is the substantive integrity check for schema 2.0. The whole point of
        separating `engaged` from `direction` is that a direction represents
        something the court actually said, so a factor asserted as engaged with no
        quote behind it is exactly the failure mode the schema exists to prevent.
        Equally, `engaged: false` must not carry a direction: if it does, the model
        has inferred a conclusion the judgment does not state.
        """
        factors = case_data.get("s30_3_factors") or {}
        blocks = [(k, v) for k, v in factors.items() if isinstance(v, dict)]
        b2 = (case_data.get("s30_2b_balance") or {}).get("effective_credible_justice")
        if isinstance(b2, dict):
            blocks.append(("s30_2b.effective_credible_justice", b2))

        for name, node in blocks:
            engaged = bool(node.get("engaged"))
            quote = str(node.get("quote") or "").strip()
            direction = node.get("direction")
            if engaged and len(quote) < 10:
                result["warnings"].append(f"{name}: engaged but no supporting quote")
            if not engaged and direction:
                result["warnings"].append(
                    f"{name}: not engaged but a direction was recorded ({direction})")

        rulings = (case_data.get("outcome") or {}).get("admissibility_rulings")
        if not isinstance(rulings, list) or not rulings:
            result["warnings"].append("outcome.admissibility_rulings missing or empty")

    def _check_required_quotes(self, case_data: Dict[str, Any], result: Dict[str, Any]) -> None:
        """Check if required quotes are present and meaningful."""
        if self._schema_version(case_data) == "2":
            self._check_v2_factor_quotes(case_data, result)
            return

        quotes = case_data.get("nzbora_analysis", {}).get("key_quotes_nzbora_s30", [])

        if not quotes:
            result["warnings"].append("No NZBORA-s30 key quotes captured")
        else:
            for i, quote in enumerate(quotes):
                if isinstance(quote, dict):
                    quote_text = quote.get("quote", "")
                    if not quote_text or len(quote_text.strip()) < 10:
                        result["warnings"].append(f"Quote {i+1} appears too short or empty")
                elif isinstance(quote, str):
                    if not quote or len(quote.strip()) < 10:
                        result["warnings"].append(f"Quote {i+1} appears too short or empty")
    
    def _check_confidence_score(self, case_data: Dict[str, Any], result: Dict[str, Any]) -> None:
        """Check confidence score reasonableness."""
        metadata = case_data.get("analysis_metadata", {})
        confidence = metadata.get("confidence_score", 0)
        
        if confidence < 0.5:
            result["warnings"].append(f"Low confidence score ({confidence}) - may need manual review")
        elif confidence > 0.95:
            result["warnings"].append(f"Unusually high confidence score ({confidence}) - verify accuracy")
    
    def _calculate_quality_score(self, case_data: Dict[str, Any], result: Dict[str, Any]) -> float:
        """Calculate overall quality score for the case data."""
        base_score = 1.0
        
        # Deduct for errors
        error_penalty = len(result["errors"]) * 0.2
        base_score -= error_penalty
        
        # Deduct for warnings
        warning_penalty = len(result["warnings"]) * 0.05
        base_score -= warning_penalty
        
        # Bonus for completeness
        completeness_bonus = self._calculate_completeness_bonus(case_data)
        base_score += completeness_bonus
        
        return max(0.0, min(1.0, round(base_score, 2)))
    
    def _calculate_completeness_bonus(self, case_data: Dict[str, Any]) -> float:
        """Calculate bonus points for data completeness."""
        bonus = 0.0
        
        # Bonus for having key quotes.
        # v2 attaches quotes to individual factors rather than a single block.
        if self._schema_version(case_data) == "2":
            factors = case_data.get("s30_3_factors") or {}
            if any(isinstance(n, dict) and n.get("engaged")
                   and len(str(n.get("quote") or "").strip()) >= 10
                   for n in factors.values()):
                bonus += 0.1
        else:
            quotes = case_data.get("nzbora_analysis", {}).get("key_quotes_nzbora_s30", [])
            if quotes and any(
                (isinstance(quote, dict) and quote.get("quote", "").strip()) or
                (isinstance(quote, str) and quote.strip())
                for quote in quotes
            ):
                bonus += 0.1
        
        # Bonus for precedent citations.
        # v1 shape: {"supreme_court": [...], ...}   v2 shape: [{"verbatim": ...}, ...]
        precedents_cited = case_data.get("precedent_analysis", {}).get("precedents_cited", {})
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
        
        # Bonus for detailed reasoning
        reasoning = case_data.get("additional_context", {}).get("reasoning_summary", "")
        if reasoning and len(reasoning.strip()) > 50:
            bonus += 0.05
        
        return bonus
    
    def validate_batch_data(self, cases_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Validate a batch of case data."""
        batch_result = {
            "total_cases": len(cases_data),
            "valid_cases": 0,
            "invalid_cases": 0,
            "average_quality_score": 0.0,
            "validation_summary": [],
            "validation_date": datetime.now().isoformat()
        }
        
        quality_scores = []
        
        for i, case_data in enumerate(cases_data):
            validation_result = self.validate_case_data(case_data)
            
            case_name = case_data.get("case_identification", {}).get("case_name", f"Case {i+1}")
            
            summary = {
                "case_name": case_name,
                "is_valid": validation_result["is_valid"],
                "quality_score": validation_result["quality_score"],
                "error_count": len(validation_result["errors"]),
                "warning_count": len(validation_result["warnings"])
            }
            
            batch_result["validation_summary"].append(summary)
            quality_scores.append(validation_result["quality_score"])
            
            if validation_result["is_valid"]:
                batch_result["valid_cases"] += 1
            else:
                batch_result["invalid_cases"] += 1
        
        if quality_scores:
            batch_result["average_quality_score"] = round(sum(quality_scores) / len(quality_scores), 2)
        
        return batch_result
