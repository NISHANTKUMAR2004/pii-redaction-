"""
Microsoft Presidio Analyzer Engine wrapper for contextual PII detection.
"""

from typing import Dict, List, Optional
from presidio_analyzer import AnalyzerEngine
from presidio_analyzer.nlp_engine import NlpEngineProvider

from pii_redactor.detection.base import BaseDetector
from pii_redactor.models.entity import PIIEntity, PIIType
from pii_redactor.logger import get_logger

logger = get_logger("presidio_detector")


class PresidioDetector(BaseDetector):
    """
    Wraps Microsoft Presidio Analyzer Engine to detect standard PII entities using en_core_web_sm.
    """

    def __init__(self) -> None:
        self.analyzer: Optional[AnalyzerEngine] = self._init_analyzer()
        self._type_map: Dict[str, PIIType] = {
            "PERSON": PIIType.FULL_NAME,
            "EMAIL_ADDRESS": PIIType.EMAIL,
            "PHONE_NUMBER": PIIType.PHONE_NUMBER,
            "CREDIT_CARD": PIIType.CREDIT_CARD,
            "US_SSN": PIIType.SSN,
            "LOCATION": PIIType.ADDRESS,
            "IP_ADDRESS": PIIType.IPV4,
            "DATE_TIME": PIIType.DATE_OF_BIRTH,
            "PASSPORT": PIIType.PASSPORT,
            "DRIVER_LICENSE": PIIType.DRIVING_LICENSE,
            "ORGANIZATION": PIIType.COMPANY_NAME,
            "URL": PIIType.URL,
        }

    def _init_analyzer(self) -> Optional[AnalyzerEngine]:
        try:
            # Configure Presidio explicitly to use en_core_web_sm
            provider = NlpEngineProvider(
                nlp_configuration={
                    "nlp_engine_name": "spacy",
                    "models": [{"lang_code": "en", "model_name": "en_core_web_sm"}],
                }
            )
            nlp_engine = provider.create_engine()
            return AnalyzerEngine(nlp_engine=nlp_engine)
        except Exception as e:
            logger.warning(f"Could not initialize Presidio AnalyzerEngine with custom NLP engine: {e}")
            try:
                return AnalyzerEngine()
            except Exception as ex:
                logger.error(f"Failed to initialize default Presidio AnalyzerEngine: {ex}")
                return None

    @property
    def name(self) -> str:
        return "presidio_detector"

    def detect(self, text: str) -> List[PIIEntity]:
        """
        Executes Presidio analyzer over text and maps results to PIIEntity objects.

        Args:
            text: Input string.

        Returns:
            List of detected PIIEntity objects.
        """
        if not self.analyzer:
            logger.warning("Presidio analyzer is not initialized. Skipping Presidio detection.")
            return []

        try:
            results = self.analyzer.analyze(text=text, language="en")
            entities: List[PIIEntity] = []

            for res in results:
                if res.entity_type in self._type_map:
                    pii_type = self._type_map[res.entity_type]
                    raw_text = text[res.start:res.end]
                    entities.append(
                        PIIEntity(
                            entity_type=pii_type,
                            start_char=res.start,
                            end_char=res.end,
                            text=raw_text,
                            confidence=float(res.score),
                            detector_source=self.name,
                            is_validated=True,
                        )
                    )

            return entities
        except Exception as e:
            logger.error(f"Error during Presidio entity detection: {e}")
            return []
