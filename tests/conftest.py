"""
Shared pytest fixtures and test utilities.
"""

from pathlib import Path
import docx
import pytest
from pii_redactor.config import Settings
from pii_redactor.detection.hybrid_detector import HybridDetector
from pii_redactor.replacement.consistent_faker import ConsistentFakerReplacer


@pytest.fixture
def test_settings() -> Settings:
    """Provides test application settings."""
    return Settings(log_level="DEBUG")


@pytest.fixture
def hybrid_detector(test_settings) -> HybridDetector:
    """Provides a HybridDetector instance."""
    return HybridDetector(config=test_settings.detectors)


@pytest.fixture
def faker_replacer() -> ConsistentFakerReplacer:
    """Provides a seeded ConsistentFakerReplacer instance."""
    return ConsistentFakerReplacer(seed=42)


@pytest.fixture
def sample_docx_file(tmp_path: Path) -> str:
    """
    Creates a temporary synthetic DOCX file containing formatted text, tables, and PII.

    Returns:
        Absolute string path to created DOCX file.
    """
    file_path = tmp_path / "test_input.docx"
    doc = docx.Document()

    # Add paragraph with bold/italic formatting
    p1 = doc.add_paragraph()
    p1.add_run("User ").bold = True
    p1.add_run("John Smith ").italic = True
    p1.add_run("with email john.smith@gmail.com and phone 415-555-0199.")

    # Add paragraph with SSN & Credit Card
    p2 = doc.add_paragraph("SSN: 123-45-6789, Credit Card: 4532-0150-1234-5678.")

    # Add Table
    table = doc.add_table(rows=2, cols=2)
    cell = table.cell(0, 0)
    cell.text = "PAN: ABCDE1234F"

    # Add Header
    section = doc.sections[0]
    section.header.paragraphs[0].text = "Confidential - Contact: Alice Johnson"

    doc.save(str(file_path))
    return str(file_path)
