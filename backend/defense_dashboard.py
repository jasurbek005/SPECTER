from core.metrics.defense_analytics import (
    SyntheticDefenseAnalytics
)


class DefenseDashboardModel:

    VERSION = "0.4.0"

    def snapshot(self):

        analytics = SyntheticDefenseAnalytics()

        datasets = analytics.list_datasets()

        return {
            "application": "SPECTER",
            "version": self.VERSION,
            "mode": "offline-synthetic-analytics",
            "data_type": "synthetic",
            "dataset_count": len(datasets),
            "datasets": [
                analytics.evaluate(dataset["dataset_id"])
                for dataset in datasets
            ]
        }
