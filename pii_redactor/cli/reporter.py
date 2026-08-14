"""
Rich terminal visualization and JSON report generation utilities.
"""

import json
from pathlib import Path
from typing import Optional
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from pii_redactor.models.metrics import EvaluationMetrics
from pii_redactor.models.redaction import RedactionResult

console = Console()


def print_redaction_summary(result: RedactionResult) -> None:
    """
    Renders a styled Rich table summarizing document redaction statistics.

    Args:
        result: RedactionResult instance.
    """
    table = Table(title="[bold green]PII Redaction Process Complete[/bold green]")
    table.add_column("Property", style="cyan", no_wrap=True)
    table.add_column("Value", style="magenta")

    table.add_row("Input File", result.input_file)
    table.add_row("Output File", result.output_file)
    table.add_row("Total Entities Detected", str(result.total_entities_detected))
    table.add_row("Total Entities Redacted", str(result.total_entities_redacted))
    table.add_row("Processing Time", f"{result.processing_time_seconds:.3f} seconds")

    console.print()
    console.print(table)

    if result.entity_type_counts:
        count_table = Table(title="[bold yellow]Entities Detected Breakdown[/bold yellow]")
        count_table.add_column("PII Entity Type", style="cyan")
        count_table.add_column("Count", style="green")

        for pii_type, count in result.entity_type_counts.items():
            count_table.add_row(pii_type, str(count))

        console.print(count_table)


def print_evaluation_report(metrics: EvaluationMetrics) -> None:
    """
    Renders styled evaluation metrics panel and table.

    Args:
        metrics: EvaluationMetrics object.
    """
    table = Table(title="[bold blue]PII Redaction Evaluation Benchmark[/bold blue]")
    table.add_column("Metric", style="cyan")
    table.add_column("Score", style="green")

    table.add_row("Precision", f"{metrics.precision:.4f} ({metrics.precision * 100:.1f}%)")
    table.add_row("Recall", f"{metrics.recall:.4f} ({metrics.recall * 100:.1f}%)")
    table.add_row("F1 Score", f"{metrics.f1_score:.4f} ({metrics.f1_score * 100:.1f}%)")
    table.add_row("Accuracy", f"{metrics.accuracy:.4f} ({metrics.accuracy * 100:.1f}%)")
    table.add_row("False Positive Rate (FPR)", f"{metrics.false_positive_rate:.4f}")
    table.add_row("False Negative Rate (FNR)", f"{metrics.false_negative_rate:.4f}")
    table.add_row("Detection Coverage", f"{metrics.detection_coverage:.4f} ({metrics.detection_coverage * 100:.1f}%)")
    table.add_row("Replacement Consistency", f"{metrics.replacement_consistency:.4f} ({metrics.replacement_consistency * 100:.1f}%)")

    console.print()
    console.print(table)


def export_json_report(data: dict, output_path: str) -> None:
    """
    Exports dictionary data to formatted JSON file.

    Args:
        data: Dictionary payload.
        output_path: Path to output JSON file.
    """
    p = Path(output_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    console.print(f"[bold green]Report exported to JSON:[/bold green] {output_path}")
