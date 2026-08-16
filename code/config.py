"""Configuration settings for the NZBORA legal case analysis tool."""
import os
from dotenv import load_dotenv

# Load .env from project root (not committed; see .env.example)
load_dotenv()

# API: set ANTHROPIC_API_KEY in the environment or a local .env file
ANTHROPIC_API_KEY = (os.environ.get("ANTHROPIC_API_KEY") or "").strip()

# Directory Configuration
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(PROJECT_ROOT, "data")
CASES_DIR = os.path.join(DATA_DIR, "cases")
SUMMARIES_DIR = os.path.join(DATA_DIR, "summaries")
EXPORTS_DIR = os.path.join(DATA_DIR, "exports")
PROMPTS_DIR = os.path.join(PROJECT_ROOT, "prompts")

# Processing Configuration
# --- Extraction schema ---------------------------------------------------
# "1.0" = original schema (tick/cross/na; flat outcome for DC/HC, nested for
#         CA/SC). Retained so the September 2025 run can be reproduced.
# "2.0" = revised schema. Separates whether a s30(3) factor was ENGAGED from
#         the DIRECTION the court said it pointed; adds s30(3)(c); moves
#         "effective and credible system of justice" out of the s30(3) block
#         (it belongs to the s30(2)(b) balance); unifies the outcome structure
#         across all courts; preserves verbatim citation strings; records
#         appellate posture.
SCHEMA_VERSION = "2.0"
PROMPT_TEMPLATES = {
    "1.0": "analysis_template.txt",
    "2.0": "analysis_template_v2.txt",
}

# --- Models --------------------------------------------------------------
# Pinned (dated) identifiers only. Floating aliases such as "claude-opus-5"
# move without notice, which would make a run irreproducible - the precise
# failure this project is now documenting.
#
# NOTE: claude-sonnet-4-20250514, used for the September 2025 extraction, was
# retired from the API and returned 404 on 30 July 2026. That run therefore
# cannot be reproduced, and no comparison against it can hold the model
# constant. See "re-run protocol.md" s 5.
CLAUDE_MODEL = "claude-opus-4-5-20251101"
COMPARISON_MODEL = "claude-sonnet-4-5-20250929"   # nearest survivor to the v1 model
LEGACY_MODEL = "claude-sonnet-4-20250514"         # RETIRED - v1 run only, no longer callable

MAX_RETRIES = 3
MAX_TOKENS = 16000   # v1 used 4000, which truncated long appellate judgments
TEMPERATURE = 0.0    # v1 used 0.1; determinism matters more than variety here

# Completeness is NOT accuracy. Retained as a diagnostic only.
# Manual review should be driven by a random sample, not by this threshold.
COMPLETENESS_FLAG_THRESHOLD = 0.7
MANUAL_AUDIT_SAMPLE_SIZE = 50   # random sample for the accuracy audit
MANUAL_AUDIT_SEED = 20260729    # fixed so the sample is reproducible

BATCH_SIZE = 5  # Number of PDFs to process in one batch

# PDF Processing Configuration
OCR_ENABLED = True
OCR_LANGUAGE = "eng"
MAX_PDF_PAGES = 200  # Safety limit for very large documents
