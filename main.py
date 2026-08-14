"""
PII Redaction Tool - Main Application Entrypoint.

Usage:
  python main.py input.docx output.docx [--report] [--json report.json]
  python main.py redact input.docx output.docx
  python main.py evaluate --dataset sample_data/annotated_ground_truth.json
"""

import sys
from pii_redactor.cli.app import app


def main() -> None:
    """
    Entrypoint handling flexible positional arguments or Typer subcommands.
    """
    # If invoked directly with positional docx arguments: python main.py input.docx output.docx
    if len(sys.argv) >= 3 and sys.argv[1] not in ["redact", "evaluate", "--help"]:
        # Prepend 'redact' subcommand dynamically for seamless user experience
        sys.argv.insert(1, "redact")

    app()


if __name__ == "__main__":
    main()
