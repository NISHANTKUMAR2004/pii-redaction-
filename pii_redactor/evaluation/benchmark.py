"""
Evaluation benchmark pipeline calculating Precision, Recall, F1, FPR, FNR,
Detection Coverage, and Replacement Consistency scores.
"""

from typing import Dict, List, Set, Tuple
from pii_redactor.detection.hybrid_detector import HybridDetector
from pii_redactor.evaluation.dataset import GroundTruthSample, load_annotated_dataset
from pii_redactor.logger import get_logger
from pii_redactor.models.entity import PIIEntity, PIIType
from pii_redactor.models.metrics import EvaluationMetrics
from pii_redactor.replacement.consistent_faker import ConsistentFakerReplacer

logger = get_logger("evaluation_benchmark")


class EvaluatorPipeline:
    """
    Evaluation harness that benchmarks detection and replacement performance against
    ground-truth dataset annotations.
    """

    def __init__(self, detector: HybridDetector) -> None:
        self.detector = detector

    def evaluate_dataset(self, dataset_path: str) -> EvaluationMetrics:
        """
        Executes evaluation against ground-truth JSON dataset.

        Args:
            dataset_path: Path to JSON annotated ground-truth file.

        Returns:
            EvaluationMetrics object containing detailed statistics.
        """
        samples: List[GroundTruthSample] = load_annotated_dataset(dataset_path)

        total_tp = 0
        total_fp = 0
        total_fn = 0
        total_tn = 0

        target_entity_types: Set[str] = set()
        detected_entity_types: Set[str] = set()

        for sample in samples:
            text = sample.text
            predicted_entities: List[PIIEntity] = self.detector.detect(text)

            # Extract ground-truth spans: (start, end, label)
            gt_spans: Set[Tuple[int, int, str]] = {
                (ann.start, ann.end, ann.label) for ann in sample.annotations
            }
            for ann in sample.annotations:
                target_entity_types.add(ann.label)

            pred_spans: Set[Tuple[int, int, str]] = {
                (e.start_char, e.end_char, e.entity_type.value) for e in predicted_entities
            }
            for e in predicted_entities:
                detected_entity_types.add(e.entity_type.value)

            # Match TP, FP, FN
            tp = 0
            for pred in pred_spans:
                p_start, p_end, p_label = pred
                # Check for exact or overlapping ground truth span with matching label
                match = any(
                    max(p_start, g_start) < min(p_end, g_end) and p_label == g_label
                    for (g_start, g_end, g_label) in gt_spans
                )
                if match:
                    tp += 1

            fp = len(pred_spans) - tp
            fn = len(gt_spans) - tp

            # Estimate true negatives (words/tokens correctly unflagged)
            words = text.split()
            tn = max(0, len(words) - (tp + fp + fn))

            total_tp += tp
            total_fp += fp
            total_fn += fn
            total_tn += tn

        # Compute Core Metrics
        precision = total_tp / (total_tp + total_fp) if (total_tp + total_fp) > 0 else 0.0
        recall = total_tp / (total_tp + total_fn) if (total_tp + total_fn) > 0 else 0.0
        f1 = (2 * precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0

        total_tokens = total_tp + total_fp + total_fn + total_tn
        accuracy = (total_tp + total_tn) / total_tokens if total_tokens > 0 else 0.0

        fpr = total_fp / (total_fp + total_tn) if (total_fp + total_tn) > 0 else 0.0
        fnr = total_fn / (total_fn + total_tp) if (total_fn + total_tp) > 0 else 0.0

        # Detection Coverage = (Types Detected / Total Target Types)
        coverage = len(detected_entity_types.intersection(target_entity_types)) / len(target_entity_types) if target_entity_types else 1.0

        # Evaluate Replacement Consistency
        consistency_score = self._evaluate_replacement_consistency()

        return EvaluationMetrics(
            true_positives=total_tp,
            false_positives=total_fp,
            false_negatives=total_fn,
            true_negatives=total_tn,
            precision=precision,
            recall=recall,
            f1_score=f1,
            accuracy=accuracy,
            false_positive_rate=fpr,
            false_negative_rate=fnr,
            detection_coverage=coverage,
            replacement_consistency=consistency_score,
        )

    def _evaluate_replacement_consistency(self) -> float:
        """
        Tests whether the replacement generator maintains 1:1 deterministic mapping
        for identical entity occurrences.
        """
        replacer = ConsistentFakerReplacer(seed=42)
        test_entity = "John Smith"
        
        rep1 = replacer.get_replacement(PIIType.FULL_NAME, test_entity)
        rep2 = replacer.get_replacement(PIIType.FULL_NAME, test_entity)
        rep3 = replacer.get_replacement(PIIType.FULL_NAME, test_entity)

        return 1.0 if (rep1 == rep2 == rep3) else 0.0
