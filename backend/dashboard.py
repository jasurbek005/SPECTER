from dataclasses import asdict

from backend.defense_dashboard import DefenseDashboardModel

from core.severity.controller import SeverityController
from core.simulation.engine import SimulationEngine
from core.protocols.registry import ProtocolRegistry
from core.scenarios.registry import ScenarioRegistry
from core.scenarios.runner import ScenarioRunner
from core.metrics.timing import TimingEvaluator


class DashboardModel:

    VERSION = "0.1.0"

    def __init__(self):
        self._severity = SeverityController()
        self._simulation = SimulationEngine(
            self._severity
        )
        self._protocols = ProtocolRegistry()
        self._scenarios = ScenarioRegistry()
        self._runner = ScenarioRunner()
        self._timing = TimingEvaluator()

    def snapshot(self):

        simulation = self._simulation.run(
            samples=1000
        )

        evaluation = self._runner.evaluate_observations(
            "S06",
            [True, True, False, False],
            [True, False, True, False]
        )

        timing = self._timing.evaluate(
            10, 13, 18
        )

        return {
            "application": "SPECTER",
            "version": self.VERSION,
            "mode": "offline-simulation",
            "data_type": "synthetic",
            "severity": self._severity.status(),
            "simulation": simulation.to_dict(),
            "protocols": [
                asdict(profile)
                for profile in self._protocols.list_profiles()
            ],
            "scenarios": [
                asdict(scenario)
                for scenario in self._scenarios.list_scenarios()
            ],
            "defense_example": evaluation.to_dict(),
            "timing_example": timing.to_dict(),
            "defense_analytics": DefenseDashboardModel().snapshot()
        }
