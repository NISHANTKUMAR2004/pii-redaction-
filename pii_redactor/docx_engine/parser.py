"""
DOCX document engine parsing paragraphs, tables, headers, footers, and exporting redacted files.
"""

import time
from collections import Counter
from pathlib import Path
from typing import Dict, List, Optional
import docx
from docx.text.paragraph import Paragraph

from pii_redactor.detection.hybrid_detector import HybridDetector
from pii_redactor.docx_engine.run_redactor import replace_entities_in_paragraph
from pii_redactor.logger import get_logger
from pii_redactor.models.entity import PIIEntity
from pii_redactor.models.redaction import RedactionMapping, RedactionResult
from pii_redactor.replacement.consistent_faker import ConsistentFakerReplacer

logger = get_logger("docx_parser")


class DocxRedactorEngine:
    """
    Complete DOCX document parser and redactor preserving document structure
    and formatting.
    """

    def __init__(
        self,
        detector: Optional[HybridDetector] = None,
        replacer: Optional[ConsistentFakerReplacer] = None,
    ) -> None:
        self.detector = detector or HybridDetector()
        self.replacer = replacer or ConsistentFakerReplacer()

    def redact_document(self, input_path: str, output_path: str) -> RedactionResult:
        """
        Reads input DOCX document, scans all text elements (body, tables, headers, footers),
        redacts detected PII entities while preserving formatting, and saves the output.

        Args:
            input_path: File path to source DOCX file.
            output_path: Destination file path for redacted DOCX file.

        Returns:
            RedactionResult summary object.
        """
        start_time = time.time()
        inp_p = Path(input_path)
        out_p = Path(output_path)

        if not inp_p.exists():
            raise FileNotFoundError(f"Input document not found: {input_path}")

        logger.info(f"Loading DOCX document: {input_path}")
        doc = docx.Document(input_path)

        all_detected_entities: List[PIIEntity] = []
        entity_counts: Counter = Counter()

        # 1. Process Body Paragraphs
        for para in doc.paragraphs:
            detected, redacted = self._process_paragraph(para)
            all_detected_entities.extend(detected)
            for e in detected:
                entity_counts[e.entity_type.value] += 1

        # 2. Process Tables
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    for para in cell.paragraphs:
                        detected, redacted = self._process_paragraph(para)
                        all_detected_entities.extend(detected)
                        for e in detected:
                            entity_counts[e.entity_type.value] += 1

        # 3. Process Headers & Footers across all sections
        for section in doc.sections:
            if section.header:
                for para in section.header.paragraphs:
                    detected, redacted = self._process_paragraph(para)
                    all_detected_entities.extend(detected)
                    for e in detected:
                        entity_counts[e.entity_type.value] += 1
            if section.footer:
                for para in section.footer.paragraphs:
                    detected, redacted = self._process_paragraph(para)
                    all_detected_entities.extend(detected)
                    for e in detected:
                        entity_counts[e.entity_type.value] += 1

        # Save output document
        out_p.parent.mkdir(parents=True, exist_ok=True)
        doc.save(output_path)
        elapsed = time.time() - start_time

        # Prepare mappings snapshot
        mappings_snapshot = [
            RedactionMapping(
                entity_type=k[0],
                original_text=k[1],
                replacement_text=v,
            )
            for k, v in self.replacer.get_all_mappings().items()
        ]

        logger.info(
            f"Successfully redacted document in {elapsed:.2f}s. Saved to: {output_path}"
        )

        return RedactionResult(
            input_file=input_path,
            output_file=output_path,
            total_entities_detected=len(all_detected_entities),
            total_entities_redacted=len(all_detected_entities),
            entity_type_counts=dict(entity_counts),
            detected_entities=all_detected_entities,
            replacement_mappings=mappings_snapshot,
            processing_time_seconds=elapsed,
        )

    def _process_paragraph(self, paragraph: Paragraph) -> tuple[List[PIIEntity], int]:
        text = paragraph.text
        if not text or not text.strip():
            return [], 0

        # Detect entities in paragraph text
        entities = self.detector.detect(text)
        if not entities:
            return [], 0

        # Obtain consistent fake replacement strings
        replacements = [
            self.replacer.get_replacement(e.entity_type, e.text) for e in entities
        ]

        # Apply run-level redaction preserving formatting
        count = replace_entities_in_paragraph(paragraph, entities, replacements)
        return entities, count
