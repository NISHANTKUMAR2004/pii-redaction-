"""
Ground truth dataset generator and loader for evaluation benchmarking.
"""

import json
from pathlib import Path
from typing import Any, Dict, List
from pydantic import BaseModel, Field


class GroundTruthAnnotation(BaseModel):
    """Represents a single ground-truth PII annotation span."""

    start: int = Field(..., ge=0)
    end: int = Field(..., ge=0)
    label: str = Field(...)
    text: str = Field(...)


class GroundTruthSample(BaseModel):
    """Represents a labeled test document or text paragraph sample."""

    sample_id: str = Field(...)
    text: str = Field(...)
    annotations: List[GroundTruthAnnotation] = Field(default_factory=list)


def create_sample_annotated_dataset(output_path: str) -> None:
    """
    Creates a comprehensive ground-truth annotated dataset containing diverse PII types
    for evaluation benchmarks.

    Args:
        output_path: Destination JSON file path.
    """
    samples = [
        {
            "sample_id": "sample_1",
            "text": "John Smith working at Acme Corp emailed john.smith@acme.org or called 415-555-2671.",
            "annotations": [
                {"start": 0, "end": 10, "label": "FULL_NAME", "text": "John Smith"},
                {"start": 22, "end": 31, "label": "COMPANY_NAME", "text": "Acme Corp"},
                {"start": 40, "end": 59, "label": "EMAIL", "text": "john.smith@acme.org"},
                {"start": 70, "end": 82, "label": "PHONE_NUMBER", "text": "415-555-2671"},
            ],
        },
        {
            "sample_id": "sample_2",
            "text": "User Alice Johnson with SSN 123-45-6789 paid via credit card 4532-0150-1234-5678 on 1990-04-15.",
            "annotations": [
                {"start": 5, "end": 18, "label": "FULL_NAME", "text": "Alice Johnson"},
                {"start": 28, "end": 39, "label": "SSN", "text": "123-45-6789"},
                {"start": 61, "end": 79, "label": "CREDIT_CARD", "text": "4532-0150-1234-5678"},
                {"start": 83, "end": 93, "label": "DATE_OF_BIRTH", "text": "1990-04-15"},
            ],
        },
        {
            "sample_id": "sample_3",
            "text": "Server IP 192.168.1.1 and IPv6 2001:0db8:85a3:0000:0000:8a2e:0370:7334 accessed by @admin_user.",
            "annotations": [
                {"start": 10, "end": 21, "label": "IPV4", "text": "192.168.1.1"},
                {"start": 31, "end": 69, "label": "IPV6", "text": "2001:0db8:85a3:0000:0000:8a2e:0370:7334"},
                {"start": 82, "end": 93, "label": "USERNAME", "text": "@admin_user"},
            ],
        },
        {
            "sample_id": "sample_4",
            "text": "Rajesh Kumar (Aadhaar: 3675 9834 1215, PAN: ABCDE1234F, IFSC: SBIN0001234) submitted documents.",
            "annotations": [
                {"start": 0, "end": 12, "label": "FULL_NAME", "text": "Rajesh Kumar"},
                {"start": 23, "end": 37, "label": "AADHAAR", "text": "3675 9834 1215"},
                {"start": 44, "end": 54, "label": "PAN", "text": "ABCDE1234F"},
                {"start": 62, "end": 73, "label": "IFSC", "text": "SBIN0001234"},
            ],
        },
    ]

    p = Path(output_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(samples, f, indent=2)


def load_annotated_dataset(dataset_path: str) -> List[GroundTruthSample]:
    """
    Loads ground-truth dataset from a JSON file.

    Args:
        dataset_path: Path to dataset JSON.

    Returns:
        List of GroundTruthSample objects.
    """
    p = Path(dataset_path)
    if not p.exists():
        create_sample_annotated_dataset(dataset_path)

    with open(p, "r", encoding="utf-8") as f:
        raw_data = json.load(f)

    return [GroundTruthSample(**item) for item in raw_data]
