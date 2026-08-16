"""Command-line interface for the NZBORA legal case analysis tool."""
import click
import os
import sys
import logging

# Add the parent directory to the path to import our modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import *
from src.case_processor import CaseProcessor
from src.export_tools import CaseDataExporter


def _require_api_key():
    """Exit if no API key is configured (commands that call the Anthropic API)."""
    if not ANTHROPIC_API_KEY:
        click.echo(
            "ANTHROPIC_API_KEY is not set. Copy .env.example to .env and add your Anthropic API key.",
            err=True,
        )
        sys.exit(1)


def _case_processor_config(extra=None):
    """Config dict suitable for CaseProcessor (includes paths and API settings)."""
    d = {
        "ANTHROPIC_API_KEY": ANTHROPIC_API_KEY,
        "CLAUDE_MODEL": CLAUDE_MODEL,
        "MAX_RETRIES": MAX_RETRIES,
        "OCR_ENABLED": OCR_ENABLED,
        "OCR_LANGUAGE": OCR_LANGUAGE,
        "DATA_DIR": DATA_DIR,
        "CASES_DIR": CASES_DIR,
        "SUMMARIES_DIR": SUMMARIES_DIR,
        "EXPORTS_DIR": EXPORTS_DIR,
        "PROMPTS_DIR": PROMPTS_DIR,
        "SCHEMA_VERSION": SCHEMA_VERSION,
        "PROMPT_TEMPLATES": PROMPT_TEMPLATES,
        "MAX_TOKENS": MAX_TOKENS,
        "TEMPERATURE": TEMPERATURE,
    }
    if extra:
        d.update(extra)
    return d


# Configure logging
def setup_logging(verbose: bool = False):
    """Set up logging configuration."""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('nzbora_analysis.log'),
            logging.StreamHandler()
        ]
    )

@click.group()
@click.option('--verbose', '-v', is_flag=True, help='Enable verbose logging')
def cli(verbose):
    """NZBORA Legal Case Analysis Tool - Process and analyze District Court s30/NZBORA cases."""
    setup_logging(verbose)

@cli.command()
@click.option('--pdf-dir', '-d', required=True, type=click.Path(exists=True), 
              help='Directory containing PDF files to process')
@click.option('--resume-from', '-r', help='Case name to resume processing from')
@click.option('--batch-size', '-b', default=5, help='Number of PDFs to process in one batch')
@click.option('--model', '-m', default=None,
              help='Override the model, e.g. claude-opus-5 or claude-sonnet-4-20250514')
@click.option('--schema', default=None, help='Schema version to extract against (1.0 or 2.0)')
@click.option('--run-tag', default=None,
              help='Label for this run. Output goes to data/<tag>/ instead of data/, so '
                   'runs on different models or schemas do not overwrite each other.')
def process(pdf_dir, resume_from, batch_size, model, schema, run_tag):
    """Process a batch of PDF files for legal case analysis."""
    _require_api_key()
    click.echo("Starting NZBORA case analysis...")
    click.echo(f"PDF directory: {pdf_dir}")

    if resume_from:
        click.echo(f"Resuming from: {resume_from}")

    overrides = {"BATCH_SIZE": batch_size}
    if model:
        overrides["CLAUDE_MODEL"] = model
    if schema:
        overrides["SCHEMA_VERSION"] = str(schema)

    # A tagged run writes to its own tree. This is what makes the schema-effect
    # and model-effect comparisons possible: each run must survive the next one.
    if run_tag:
        run_root = os.path.join(DATA_DIR, run_tag)
        overrides.update({
            "DATA_DIR": run_root,
            "CASES_DIR": os.path.join(run_root, "cases"),
            "SUMMARIES_DIR": os.path.join(run_root, "summaries"),
            "EXPORTS_DIR": os.path.join(run_root, "exports"),
        })

    config_dict = _case_processor_config(overrides)
    click.echo(f"Model:  {config_dict['CLAUDE_MODEL']}")
    click.echo(f"Schema: {config_dict['SCHEMA_VERSION']}")
    click.echo(f"Output: {config_dict['CASES_DIR']}")
    
    try:
        processor = CaseProcessor(config_dict)
        
        with click.progressbar(length=100, label='Processing PDFs') as bar:
            # This is a simplified progress bar - in reality, we'd need to modify
            # the processor to provide progress callbacks
            results = processor.process_pdf_batch(pdf_dir, resume_from)
            bar.update(100)
        
        # Display results
        click.echo("\nProcessing results:")
        click.echo(f"Successful: {results['successful']}")
        click.echo(f"Failed: {results['failed']}")
        click.echo(f"Skipped: {results['skipped']}")
        click.echo(f"Total processed: {results['processed']}")
        
        if results.get('summary_file'):
            click.echo(f"Summary saved to: {results['summary_file']}")
        
        # Show any failures
        if results['failed'] > 0:
            click.echo("\nFailed files:")
            for detail in results['processing_details']:
                if detail['status'] in ['failed', 'error']:
                    click.echo(f"   - {detail['file']}: {detail.get('error', 'Unknown error')}")
        
    except Exception as e:
        click.echo(f"Error during processing: {str(e)}", err=True)
        sys.exit(1)

