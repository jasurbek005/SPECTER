import csv
import io
import json

from core.scenarios.runner import ScenarioResult


class ReportGenerator:

    SCHEMA_VERSION = "0.1.0"

    @staticmethod
    def _validate(result):
        if not isinstance(result, ScenarioResult):
            raise TypeError("Invalid scenario result")

        if result.mode != "offline-synthetic-evaluation":
            raise ValueError("Offline evaluation required")

    def to_json(self, result):
        self._validate(result)

        payload = {
            "schema_version": self.SCHEMA_VERSION,
            "source": "SPECTER",
            "data_type": "synthetic",
            "result": result.to_dict()
        }

        return json.dumps(
            payload,
            indent=4,
            ensure_ascii=False,
            allow_nan=False
        )

    def to_csv(self, result):
        self._validate(result)

        row = {
            "schema_version": self.SCHEMA_VERSION,
            "source": "SPECTER",
            "data_type": "synthetic",
            "mode": result.mode,
            "scenario_id": result.scenario_id,
            "scenario_name": result.scenario_name,
            **result.evaluation.to_dict()
        }

        output = io.StringIO(newline="")

        writer = csv.DictWriter(
            output,
            fieldnames=list(row.keys()),
            lineterminator="\n"
        )

        writer.writeheader()
        writer.writerow(row)

        return output.getvalue()
