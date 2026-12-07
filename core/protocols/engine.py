from dataclasses import dataclass, asdict

from core.protocols.registry import ProtocolRegistry
from core.simulation.engine import SimulationEngine


@dataclass(frozen=True)
class ProtocolReport:
    mode: str
    protocol_id: str
    protocol_name: str
    level: int
    samples: int
    expected_delivered: int
    expected_lost: int
    expected_delivery_ratio: float

    def to_dict(self):
        return asdict(self)


class MultiProtocolEngine:

    def __init__(self, simulation=None):
        if simulation is None:
            simulation = SimulationEngine()

        if not isinstance(simulation, SimulationEngine):
            raise TypeError("Invalid simulation engine")

        self._simulation = simulation
        self._registry = ProtocolRegistry()

    def list_profiles(self):
        return self._registry.list_profiles()

    def report(self, protocol_id, samples=1000):
        profile = self._registry.get(protocol_id)
        result = self._simulation.run(samples)

        return ProtocolReport(
            mode="offline-statistical-report",
            protocol_id=profile.protocol_id,
            protocol_name=profile.name,
            level=result.level,
            samples=result.samples,
            expected_delivered=result.expected_delivered,
            expected_lost=result.expected_lost,
            expected_delivery_ratio=(
                result.expected_delivery_ratio
            )
        )
