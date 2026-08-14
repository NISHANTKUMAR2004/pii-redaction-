"""
Domain models for PII entities and entity types.
"""

from enum import Enum
from typing import Any, Dict
from pydantic import BaseModel, Field


class PIIType(str, Enum):
    """Supported PII Entity Types (Minimum required + Bonus)."""

    # Minimum Required
    FULL_NAME = "FULL_NAME"
    EMAIL = "EMAIL"
    PHONE_NUMBER = "PHONE_NUMBER"
    COMPANY_NAME = "COMPANY_NAME"
    ADDRESS = "ADDRESS"
    SSN = "SSN"
    CREDIT_CARD = "CREDIT_CARD"
    DATE_OF_BIRTH = "DATE_OF_BIRTH"
    IPV4 = "IPV4"

    # Bonus Types
    AADHAAR = "AADHAAR"
    PAN = "PAN"
    PASSPORT = "PASSPORT"
    DRIVING_LICENSE = "DRIVING_LICENSE"
    BANK_ACCOUNT = "BANK_ACCOUNT"
    IFSC = "IFSC"
    GST = "GST"
    URL = "URL"
    USERNAME = "USERNAME"
    VEHICLE_NUMBER = "VEHICLE_NUMBER"
    IPV6 = "IPV6"


class PIIEntity(BaseModel):
    """
    Represents a single detected PII entity instance within a text string.
    """

    entity_type: PIIType = Field(..., description="Category of PII detected")
    start_char: int = Field(..., ge=0, description="Start character offset (0-indexed)")
    end_char: int = Field(..., ge=0, description="End character offset (exclusive)")
    text: str = Field(..., description="Exact raw PII text snippet")
    confidence: float = Field(default=1.0, ge=0.0, le=1.0, description="Detection confidence score")
    detector_source: str = Field(..., description="Name of detector algorithm (regex, presidio, spacy)")
    is_validated: bool = Field(default=True, description="Whether mathematical validation succeeded")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional context metadata")

    def overlaps_with(self, other: "PIIEntity") -> bool:
        """
        Determines whether this entity's character span overlaps with another entity span.

        Args:
            other: Another PIIEntity instance.

        Returns:
            True if spans overlap, False otherwise.
        """
        return max(self.start_char, other.start_char) < min(self.end_char, other.end_char)

    @property
    def span_length(self) -> int:
        """Returns length of the character span."""
        return self.end_char - self.start_char

    def __repr__(self) -> str:
        return (
            f"PIIEntity(type={self.entity_type.value}, span=[{self.start_char}:{self.end_char}], "
            f"text='{self.text}', score={self.confidence:.2f}, source='{self.detector_source}')"
        )
