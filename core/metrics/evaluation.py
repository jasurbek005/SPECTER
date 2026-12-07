from dataclasses import dataclass, asdict


@dataclass(frozen=True)
class EvaluationResult:
    samples: int
    true_positive: int
    true_negative: int
    false_positive: int
    false_negative: int
    accuracy: float
    precision: float
    recall: float
    f1_score: float

    def to_dict(self):
        return asdict(self)


class DefenseEvaluator:

    MAX_SAMPLES = 100_000

    @staticmethod
    def _ratio(numerator, denominator):
        if denominator == 0:
            return 0.0

        return numerator / denominator

    def evaluate(self, expected, detected):

        if type(expected) not in (list, tuple):
            raise TypeError("Invalid expected observations")

        if type(detected) not in (list, tuple):
            raise TypeError("Invalid detected observations")

        if len(expected) != len(detected):
            raise ValueError("Observation length mismatch")

        if not 1 <= len(expected) <= self.MAX_SAMPLES:
            raise ValueError("Invalid observation count")

        tp = tn = fp = fn = 0

        for actual, predicted in zip(expected, detected):

            if type(actual) is not bool:
                raise TypeError("Expected value must be boolean")

            if type(predicted) is not bool:
                raise TypeError("Detected value must be boolean")

            if actual and predicted:
                tp += 1
            elif not actual and not predicted:
                tn += 1
            elif not actual and predicted:
                fp += 1
            else:
                fn += 1

        precision = self._ratio(tp, tp + fp)
        recall = self._ratio(tp, tp + fn)

        return EvaluationResult(
            samples=len(expected),
            true_positive=tp,
            true_negative=tn,
            false_positive=fp,
            false_negative=fn,
            accuracy=self._ratio(tp + tn, len(expected)),
            precision=precision,
            recall=recall,
            f1_score=self._ratio(
                2 * precision * recall,
                precision + recall
            )
        )
