"""
Configuration module for the PII Redaction Tool.

Provides settings management using Pydantic, allowing runtime customization
via environment variables, configuration files, or direct CLI parameters.
"""

from typing import Dict, List, Optional
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class DetectorConfig(BaseModel):
    """Settings controlling individual detection engines."""

    enable_regex: bool = Field(
        default=True, description="Enable pattern-based Regex detector"
    )
    enable_presidio: bool = Field(
        default=True, description="Enable Microsoft Presidio detector"
    )
    enable_spacy: bool = Field(
        default=True, description="Enable spaCy NER detector"
    )
    min_confidence_score: float = Field(
        default=0.4,
        ge=0.0,
        le=1.0,
        description="Minimum confidence score threshold for entity detection",
    )


class ValidationConfig(BaseModel):
    """Settings controlling post-detection validation algorithms."""

    enable_luhn_check: bool = Field(
        default=True, description="Enforce Luhn algorithm on Credit Card candidates"
    )
    enable_ip_check: bool = Field(
        default=True, description="Validate IPv4 and IPv6 address syntax"
    )
    enable_checksum_check: bool = Field(
        default=True, description="Enforce mathematical checksums (Verhoeff/PAN)"
    )


class ReplacementConfig(BaseModel):
    """Settings controlling consistent fake entity replacement."""

    seed: Optional[int] = Field(
        default=42, description="Random seed for consistent deterministic Faker replacement"
    )
    locale: str = Field(
        default="en_US", description="Locale for Faker value generation"
    )
    preserve_formatting: bool = Field(
        default=True, description="Preserve DOCX run styling (bold, italic, font)"
    )


class Settings(BaseSettings):
    """Master application configuration settings."""

    app_name: str = Field(default="PII Redaction Tool", description="Application Title")
    log_level: str = Field(default="INFO", description="Logging verbosity (DEBUG, INFO, WARNING, ERROR)")
    log_file: str = Field(default="pii_redaction.log", description="Path to output log file")
    
    detectors: DetectorConfig = Field(default_factory=DetectorConfig)
    validators: ValidationConfig = Field(default_factory=ValidationConfig)
    replacement: ReplacementConfig = Field(default_factory=ReplacementConfig)

    # Allowed PII Types filter (empty list means detect all supported types)
    enabled_entity_types: List[str] = Field(
        default_factory=list,
        description="List of specific entity types to redact. If empty, all types are redacted.",
    )

    model_config = SettingsConfigDict(
        env_prefix="PII_",
        env_nested_delimiter="__",
        case_sensitive=False,
    )


# Default singleton instance
default_settings = Settings()
