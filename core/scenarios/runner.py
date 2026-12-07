from dataclasses import dataclass, asdict

from core.scenarios.registry import ScenarioRegistry
from core.metrics.evaluation import (
    DefenseEvaluator,
    EvaluationResult
)


@dataclass(frozen=True)
class ScenarioResult:
    mode: str
    scenario_id: str
    scenario_name: str
    evaluation: EvaluationResult

    def to_dict(self):
        return asdict(self)


class ScenarioRunner:

    def __init__(self):
        self._registry = ScenarioRegistry()
        self._evaluator = DefenseEvaluator()

    def list_scenarios(self):
        return self._registry.list_scenarios()

    def evaluate_observations(
        self,
        scenario_id,
        expected,
        detected
    ):
        scenario = self._registry.get(scenario_id)

        evaluation = self._evaluator.evaluate(
            expected,
            detected
        )

        return ScenarioResult(
            mode="offline-synthetic-evaluation",
            scenario_id=scenario.scenario_id,
            scenario_name=scenario.name,
            evaluation=evaluation
        )
