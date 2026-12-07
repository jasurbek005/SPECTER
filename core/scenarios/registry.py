from dataclasses import dataclass
from types import MappingProxyType


@dataclass(frozen=True)
class ScenarioProfile:
    scenario_id: str
    name: str
    description: str


class ScenarioRegistry:

    def __init__(self):
        scenarios = (
            ScenarioProfile(
                "S01",
                "Normal Operation",
                "Synthetic baseline observations"
            ),
            ScenarioProfile(
                "S02",
                "Synthetic Disruption",
                "Offline interruption dataset"
            ),
            ScenarioProfile(
                "S03",
                "Recovery Evaluation",
                "Synthetic recovery observations"
            ),
            ScenarioProfile(
                "S04",
                "Emergency Stop",
                "Safety mechanism validation"
            ),
            ScenarioProfile(
                "S05",
                "Report Validation",
                "Statistical report validation"
            ),
            ScenarioProfile(
                "S06",
                "Defense Evaluation",
                "Detection accuracy evaluation"
            )
        )

        self._scenarios = MappingProxyType({
            item.scenario_id: item
            for item in scenarios
        })

    def get(self, scenario_id):
        if type(scenario_id) is not str:
            raise TypeError("Scenario ID must be a string")

        if scenario_id not in self._scenarios:
            raise ValueError("Unknown scenario")

        return self._scenarios[scenario_id]

    def list_scenarios(self):
        return tuple(self._scenarios.values())

    def count(self):
        return len(self._scenarios)
