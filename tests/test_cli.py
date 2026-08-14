"""
Integration tests for Typer CLI commands.
"""

from pathlib import Path
from typer.testing import CliRunner
from pii_redactor.cli.app import app

runner = CliRunner()


def test_cli_redact_command(sample_docx_file: str, tmp_path: Path):
    output_docx = str(tmp_path / "cli_output.docx")
    result = runner.invoke(app, ["redact", sample_docx_file, output_docx, "--report"])

    assert result.exit_code == 0
    assert Path(output_docx).exists()
    assert "Redaction complete" in result.output


def test_cli_evaluate_command(tmp_path: Path):
    result = runner.invoke(app, ["evaluate"])
    assert result.exit_code == 0
    assert "PII Redaction Evaluation Benchmark" in result.output
