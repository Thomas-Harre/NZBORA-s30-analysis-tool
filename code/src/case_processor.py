"""Main case processing logic with batch capabilities."""
import os
import re
import json
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
import glob
from pathlib import Path
import time

from .pdf_extractor import PDFExtractor
from .ai_analyzer import LegalCaseAnalyzer
from .data_validator import CaseDataValidator

logger = logging.getLogger(__name__)

class CaseProcessor:
    """Main processor for handling legal case analysis workflow."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.pdf_extractor = PDFExtractor(
            ocr_enabled=config.get("OCR_ENABLED", True),
            ocr_language=config.get("OCR_LANGUAGE", "eng")
        )
        self.schema_version = str(config.get("SCHEMA_VERSION", "1.0"))
        self.ai_analyzer = LegalCaseAnalyzer(
            api_key=config["ANTHROPIC_API_KEY"],
            model=config.get("CLAUDE_MODEL", "claude-sonnet-4-20250514"),
            max_retries=config.get("MAX_RETRIES", 3),
            max_tokens=config.get("MAX_TOKENS", 16000),
            temperature=config.get("TEMPERATURE", 0.0),
            schema_version=self.schema_version,
        )
        self.validator = CaseDataValidator()
        self._src_cache = None   # populated on first skip check
        
        # Load analysis prompt template
        self.prompt_template = self._load_prompt_template()
        
        # Ensure directories exist
        self._ensure_directories()
    
    def process_pdf_batch(self, pdf_directory: str, resume_from: Optional[str] = None) -> Dict[str, Any]:
        """
        Process a batch of PDF files from a directory.
        
        Args:
            pdf_directory: Directory containing PDF files to process
            resume_from: Optional case name to resume processing from
            
        Returns:
            Summary of batch processing results
        """
        logger.info(f"Starting batch processing of PDFs in: {pdf_directory}")
        
        # Find all PDF files
        pdf_files = self._find_pdf_files(pdf_directory)
        
        if not pdf_files:
            logger.warning(f"No PDF files found in directory: {pdf_directory}")
            return {"error": "No PDF files found"}
        
        logger.info(f"Found {len(pdf_files)} PDF files to process")
        
        # Handle resume functionality
        start_index = 0
        if resume_from:
            start_index = self._find_resume_index(pdf_files, resume_from)
            logger.info(f"Resuming from index {start_index}")
        
        # Process files
        results = {
            "total_files": len(pdf_files),
            "processed": 0,
            "successful": 0,
            "failed": 0,
            "skipped": 0,
            "start_time": datetime.now().isoformat(),
            "processing_details": [],
            "summary_file": None
        }
        
        for i in range(start_index, len(pdf_files)):
            pdf_file = pdf_files[i]
            logger.info(f"Processing file {i+1}/{len(pdf_files)}: {os.path.basename(pdf_file)}")
            
            try:
                # Check if already processed
                if self._is_already_processed(pdf_file):
                    logger.info(f"File already processed, skipping: {os.path.basename(pdf_file)}")
                    results["skipped"] += 1
                    continue
                
                # Process the PDF
                case_result = self.process_single_pdf(pdf_file)
                
                if case_result and case_result.get("success"):
                    results["successful"] += 1
                    logger.info(f"Successfully processed: {os.path.basename(pdf_file)}")
                else:
                    results["failed"] += 1
                    logger.error(f"Failed to process: {os.path.basename(pdf_file)}")
                
                results["processing_details"].append({
                    "file": os.path.basename(pdf_file),
                    "status": "success" if case_result and case_result.get("success") else "failed",
                    "case_name": case_result.get("case_name") if case_result else None,
                    "confidence_score": case_result.get("confidence_score") if case_result else None,
                    "error": case_result.get("error") if case_result and not case_result.get("success") else None
                })
                
                results["processed"] += 1
                
                # Small delay to be respectful to the API
                time.sleep(1)
                
            except Exception as e:
                logger.error(f"Error processing {pdf_file}: {str(e)}")
                results["failed"] += 1
                results["processing_details"].append({
                    "file": os.path.basename(pdf_file),
                    "status": "error",
                    "error": str(e)
                })
        
        results["end_time"] = datetime.now().isoformat()
        
        # Generate summary
        summary_file = self._generate_batch_summary(results)
        results["summary_file"] = summary_file
        
        logger.info(f"Batch processing completed. Successful: {results['successful']}, Failed: {results['failed']}, Skipped: {results['skipped']}")
        
        return results
    
    def process_single_pdf(self, pdf_path: str) -> Optional[Dict[str, Any]]:
        """
        Process a single PDF file through the complete analysis pipeline.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Dictionary with processing results and metadata
        """
        try:
            # Extract text from PDF
            logger.info(f"Extracting text from: {os.path.basename(pdf_path)}")
            text = self.pdf_extractor.extract_text(pdf_path)
            
            if not text:
                return {"success": False, "error": "Failed to extract text from PDF"}
            
            logger.info(f"Extracted {len(text)} characters from PDF")
            
            # Analyze with AI
            logger.info("Starting AI analysis")
            analysis_result = self.ai_analyzer.analyze_case(text, self.prompt_template)
            
            if not analysis_result:
                return {"success": False, "error": "AI analysis failed"}
            
            # Record the source document. Matching runs against each other by
            # model-extracted citation is unreliable: models legitimately differ
            # about which citation a case "has". Police v McDonald was reported
            # by two models as "HC Nelson CRI-2009-442-11" (2009) and by a third
            # as "[2010] NZAR 59" (2010) - the file number versus the law report
            # series, delivered one year and reported the next. Same judgment,
            # irreconcilable keys. The source filename is assigned by us, is
            # identical across runs, and settles the question.
            meta = analysis_result.setdefault("analysis_metadata", {})
            meta["source_file"] = os.path.basename(pdf_path)
            meta["source_chars"] = len(text)

            # Validate the result
            logger.info("Validating analysis results")
            validation_result = self.validator.validate_case_data(analysis_result, text)
            
            # Add validation metadata
            analysis_result["validation_metadata"] = validation_result
            
            # Save individual case file
            case_filename = self._generate_case_filename(analysis_result, pdf_path)
            case_file_path = os.path.join(self.config["CASES_DIR"], case_filename)
            
            with open(case_file_path, 'w', encoding='utf-8') as f:
                json.dump(analysis_result, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Saved case analysis to: {case_filename}")
            
            # Update master cases file
            self._update_master_cases_file(analysis_result)
            
            return {
                "success": True,
                "case_name": analysis_result.get("case_identification", {}).get("case_name"),
                "case_file": case_filename,
                "confidence_score": analysis_result.get("analysis_metadata", {}).get("confidence_score"),
                "validation_score": validation_result.get("quality_score"),
                "pdf_file": os.path.basename(pdf_path)
            }
            
        except Exception as e:
            logger.error(f"Error processing PDF {pdf_path}: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def _load_prompt_template(self) -> str:
        """Load the analysis prompt template matching the configured schema version."""
        templates = self.config.get("PROMPT_TEMPLATES") or {}
        filename = templates.get(self.schema_version, "analysis_template.txt")
        template_path = os.path.join(self.config["PROMPTS_DIR"], filename)
        try:
            with open(template_path, 'r', encoding='utf-8') as f:
                logger.info(f"Loaded prompt template {filename} (schema {self.schema_version})")
                return f.read()
        except Exception as e:
            logger.error(f"Failed to load prompt template {filename}: {str(e)}")
            raise
    
    def _find_pdf_files(self, directory: str) -> List[str]:
        """Find all PDF files in the specified directory."""
        pdf_pattern = os.path.join(directory, "*.pdf")
        return sorted(glob.glob(pdf_pattern, recursive=False))
    
    def _find_resume_index(self, pdf_files: List[str], resume_from: str) -> int:
        """Find the index to resume processing from."""
        for i, pdf_file in enumerate(pdf_files):
            basename = os.path.splitext(os.path.basename(pdf_file))[0]
            if resume_from.lower() in basename.lower():
                return i
        return 0
    
    def _processed_source_files(self) -> set:
        """Source PDFs already recorded in this run's output, read once and cached.

        This is the reliable test. Output filenames are derived from the model's
        extracted citation, so they cannot be predicted from the input filename;
        analysis_metadata.source_file is written by us and always matches.
        """
        if getattr(self, "_src_cache", None) is not None:
            return self._src_cache
        seen = set()
        cases_dir = self.config.get("CASES_DIR", "")
        if os.path.isdir(cases_dir):
            for f in glob.glob(os.path.join(glob.escape(cases_dir), "*.json")):
                try:
                    with open(f, "r", encoding="utf-8") as fh:
                        meta = (json.load(fh) or {}).get("analysis_metadata") or {}
                    src = meta.get("source_file")
                    if src:
                        seen.add(str(src).lower())
                except Exception:
                    continue
        self._src_cache = seen
        return seen

    def _is_already_processed(self, pdf_path: str) -> bool:
        """Check if a PDF has already been processed in this run.

        Two bugs lived in the previous three-line version, and both caused every
        file to be re-extracted on a resumed run:

          1. It globbed for "{pdf basename}*.json", but output files are named
             from the citation - "Abercrombie v R [2014] NZCA 132.pdf" produces
             "2014NZCA132__Abercrombie_v_R.json". The pattern could never match.
          2. Judgment filenames contain square brackets, and glob treats "[2014]"
             as a character class matching one of 2, 0, 1 or 4. So the pattern was
             also malformed as a pattern.
        """
        name = os.path.basename(pdf_path)
        if name.lower() in self._processed_source_files():
            return True

        # Fall back to the citation prefix, for output written before
        # source_file was recorded.
        m = re.search(r"\[(\d{4})\]\s*(NZ(?:DC|HC|CA|SC))\s*(\d+)", name, re.I)
        if m:
            prefix = f"{m.group(1)}{m.group(2).upper()}{int(m.group(3))}"
            pattern = os.path.join(glob.escape(self.config["CASES_DIR"]), f"{prefix}__*.json")
            return bool(glob.glob(pattern))
        return False
    
    def _generate_case_filename(self, analysis_result: Dict[str, Any], pdf_path: str) -> str:
        """Generate a unique filename for the case analysis JSON.

        Name and year alone are NOT unique in this corpus. Sixteen pairs of the
        509 judgments share both, most of them the same dispute at different
        court levels - Hamed v R [2011] NZSC 101 and [2011] NZSC 27, Tararo v R
        in the Court of Appeal and the Supreme Court, R v Williams in the High
        Court and the Court of Appeal. Under the previous scheme the second of
        each pair silently overwrote the first, capping the per-case output at
        493 files however many judgments were processed.

        The neutral citation is unique where present, so it leads the filename.
        Judgments predating neutral citation fall back to the source PDF stem,
        which is unique by construction because the corpus was built one file per
        judgment.
        """
        case_id = analysis_result.get("case_identification", {})
        case_name = case_id.get("case_name", "unknown_case")
        year = case_id.get("year", "unknown_year")
        citation = str(case_id.get("citation") or "")

        clean_name = "".join(c for c in case_name if c.isalnum() or c in " -_").strip()
        clean_name = clean_name.replace(" ", "_")
        if not clean_name or clean_name == "unknown_case":
            clean_name = os.path.splitext(os.path.basename(pdf_path))[0]

        m = re.search(r"\[(\d{4})\]\s*(NZ(?:DC|HC|CA|SC))\s*(\d+)", citation)
        if m:
            prefix = f"{m.group(1)}{m.group(2).upper()}{int(m.group(3))}"
        else:
            # No neutral citation: the PDF stem is the reliable unique key.
            prefix = re.sub(r"[^A-Za-z0-9]+", "",
                            os.path.splitext(os.path.basename(pdf_path))[0].split("__")[0]) \
                     or str(year)

        return f"{prefix}__{clean_name}.json"
    
    def _update_master_cases_file(self, analysis_result: Dict[str, Any]) -> None:
        """Update the master cases file with new analysis."""
        master_file = os.path.join(self.config["DATA_DIR"], "all_cases.json")
        
        # Load existing data or create new
        try:
            if os.path.exists(master_file):
                with open(master_file, 'r', encoding='utf-8') as f:
                    master_data = json.load(f)
            else:
                master_data = {"cases": [], "metadata": {"last_updated": None, "total_cases": 0}}
        except Exception as e:
            logger.warning(f"Could not load master file, creating new: {str(e)}")
            master_data = {"cases": [], "metadata": {"last_updated": None, "total_cases": 0}}
        
        # Add new case
        master_data["cases"].append(analysis_result)
        master_data["metadata"]["last_updated"] = datetime.now().isoformat()
        master_data["metadata"]["total_cases"] = len(master_data["cases"])
        
        # Save updated master file
        with open(master_file, 'w', encoding='utf-8') as f:
            json.dump(master_data, f, indent=2, ensure_ascii=False)
    
    def _generate_batch_summary(self, results: Dict[str, Any]) -> str:
        """Generate a summary report for batch processing."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        summary_filename = f"batch_summary_{timestamp}.json"
        summary_path = os.path.join(self.config["SUMMARIES_DIR"], summary_filename)
        
        with open(summary_path, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        return summary_filename
    
    def _ensure_directories(self) -> None:
        """Ensure all required directories exist."""
        for dir_key in ["CASES_DIR", "SUMMARIES_DIR", "EXPORTS_DIR"]:
            directory = self.config.get(dir_key)
            if directory:
                os.makedirs(directory, exist_ok=True)
    
    def get_processing_stats(self) -> Dict[str, Any]:
        """Get statistics about processed cases."""
        cases_dir = self.config["CASES_DIR"]
        case_files = glob.glob(os.path.join(cases_dir, "*.json"))
        
        stats = {
            "total_processed_cases": len(case_files),
            "cases_directory": cases_dir,
            "recent_cases": []
        }
        
        # Get info about recent cases
        for case_file in sorted(case_files, key=os.path.getmtime, reverse=True)[:5]:
            try:
                with open(case_file, 'r', encoding='utf-8') as f:
                    case_data = json.load(f)
                
                case_info = {
                    "filename": os.path.basename(case_file),
                    "case_name": case_data.get("case_identification", {}).get("case_name"),
                    "processed_date": case_data.get("analysis_metadata", {}).get("processed_date"),
                    "confidence_score": case_data.get("analysis_metadata", {}).get("confidence_score")
                }
                stats["recent_cases"].append(case_info)
                
            except Exception as e:
                logger.warning(f"Could not read case file {case_file}: {str(e)}")
        
        return stats