@cli.command()
@click.argument('pdf_file', type=click.Path(exists=True))
@click.option('--model', '-m', default=None, help='Override the model for this run')
@click.option('--schema', default=None, help='Schema version to extract against (1.0 or 2.0)')
def analyze_single(pdf_file, model, schema):
    """Analyze a single PDF file."""
    _require_api_key()
    click.echo(f"Analyzing single file: {pdf_file}")

    overrides = {}
    if model:
        overrides["CLAUDE_MODEL"] = model
    if schema:
        overrides["SCHEMA_VERSION"] = str(schema)
    config_dict = _case_processor_config(overrides)
    click.echo(f"Model: {config_dict['CLAUDE_MODEL']}  Schema: {config_dict['SCHEMA_VERSION']}")
    
    try:
        processor = CaseProcessor(config_dict)
        
        with click.progressbar(length=100, label='Analyzing PDF') as bar:
            result = processor.process_single_pdf(pdf_file)
            bar.update(100)
        
        if result and result.get('success'):
            click.echo("\nAnalysis completed successfully.")
            click.echo(f"Case: {result.get('case_name', 'Unknown')}")
            click.echo(f"Output file: {result.get('case_file')}")
            click.echo(f"Confidence: {result.get('confidence_score', 'N/A')}")
            click.echo(f"Quality: {result.get('validation_score', 'N/A')}")
        else:
            error_msg = result.get('error', 'Unknown error') if result else 'Analysis failed'
            click.echo(f"Analysis failed: {error_msg}", err=True)
            sys.exit(1)
            
    except Exception as e:
        click.echo(f"Error during analysis: {str(e)}", err=True)
        sys.exit(1)

@cli.command()
@click.option('--format', '-f', type=click.Choice(['csv', 'excel', 'json']), default='excel',
              help='Export format')
@click.option('--output', '-o', help='Output filename (optional)')
def export(format, output):
    """Export processed case data for analysis."""
    click.echo(f"Exporting data in {format.upper()} format...")
    
    config_dict = {
        "DATA_DIR": DATA_DIR,
        "CASES_DIR": CASES_DIR,
        "EXPORTS_DIR": EXPORTS_DIR
    }
    
    try:
        exporter = CaseDataExporter(config_dict)
        
        if format == 'csv':
            output_path = exporter.export_to_csv(output)
        elif format == 'excel':
            output_path = exporter.export_to_excel(output)
        elif format == 'json':
            output_path = exporter.export_summary_report(output)
        
        click.echo(f"Export completed: {output_path}")
        
    except Exception as e:
        click.echo(f"Export failed: {str(e)}", err=True)
        sys.exit(1)

@cli.command()
def stats():
    """Show statistics about processed cases."""
    click.echo("Processing statistics")
    
    config_dict = _case_processor_config()
    
    try:
        processor = CaseProcessor(config_dict)
        stats = processor.get_processing_stats()
        
        click.echo(f"\nCases directory: {stats['cases_directory']}")
        click.echo(f"Total processed cases: {stats['total_processed_cases']}")
        
        if stats['recent_cases']:
            click.echo("\nRecent cases:")
            for case in stats['recent_cases']:
                click.echo(f"   - {case['case_name']} (Confidence: {case['confidence_score']})")
        
    except Exception as e:
        click.echo(f"Error getting statistics: {str(e)}", err=True)
        sys.exit(1)

