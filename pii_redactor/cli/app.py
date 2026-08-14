"""
Typer CLI application commands for PII Redaction Tool.
"""

from pathlib import Path
from typing import Optional
import typer
from rich.console import Console

from pii_redactor.config import Settings
from pii_redactor.detection.hybrid_detector import HybridDetector
from pii_redactor.docx_engine.parser import DocxRedactorEngine
from pii_redactor.evaluation.benchmark import EvaluatorPipeline
from pii_redactor.logger import get_logger
from pii_redactor.cli.reporter import (
    export_json_report,
    print_evaluation_report,
    print_redaction_summary,
)

app = typer.Typer(
    help="Production-grade PII Redaction Tool for DOCX files",
    add_completion=False,
)
console = Console()


@app.command("redact")
def redact_command(
    input_file: str = typer.Argument(..., help="Path to input DOCX file"),
    output_file: str = typer.Argument(..., help="Path to output redacted DOCX file"),
    report: bool = typer.Option(False, "--report", "-r", help="Print summary report to terminal"),
    json_report: Optional[str] = typer.Option(None, "--json", "-j", help="Export summary report to JSON file"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Enable verbose DEBUG logging"),
) -> None:
    """
    Redacts PII entities from input DOCX file and saves redacted copy.
    """
    log_level = "DEBUG" if verbose else "INFO"
    logger = get_logger("cli", level=log_level)

    logger.info(f"Starting redaction process for: {input_file}")
    
    settings = Settings(log_level=log_level)
    detector = HybridDetector(config=settings.detectors)
    engine = DocxRedactorEngine(detector=detector)

    try:
        result = engine.redact_document(input_file, output_file)
        
        if report or verbose:
            print_redaction_summary(result)

        if json_report:
            export_json_report(result.model_dump(), json_report)

        console.print(f"[bold green][+] Redaction complete![/bold green] File saved to [cyan]{output_file}[/cyan]")
    except Exception as e:
        logger.error(f"Redaction failed: {e}")
        console.print(f"[bold red][X] Redaction failed:[/bold red] {e}")
        raise typer.Exit(code=1)


@app.command("evaluate")
def evaluate_command(
    dataset_file: str = typer.Option(
        "sample_data/annotated_ground_truth.json",
        "--dataset",
        "-d",
        help="Path to annotated ground truth JSON file",
    ),
    json_report: Optional[str] = typer.Option(None, "--json", "-j", help="Export evaluation metrics to JSON file"),
) -> None:
    """
    Runs evaluation benchmark pipeline against ground-truth dataset.
    """
    console.print("[bold yellow]Running PII Detection Evaluation Pipeline...[/bold yellow]")
    detector = HybridDetector()
    pipeline = EvaluatorPipeline(detector=detector)

    try:
        metrics = pipeline.evaluate_dataset(dataset_file)
        print_evaluation_report(metrics)

        if json_report:
            export_json_report(metrics.model_dump(), json_report)
    except Exception as e:
        console.print(f"[bold red][X] Evaluation failed:[/bold red] {e}")
        raise typer.Exit(code=1)
