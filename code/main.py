#!/usr/bin/env python3
"""
NZBORA Legal Case Analysis Tool - Main Entry Point

This tool systematically analyzes New Zealand District Court cases involving 
s30 of the Evidence Act 2006 and the New Zealand Bill of Rights Act 1990.

Usage:
    python main.py process --pdf-dir /path/to/pdfs
    python main.py analyze-single /path/to/case.pdf
    python main.py export --format excel
    python main.py stats
    python main.py validate
    python main.py test --test-api

For more information, run: python main.py --help
"""

if __name__ == '__main__':
    from src.cli import cli
    cli()
