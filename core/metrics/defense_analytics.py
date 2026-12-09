from types import MappingProxyType

from core.metrics.evaluation import DefenseEvaluator


class SyntheticDefenseAnalytics:

    DATASETS = MappingProxyType({
        "D01": (
            "Balanced classification example",
            (True, True, False, False),
            (True, False, True, False)
        ),
        "D02": (
            "Perfect classification example",
            (True, True, False, False),
            (True, True, False, False)
        ),
        "D03": (
            "Positive-only observations",
            (True, True, True, True),
            (True, False, True, False)
        ),
        "D04": (
            "Negative-only observations",
            (False, False, False, False),
            (False, True, False, False)
        )
    })

    @staticmethod
    def _optional_ratio(numerator, denominator):
        if denominator == 0:
            return None

        return numerator / denominator

    def list_datasets(self):
        return tuple(
            {
                "dataset_id": dataset_id,
                "name": dataset[0],
                "data_type": "synthetic"
            }
            for dataset_id, dataset
            in self.DATASETS.items()
        )

    def evaluate(self, dataset_id):

        if type(dataset_id) is not str:
            raise TypeError("Dataset identifier must be a string")

        if dataset_id not in self.DATASETS:
            raise ValueError("Unknown synthetic dataset")

        name, expected, detected = self.DATASETS[dataset_id]

        result = DefenseEvaluator().evaluate(
            expected,
            detected
        )

        tp = result.true_positive
        tn = result.true_negative
        fp = result.false_positive
        fn = result.false_negative

        return {
            "mode": "offline-synthetic-classification",
            "data_type": "synthetic",
            "dataset_id": dataset_id,
            "dataset_name": name,
            "evaluation": result.to_dict(),
            "false_positive_rate": self._optional_ratio(
                fp, fp + tn
            ),
            "false_negative_rate": self._optional_ratio(
                fn, fn + tp
            )
        }
