"""
Package exports for DOCX document engine modules.
"""

from pii_redactor.docx_engine.parser import DocxRedactorEngine
from pii_redactor.docx_engine.run_redactor import replace_entities_in_paragraph

__all__ = [
    "DocxRedactorEngine",
    "replace_entities_in_paragraph",
]
