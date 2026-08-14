"""
spaCy NER detector wrapper for contextual PII entities (PERSON, ORG, GPE, DATE).
"""

from typing import Dict, List, Optional
import spacy
from spacy.language import Language

from pii_redactor.detection.base import BaseDetector
from pii_redactor.models.entity import PIIEntity, PIIType
from pii_redactor.logger import get_logger

logger = get_logger("spacy_detector")


class SpacyDetector(BaseDetector):
    """
    Wraps spaCy NLP model to perform Named Entity Recognition (NER).
    """

    def __init__(self, model_name: str = "en_core_web_sm") -> None:
        self.model_name = model_name
        self.nlp: Optional[Language] = self._load_model()
        self._label_map: Dict[str, PIIType] = {
            "PERSON": PIIType.FULL_NAME,
            "ORG": PIIType.COMPANY_NAME,
            "GPE": PIIType.ADDRESS,
            "LOC": PIIType.ADDRESS,
            "DATE": PIIType.DATE_OF_BIRTH,
        }

    def _load_model(self) -> Optional[Language]:
        try:
            return spacy.load(self.model_name)
        except Exception:
            logger.warning(
                f"spaCy model '{self.model_name}' not found. Attempting to download..."
            )
            try:
                from spacy.cli import download
                download(self.model_name)
                return spacy.load(self.model_name)
            except Exception as e:
                logger.error(f"Failed to load/download spaCy model '{self.model_name}': {e}")
                return None

    @property
    def name(self) -> str:
        return "spacy_detector"

    def detect(self, text: str) -> List[PIIEntity]:
        """
        Executes spaCy NER model over text and maps label types to PIIType enums.

        Args:
            text: Raw input text string.

        Returns:
            List of detected PIIEntity objects.
        """
        if not self.nlp:
            logger.warning("spaCy model is not loaded. Skipping spaCy detection.")
            return []

        doc = self.nlp(text)
        entities: List[PIIEntity] = []

        for ent in doc.ents:
            if ent.label_ in self._label_map:
                pii_type = self._label_map[ent.label_]
                entities.append(
                    PIIEntity(
                        entity_type=pii_type,
                        start_char=ent.start_char,
                        end_char=ent.end_char,
                        text=ent.text,
                        confidence=0.80,
                        detector_source=self.name,
                        is_validated=True,
                    )
                )

        return entities
