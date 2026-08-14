"""
Unit tests for DOCX engine and run-level formatting redactor.
"""

from pathlib import Path
import docx
from pii_redactor.docx_engine.parser import DocxRedactorEngine


def test_docx_redaction_flow(sample_docx_file: str, tmp_path: Path):
    output_path = str(tmp_path / "redacted_output.docx")
    engine = DocxRedactorEngine()

    result = engine.redact_document(sample_docx_file, output_path)

    assert result.total_entities_detected > 0
    assert Path(output_path).exists()

    # Re-open redacted document and verify original PII is absent
    doc = docx.Document(output_path)
    full_text = " ".join([p.text for p in doc.paragraphs])

    assert "john.smith@gmail.com" not in full_text
    assert "123-45-6789" not in full_text
    assert "4532-0150-1234-5678" not in full_text
