"""
Hybrid detection pipeline combining Regex, Microsoft Presidio, and spaCy NER engines.
"""

from typing import List, Optional
from pii_redactor.config import DetectorConfig
from pii_redactor.detection.base import BaseDetector
from pii_redactor.detection.merger import merge_and_deduplicate
from pii_redactor.detection.presidio_detector import PresidioDetector
from pii_redactor.detection.regex_detector import RegexDetector
from pii_redactor.detection.spacy_detector import SpacyDetector
from pii_redactor.logger import get_logger
from pii_redactor.models.entity import PIIEntity

logger = get_logger("hybrid_detector")


class HybridDetector(BaseDetector):
    """
    Orchestrates multiple detection algorithms into a single hybrid pipeline.
    """

    def __init__(self, config: Optional[DetectorConfig] = None) -> None:
        self.config = config or DetectorConfig()
        self.detectors: List[BaseDetector] = []

        if self.config.enable_regex:
            self.detectors.append(RegexDetector())
        if self.config.enable_presidio:
            self.detectors.append(PresidioDetector())
        if self.config.enable_spacy:
            self.detectors.append(SpacyDetector())

        logger.info(
            f"Initialized HybridDetector with active detectors: {[d.name for d in self.detectors]}"
        )

    @property
    def name(self) -> str:
        return "hybrid_detector"

    def detect(self, text: str) -> List[PIIEntity]:
        """
        Executes all active detectors in sequence, filters by confidence threshold,
        and deduplicates overlapping entity spans.

        Args:
            text: Raw input text string.

        Returns:
            Deduplicated, high-precision list of PIIEntity objects.
        """
        if not text.strip():
            return []

        raw_candidates: List[PIIEntity] = []

        for detector in self.detectors:
            try:
                results = detector.detect(text)
                logger.debug(
                    f"Detector '{detector.name}' found {len(results)} raw entity candidates."
                )
                raw_candidates.extend(results)
            except Exception as e:
                logger.error(f"Error executing detector '{detector.name}': {e}")

        # Filter candidates below minimum confidence threshold
        threshold = self.config.min_confidence_score
        filtered_candidates = [
            e for e in raw_candidates if e.confidence >= threshold
        ]

        # Merge overlapping spans and deduplicate
        final_entities = merge_and_deduplicate(filtered_candidates)
        logger.info(
            f"Hybrid detection completed: {len(raw_candidates)} raw -> {len(final_entities)} deduplicated entities."
        )

        return final_entities
