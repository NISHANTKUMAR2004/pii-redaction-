"""
Models for tracking redaction operations, mappings, and document statistics.
"""

from typing import Dict, List
from pydantic import BaseModel, Field
from pii_redactor.models.entity import PIIEntity, PIIType


class RedactionMapping(BaseModel):
    """
    Maintains a mapping of original PII values to synthetic replacement values.
    """

    entity_type: PIIType = Field(..., description="Type of entity")
    original_text: str = Field(..., description="Original raw PII string")
    replacement_text: str = Field(..., description="Synthetic anonymized replacement")


class RedactionResult(BaseModel):
    """
    Comprehensive result summary of a document redaction process.
    """

    input_file: str = Field(..., description="Source document file path")
    output_file: str = Field(..., description="Redacted document destination file path")
    total_entities_detected: int = Field(default=0, ge=0, description="Total PII instances found")
    total_entities_redacted: int = Field(default=0, ge=0, description="Total PII instances replaced")
    entity_type_counts: Dict[str, int] = Field(
        default_factory=dict, description="Breakdown of entity counts by type"
    )
    detected_entities: List[PIIEntity] = Field(
        default_factory=list, description="Detailed list of all detected entities"
    )
    replacement_mappings: List[RedactionMapping] = Field(
        default_factory=list, description="List of original to replacement mappings used"
    )
    processing_time_seconds: float = Field(
        default=0.0, ge=0.0, description="Time taken to process document in seconds"
    )
