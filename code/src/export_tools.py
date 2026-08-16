"""Export functionality for statistical analysis and reporting."""
import pandas as pd
import json
import os
import glob
from typing import List, Dict, Any, Optional
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class CaseDataExporter:
    """Handles export of case data to various formats for analysis."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.exports_dir = config["EXPORTS_DIR"]
        
    def export_to_csv(self, output_filename: Optional[str] = None) -> str:
        """
        Export all case data to CSV format for statistical analysis.
        
        Args:
            output_filename: Optional custom filename for the export
            
        Returns:
            Path to the generated CSV file
        """
        logger.info("Starting CSV export of case data")
        
        # Load all case data
        cases_data = self._load_all_cases()
        
        if not cases_data:
            raise ValueError("No case data found to export")
        
        # Flatten case data for CSV export
        flattened_data = []
        
        for case in cases_data:
            flat_case = self._flatten_case_data(case)
            flattened_data.append(flat_case)
        
        # Create DataFrame
        df = pd.DataFrame(flattened_data)
        
        # Generate filename
        if not output_filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_filename = f"nzbora_cases_analysis_{timestamp}.csv"
        
        output_path = os.path.join(self.exports_dir, output_filename)
        
        # Export to CSV
        df.to_csv(output_path, index=False, encoding='utf-8')
        
        logger.info(f"Exported {len(flattened_data)} cases to CSV: {output_filename}")
        
        return output_path
    
    def export_to_excel(self, output_filename: Optional[str] = None) -> str:
        """
        Export case data to Excel with multiple sheets for different analyses.
        
        Args:
            output_filename: Optional custom filename for the export
            
        Returns:
            Path to the generated Excel file
        """
        logger.info("Starting Excel export of case data")
        
        # Load all case data
        cases_data = self._load_all_cases()
        
        if not cases_data:
            raise ValueError("No case data found to export")
        
        # Generate filename
        if not output_filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_filename = f"nzbora_cases_analysis_{timestamp}.xlsx"
        
        output_path = os.path.join(self.exports_dir, output_filename)
        
        # Create Excel writer
        with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
            
            # Main data sheet
            flattened_data = [self._flatten_case_data(case) for case in cases_data]
            main_df = pd.DataFrame(flattened_data)
            main_df.to_excel(writer, sheet_name='All Cases', index=False)
            
            # Summary statistics sheet
            summary_df = self._create_summary_statistics(cases_data)
            summary_df.to_excel(writer, sheet_name='Summary Statistics', index=False)
            
            # Precedent analysis sheet
            precedent_df = self._create_precedent_analysis(cases_data)
            precedent_df.to_excel(writer, sheet_name='Precedent Analysis', index=False)
            
            # Outcomes by factors sheet
            outcomes_df = self._create_outcomes_analysis(cases_data)
            outcomes_df.to_excel(writer, sheet_name='Outcomes Analysis', index=False)
            
            # Data quality sheet
            quality_df = self._create_quality_analysis(cases_data)
            quality_df.to_excel(writer, sheet_name='Data Quality', index=False)
        
        logger.info(f"Exported {len(cases_data)} cases to Excel: {output_filename}")
        
        return output_path
    
    def export_summary_report(self, output_filename: Optional[str] = None) -> str:
        """
        Generate a comprehensive summary report in JSON format.
        
        Args:
            output_filename: Optional custom filename for the report
            
        Returns:
            Path to the generated report file
        """
        logger.info("Generating summary report")
        
        cases_data = self._load_all_cases()
        
        if not cases_data:
            raise ValueError("No case data found to export")
        
        # Generate comprehensive report
        report = {
            "report_metadata": {
                "generated_date": datetime.now().isoformat(),
                "total_cases": len(cases_data),
                "date_range": self._get_date_range(cases_data)
            },
            "case_identification_summary": self._summarize_case_identification(cases_data),
            "charges_analysis": self._analyze_charges(cases_data),
            "evidence_analysis": self._analyze_evidence(cases_data),
            "nzbora_analysis": self._analyze_nzbora_patterns(cases_data),
            "s30_factors_analysis": self._analyze_s30_factors(cases_data),
            "precedent_usage": self._analyze_precedent_usage(cases_data),
            "outcomes_summary": self._summarize_outcomes(cases_data),
            "quality_metrics": self._calculate_quality_metrics(cases_data),
            "temporal_analysis": self._analyze_temporal_patterns(cases_data)
        }
        
        # Generate filename
        if not output_filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_filename = f"nzbora_summary_report_{timestamp}.json"
        
        output_path = os.path.join(self.exports_dir, output_filename)
        
        # Save report
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Generated summary report: {output_filename}")
        
        return output_path
    
    def _load_all_cases(self) -> List[Dict[str, Any]]:
        """Load all processed case data."""
        cases_data = []
        
        # Try cleaned dataset file first (prioritized)
        cleaned_file = os.path.join(self.config["DATA_DIR"], "cleaned_dataset_complete.json")
        if os.path.exists(cleaned_file):
            try:
                with open(cleaned_file, 'r', encoding='utf-8') as f:
                    cleaned_data = json.load(f)
                    cases_data = cleaned_data.get("cases", [])
                    logger.info(f"Loaded {len(cases_data)} cases from cleaned dataset file")
                    return cases_data
            except Exception as e:
                logger.warning(f"Could not load cleaned dataset file: {str(e)}")
        
        # Try master file as fallback
        master_file = os.path.join(self.config["DATA_DIR"], "all_cases.json")
        if os.path.exists(master_file):
            try:
                with open(master_file, 'r', encoding='utf-8') as f:
                    master_data = json.load(f)
                    cases_data = master_data.get("cases", [])
                    logger.info(f"Loaded {len(cases_data)} cases from master file")
                    return cases_data
            except Exception as e:
                logger.warning(f"Could not load master file: {str(e)}")
        
        # Fallback to individual case files
        cases_dir = self.config["CASES_DIR"]
        case_files = glob.glob(os.path.join(cases_dir, "*.json"))
        
        for case_file in case_files:
            try:
                with open(case_file, 'r', encoding='utf-8') as f:
                    case_data = json.load(f)
                    cases_data.append(case_data)
            except Exception as e:
                logger.warning(f"Could not load case file {case_file}: {str(e)}")
        
        logger.info(f"Loaded {len(cases_data)} cases from individual files")
        return cases_data
    
    def _flatten_case_data(self, case: Dict[str, Any]) -> Dict[str, Any]:
        """Flatten nested case data for CSV export."""
        flat = {}
        
        # Helper function to flatten nested dictionaries
        def flatten_dict(d, prefix=""):
            for key, value in d.items():
                new_key = f"{prefix}_{key}" if prefix else key
                
                # Special handling for outcome section to support both old and new structures
                if key == "outcome" and isinstance(value, dict):
                    self._flatten_outcome_data(value, flat, new_key)
                elif isinstance(value, dict):
                    flatten_dict(value, new_key)
                elif isinstance(value, list):
                    # Handle arrays - join strings, count items, or flatten complex objects
                    if not value:
                        flat[f"{new_key}_count"] = 0
                    elif isinstance(value[0], str):
                        flat[f"{new_key}_count"] = len(value)
                        flat[f"{new_key}_list"] = "; ".join(value)
                    elif isinstance(value[0], dict):
                        # Handle array of dictionaries
                        flat[f"{new_key}_count"] = len(value)
                        
                        # Special handling for key_quotes_nzbora_s30 with attribution
                        if key == "key_quotes_nzbora_s30":
                            self._flatten_quotes_data(value, flat, new_key)
                        # Other complex arrays (like admissibility_rulings) handled elsewhere
                    else:
                        flat[f"{new_key}_count"] = len(value)
                else:
                    flat[new_key] = value
        
        flatten_dict(case)
        return flat
    
    def _flatten_outcome_data(self, outcome_data: Dict[str, Any], flat: Dict[str, Any], prefix: str) -> None:
        """
        Special handling for outcome data to support both old and new structures.
        
        Old structure: {"admissible": boolean, "proceeded_to_trial": boolean}
        New structure: {"admissibility_rulings": [...], "overall_case_status": {...}}
        """
        # Handle admissibility data
        if "admissibility_rulings" in outcome_data:
            # New structure with detailed rulings
            rulings = outcome_data["admissibility_rulings"]
            flat[f"{prefix}_admissibility_rulings_count"] = len(rulings)
            
            # Extract overall admissibility (true if ANY evidence was admissible)
            overall_admissible = any(ruling.get("admissible", False) for ruling in rulings) if rulings else False
            flat[f"{prefix}_admissible"] = overall_admissible
            
            # Create summary of rulings
            if rulings:
                ruling_summaries = []
                for i, ruling in enumerate(rulings):
                    evidence_cat = ruling.get("evidence_category", f"Evidence {i+1}")
                    admissible = ruling.get("admissible", False)
                    reason = ruling.get("reason", "No reason provided")
                    
                    # Add individual ruling fields
                    flat[f"{prefix}_ruling_{i+1}_evidence_category"] = evidence_cat
                    flat[f"{prefix}_ruling_{i+1}_admissible"] = admissible
                    flat[f"{prefix}_ruling_{i+1}_reason"] = reason
                    
                    # Add to summary
                    status = "ADMITTED" if admissible else "EXCLUDED"
                    ruling_summaries.append(f"{evidence_cat}: {status}")
                
                flat[f"{prefix}_admissibility_rulings_summary"] = "; ".join(ruling_summaries)
        
        elif "admissible" in outcome_data:
            # Old structure with simple boolean
            flat[f"{prefix}_admissible"] = outcome_data["admissible"]
            flat[f"{prefix}_admissibility_rulings_count"] = 0
        
        # Handle overall case status
        if "overall_case_status" in outcome_data:
            # New structure
            case_status = outcome_data["overall_case_status"]
            flat[f"{prefix}_overall_case_status_proceeded_to_trial"] = case_status.get("proceeded_to_trial")
        elif "proceeded_to_trial" in outcome_data:
            # Old structure
            flat[f"{prefix}_proceeded_to_trial"] = outcome_data["proceeded_to_trial"]
    
    def _flatten_quotes_data(self, quotes_data: List[Dict[str, Any]], flat: Dict[str, Any], prefix: str) -> None:
        """
        Special handling for key_quotes_nzbora_s30 to support both simple strings and objects with attribution.
        
        Simple structure: ["quote1", "quote2"]
        Complex structure: [{"quote": "text", "attribution": "Judge"}, ...]
        """
        if not quotes_data:
            return
        
        quotes_list = []
        quotes_with_attribution = []
        
        for i, quote_item in enumerate(quotes_data):
            if isinstance(quote_item, str):
                # Simple string quote
                quotes_list.append(quote_item)
                flat[f"{prefix}_quote_{i+1}"] = quote_item
                flat[f"{prefix}_quote_{i+1}_attribution"] = ""
            elif isinstance(quote_item, dict):
                # Complex quote with attribution
                quote_text = quote_item.get("quote", "")
                attribution = quote_item.get("attribution", "")
                
                quotes_list.append(quote_text)
                quotes_with_attribution.append(f'"{quote_text}" - {attribution}' if attribution else quote_text)
                
                flat[f"{prefix}_quote_{i+1}"] = quote_text
                flat[f"{prefix}_quote_{i+1}_attribution"] = attribution
        
        # Create the main list field (backward compatible - just the quote text)
        flat[f"{prefix}_list"] = "; ".join(quotes_list)
        
        # Create an enhanced list with attribution when available
        if any(isinstance(item, dict) for item in quotes_data):
            flat[f"{prefix}_with_attribution"] = "; ".join(quotes_with_attribution)
    
    def _create_summary_statistics(self, cases_data: List[Dict[str, Any]]) -> pd.DataFrame:
        """Create summary statistics DataFrame."""
        stats = []
        
        # Outcome statistics
        admissible_count = sum(1 for case in cases_data if case.get("outcome", {}).get("admissible") is True)
        total_cases = len(cases_data)
        
        stats.append({"Metric": "Total Cases", "Value": total_cases})
        stats.append({"Metric": "Evidence Admissible", "Value": admissible_count})
        stats.append({"Metric": "Evidence Excluded", "Value": total_cases - admissible_count})
        stats.append({"Metric": "Admissibility Rate", "Value": f"{(admissible_count/total_cases)*100:.1f}%"})
        
        # NZBORA breach statistics
        nzbora_cases = sum(1 for case in cases_data if case.get("nzbora_analysis", {}).get("rights_breached"))
        stats.append({"Metric": "Cases with NZBORA Breach", "Value": nzbora_cases})
        
        # Confidence score statistics
        confidence_scores = [case.get("analysis_metadata", {}).get("confidence_score", 0) for case in cases_data]
        if confidence_scores:
            stats.append({"Metric": "Average Confidence Score", "Value": f"{sum(confidence_scores)/len(confidence_scores):.2f}"})
            stats.append({"Metric": "Min Confidence Score", "Value": f"{min(confidence_scores):.2f}"})
            stats.append({"Metric": "Max Confidence Score", "Value": f"{max(confidence_scores):.2f}"})
        
        return pd.DataFrame(stats)
    
    def _create_precedent_analysis(self, cases_data: List[Dict[str, Any]]) -> pd.DataFrame:
        """Create precedent analysis DataFrame."""
        precedent_data = []
        
        for case in cases_data:
            case_name = case.get("case_identification", {}).get("case_name", "Unknown")
            precedents_cited = case.get("precedent_analysis", {}).get("precedents_cited", {})
            
            # Extract precedents from all court levels
            for court_level in ["supreme_court", "court_of_appeal", "high_court", "other_jurisdiction"]:
                court_precedents = precedents_cited.get(court_level, [])
                if isinstance(court_precedents, list):
                    for precedent in court_precedents:
                        if precedent and precedent.strip():
                            precedent_data.append({
                                "Case": case_name,
                                "Court_Level": court_level.replace("_", " ").title(),
                                "Precedent_Cited": precedent.strip(),
                                "Admissible": case.get("outcome", {}).get("admissible")
                            })
        
        return pd.DataFrame(precedent_data)
    
    def _create_outcomes_analysis(self, cases_data: List[Dict[str, Any]]) -> pd.DataFrame:
        """Create outcomes analysis DataFrame."""
        outcomes_data = []
        
        for case in cases_data:
            case_name = case.get("case_identification", {}).get("case_name", "Unknown")
            admissible = case.get("outcome", {}).get("admissible")
            
            # s30 factors
            s30_factors = case.get("s30_3c_h_factors", {})
            
            outcomes_data.append({
                "Case": case_name,
                "Admissible": admissible,
                "Seriousness_Favors_Admissibility": s30_factors.get("seriousness_favors_admissibility"),
                "Other_Investigatory_Techniques": s30_factors.get("other_investigatory_techniques"),
                "Alternative_Remedies": s30_factors.get("alternative_remedies"),
                "Breach_Avoid_Danger": s30_factors.get("breach_avoid_danger"),
                "Urgent": s30_factors.get("urgent"),
                "Effective_Credible_Justice": s30_factors.get("effective_credible_justice"),
                "Right_Important": case.get("s30_3a_rights_intrusion", {}).get("right_important"),
                "Intrusion_Serious": case.get("s30_3a_rights_intrusion", {}).get("intrusion_serious"),
                "Deliberate": case.get("s30_3b_nature_breach", {}).get("deliberate"),
                "Reckless": case.get("s30_3b_nature_breach", {}).get("reckless"),
                "Bad_Faith": case.get("s30_3b_nature_breach", {}).get("bad_faith"),
                "Inadvertent_Mistake": case.get("s30_3b_nature_breach", {}).get("inadvertent_mistake")
            })
        
        return pd.DataFrame(outcomes_data)
    
    def _create_quality_analysis(self, cases_data: List[Dict[str, Any]]) -> pd.DataFrame:
        """Create data quality analysis DataFrame."""
        quality_data = []
        
        for case in cases_data:
            case_name = case.get("case_identification", {}).get("case_name", "Unknown")
            metadata = case.get("analysis_metadata", {})
            validation = case.get("validation_metadata", {})
            
            quality_data.append({
                "Case": case_name,
                "Confidence_Score": metadata.get("confidence_score"),
                "Quality_Score": validation.get("quality_score"),
                "Error_Count": len(validation.get("errors", [])),
                "Warning_Count": len(validation.get("warnings", [])),
                "Is_Valid": validation.get("is_valid"),
                "Processed_Date": metadata.get("processed_date")
            })
        
        return pd.DataFrame(quality_data)
    
    # Additional analysis methods for the summary report
    def _get_date_range(self, cases_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Get the date range of cases."""
        years = [case.get("case_identification", {}).get("year") for case in cases_data if case.get("case_identification", {}).get("year")]
        
        if years:
            return {
                "earliest_year": min(years),
                "latest_year": max(years),
                "year_span": max(years) - min(years) + 1
            }
        return {"error": "No valid years found"}
    
    def _summarize_case_identification(self, cases_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Summarize case identification data."""
        judges = [case.get("case_identification", {}).get("judge_name") for case in cases_data]
        courts = [case.get("case_identification", {}).get("court") for case in cases_data]
        
        return {
            "unique_judges": len(set(filter(None, judges))),
            "unique_courts": len(set(filter(None, courts))),
            "most_common_court": max(set(courts), key=courts.count) if courts else None
        }
    
    def _analyze_charges(self, cases_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze charge patterns."""
        authorities = [case.get("charges_context", {}).get("prosecuting_authority") for case in cases_data]
        
        return {
            "crown_cases": authorities.count("Crown"),
            "police_cases": authorities.count("Police"),
            "regulatory_cases": authorities.count("Regulatory")
        }
    
    def _analyze_evidence(self, cases_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze evidence patterns."""
        critical_count = sum(1 for case in cases_data if case.get("evidence_details", {}).get("critical_to_crown_case") == "tick")
        
        return {
            "critical_to_crown": critical_count,
            "not_critical": len(cases_data) - critical_count,
            "critical_percentage": (critical_count / len(cases_data)) * 100 if cases_data else 0
        }
    
    def _analyze_nzbora_patterns(self, cases_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze NZBORA breach patterns."""
        all_rights = []
        for case in cases_data:
            rights = case.get("nzbora_analysis", {}).get("rights_breached", [])
            normalized_rights = [self._normalize_right_name(right.strip()) for right in rights if right.strip()]
            all_rights.extend(normalized_rights)
        
        from collections import Counter
        rights_counter = Counter(all_rights)
        
        return {
            "total_rights_breaches": len(all_rights),
            "unique_rights_types": len(rights_counter),
            "most_common_rights": dict(rights_counter.most_common(5))
        }
    
    def _normalize_right_name(self, right_name: str) -> str:
        """Normalize NZBORA right names to handle variations."""
        right_lower = right_name.lower().strip()
        
        # Normalize common variations
        if "right to refrain from making any statement" in right_lower or "right to silence" in right_lower:
            return "Right to refrain from making any statement (s 23(4))"
        elif "unreasonable search" in right_lower and "seizure" in right_lower:
            return "Right to be secure against unreasonable search and seizure (s 21)"
        elif "treated with humanity" in right_lower and "respect" in right_lower:
            return "Right to be treated with humanity and respect (s 23(5))"
        elif "consult and instruct a lawyer" in right_lower:
            return "Right to consult and instruct a lawyer (s 23(1)(b))"
        elif "double jeopardy" in right_lower:
            return "Double jeopardy protection (s 26(2))"
        elif "bodily integrity" in right_lower:
            return "Bodily integrity"
        elif "privacy" in right_lower and "rights" in right_lower:
            return "Privacy rights"
        elif "privacy" in right_lower:
            return "Privacy"
        else:
            # Return the original if no normalization rule applies
            return right_name
    
    def _analyze_s30_factors(self, cases_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze s30 factor patterns."""
        factor_analysis = {}
        
        factor_fields = [
            "seriousness_favors_admissibility",
            "other_investigatory_techniques", 
            "alternative_remedies",
            "breach_avoid_danger",
            "urgent",
            "effective_credible_justice"
        ]
        
        for field in factor_fields:
            tick_count = sum(1 for case in cases_data if case.get("s30_3c_h_factors", {}).get(field) == "tick")
            factor_analysis[field] = {
                "tick_count": tick_count,
                "percentage": (tick_count / len(cases_data)) * 100 if cases_data else 0
            }
        
        return factor_analysis
    
    def _analyze_precedent_usage(self, cases_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze precedent citation patterns."""
        all_precedents = []
        for case in cases_data:
            precedents_cited = case.get("precedent_analysis", {}).get("precedents_cited", {})
            
            # Extract precedents from all court levels
            for court_level in ["supreme_court", "court_of_appeal", "high_court", "other_jurisdiction"]:
                court_precedents = precedents_cited.get(court_level, [])
                if isinstance(court_precedents, list):
                    all_precedents.extend([p.strip() for p in court_precedents if p and p.strip()])
        
        from collections import Counter
        precedent_counter = Counter(all_precedents)
        
        return {
            "total_precedents_cited": len(all_precedents),
            "unique_precedents": len(precedent_counter),
            "most_cited_precedents": dict(precedent_counter.most_common(10)),
            "average_precedents_per_case": len(all_precedents) / len(cases_data) if cases_data else 0
        }
    
    def _summarize_outcomes(self, cases_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Summarize case outcomes."""
        admissible = sum(1 for case in cases_data if case.get("outcome", {}).get("admissible") is True)
        excluded = sum(1 for case in cases_data if case.get("outcome", {}).get("admissible") is False)
        
        return {
            "admissible_count": admissible,
            "excluded_count": excluded,
            "admissible_percentage": (admissible / len(cases_data)) * 100 if cases_data else 0,
            "excluded_percentage": (excluded / len(cases_data)) * 100 if cases_data else 0
        }
    
    def _calculate_quality_metrics(self, cases_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate overall data quality metrics."""
        confidence_scores = [case.get("analysis_metadata", {}).get("confidence_score", 0) for case in cases_data]
        quality_scores = [case.get("validation_metadata", {}).get("quality_score", 0) for case in cases_data if case.get("validation_metadata")]
        
        return {
            "average_confidence": sum(confidence_scores) / len(confidence_scores) if confidence_scores else 0,
            "average_quality": sum(quality_scores) / len(quality_scores) if quality_scores else 0,
            "high_confidence_cases": sum(1 for score in confidence_scores if score >= 0.8),
            "low_confidence_cases": sum(1 for score in confidence_scores if score < 0.5)
        }
    
    def _analyze_temporal_patterns(self, cases_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze temporal patterns in cases."""
        years = [case.get("case_identification", {}).get("year") for case in cases_data if case.get("case_identification", {}).get("year")]
        
        from collections import Counter
        year_counter = Counter(years)
        
        return {
            "cases_by_year": dict(year_counter),
            "most_active_year": year_counter.most_common(1)[0] if year_counter else None,
            "year_range": max(years) - min(years) + 1 if years else 0
        }
