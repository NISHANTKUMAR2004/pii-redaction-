"""
Unit tests for evaluation benchmarking.
"""

from pathlib import Path
from pii_redactor.detection.hybrid_detector import HybridDetector
from pii_redactor.evaluation.benchmark import EvaluatorPipeline
from pii_redactor.evaluation.dataset import create_sample_annotated_dataset


def test_evaluation_pipeline(tmp_path: Path):
    ds_path = str(tmp_path / "annotated.json")
    create_sample_annotated_dataset(ds_path)

    detector = HybridDetector()
    pipeline = EvaluatorPipeline(detector=detector)
    metrics = pipeline.evaluate_dataset(ds_path)

    assert metrics.precision >= 0.0
    assert metrics.recall >= 0.0
    assert metrics.f1_score >= 0.0
    assert metrics.replacement_consistency == 1.0
