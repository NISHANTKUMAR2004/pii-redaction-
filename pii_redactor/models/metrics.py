"""
Data model for evaluation metrics and quality assurance scoring.
"""

from typing import Dict
from pydantic import BaseModel, Field


class EvaluationMetrics(BaseModel):
    """
    Encapsulates standard statistical metrics and custom PII metrics.
    """

    true_positives: int = Field(default=0, ge=0, description="Correctly identified PII tokens")
    false_positives: int = Field(default=0, ge=0, description="Non-PII incorrectly flagged as PII")
    false_negatives: int = Field(default=0, ge=0, description="PII tokens missed by detector")
    true_negatives: int = Field(default=0, ge=0, description="Correctly identified non-PII tokens")

    precision: float = Field(default=0.0, ge=0.0, le=1.0, description="TP / (TP + FP)")
    recall: float = Field(default=0.0, ge=0.0, le=1.0, description="TP / (TP + FN)")
    f1_score: float = Field(default=0.0, ge=0.0, le=1.0, description="2 * (P * R) / (P + R)")
    accuracy: float = Field(default=0.0, ge=0.0, le=1.0, description="(TP + TN) / Total")
    false_positive_rate: float = Field(default=0.0, ge=0.0, le=1.0, description="FP / (FP + TN)")
    false_negative_rate: float = Field(default=0.0, ge=0.0, le=1.0, description="FN / (FN + TP)")

    detection_coverage: float = Field(
        default=0.0, ge=0.0, le=1.0, description="Percentage of target entity categories detected"
    )
    replacement_consistency: float = Field(
        default=0.0, ge=0.0, le=1.0, description="Percentage of identical PII mapped to identical fakes"
    )

    per_entity_precision: Dict[str, float] = Field(
        default_factory=dict, description="Precision score broken down by PIIType"
    )
    per_entity_recall: Dict[str, float] = Field(
        default_factory=dict, description="Recall score broken down by PIIType"
    )
    per_entity_f1: Dict[str, float] = Field(
        default_factory=dict, description="F1 score broken down by PIIType"
    )