@cli.command()
def validate():
    """Validate all processed case data."""
    click.echo("Validating processed case data...")
    
    config_dict = {
        "CASES_DIR": CASES_DIR,
        "DATA_DIR": DATA_DIR,
        "EXPORTS_DIR": EXPORTS_DIR
    }
    
    try:
        from src.data_validator import CaseDataValidator
        
        validator = CaseDataValidator()
        
        # Load all cases
        exporter = CaseDataExporter(config_dict)
        cases_data = exporter._load_all_cases()
        
        if not cases_data:
            click.echo("No case data found to validate")
            return
        
        # Validate batch
        batch_results = validator.validate_batch_data(cases_data)
        
        click.echo("\nValidation results:")
        click.echo(f"Total cases: {batch_results['total_cases']}")
        click.echo(f"Valid cases: {batch_results['valid_cases']}")
        click.echo(f"Invalid cases: {batch_results['invalid_cases']}")
        click.echo(f"Average quality score: {batch_results['average_quality_score']}")
        
        # Show problem cases
        problem_cases = [case for case in batch_results['validation_summary'] 
                        if not case['is_valid'] or case['quality_score'] < 0.7]
        
        if problem_cases:
            click.echo(f"\nCases needing attention ({len(problem_cases)}):")
            for case in problem_cases[:5]:  # Show first 5
                click.echo(f"   - {case['case_name']}: Quality {case['quality_score']}, "
                          f"Errors: {case['error_count']}, Warnings: {case['warning_count']}")
        
    except Exception as e:
        click.echo(f"Validation failed: {str(e)}", err=True)
        sys.exit(1)

@cli.command()
@click.option('--test-api', is_flag=True, help='Test API connection')
@click.option('--test-pdf', help='Test PDF extraction with a file')
def test(test_api, test_pdf):
    """Test various components of the analysis tool."""
    click.echo("Running system tests...")
    
    if test_api:
        _require_api_key()
        click.echo("\nTesting API connection...")
        try:
            from src.ai_analyzer import LegalCaseAnalyzer
            analyzer = LegalCaseAnalyzer(ANTHROPIC_API_KEY, CLAUDE_MODEL)
            
            # Simple test message
            test_result = analyzer.client.messages.create(
                model=CLAUDE_MODEL,
                max_tokens=100,
                messages=[{"role": "user", "content": "Hello, are you working?"}]
            )
            
            if test_result:
                click.echo("API connection successful")
            else:
                click.echo("API connection failed")
                
        except Exception as e:
            click.echo(f"API test failed: {str(e)}")
    
    if test_pdf:
        click.echo(f"\nTesting PDF extraction: {test_pdf}")
        try:
            from src.pdf_extractor import PDFExtractor
            extractor = PDFExtractor()
            
            if not os.path.exists(test_pdf):
                click.echo(f"PDF file not found: {test_pdf}")
                return
            
            text = extractor.extract_text(test_pdf)
            
            if text:
                click.echo(f"PDF extraction successful ({len(text)} characters)")
                click.echo(f"Preview: {text[:200]}...")
            else:
                click.echo("PDF extraction failed")
                
        except Exception as e:
            click.echo(f"PDF test failed: {str(e)}")
    
    if not test_api and not test_pdf:
        click.echo("Checking directory structure...")
        
        directories = [DATA_DIR, CASES_DIR, SUMMARIES_DIR, EXPORTS_DIR, PROMPTS_DIR]
        for directory in directories:
            if os.path.exists(directory):
                click.echo(f"OK: {directory}")
            else:
                click.echo(f"Missing: {directory}")
        
        # Check for prompt template
        template_path = os.path.join(PROMPTS_DIR, "analysis_template.txt")
        if os.path.exists(template_path):
            click.echo("Analysis template found")
        else:
            click.echo("Analysis template missing")

if __name__ == '__main__':
    cli()
