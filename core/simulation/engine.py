from dataclasses import dataclass, asdict
from core.severity.controller import SeverityController


@dataclass(frozen=True)
class SimulationResult:
    mode: str
    level: int
    profile: str
    samples: int
    expected_delivered: int
    expected_lost: int
    expected_loss_ratio: float
    expected_delivery_ratio: float

    def to_dict(self):
        return asdict(self)


class SimulationEngine:

    MAX_SAMPLES = 100_000

    def __init__(self, controller=None):
        if controller is None:
            controller = SeverityController()

        if not isinstance(controller, SeverityController):
            raise TypeError("Invalid severity controller")

        self._controller = controller

    def run(self, samples=1000):
        if type(samples) is not int:
            raise TypeError("Samples must be an integer")

        if not 1 <= samples <= self.MAX_SAMPLES:
            raise ValueError("Sample count outside allowed range")

        if self._controller.emergency_active:
            raise RuntimeError("Emergency stop is active")

        profile = self._controller.current_profile()

        lost = round(samples * profile.packet_loss)
        delivered = samples - lost

        return SimulationResult(
            mode="offline-statistical-model",
            level=profile.level,
            profile=profile.name,
            samples=samples,
            expected_delivered=delivered,
            expected_lost=lost,
            expected_loss_ratio=lost / samples,
            expected_delivery_ratio=delivered / samples
        )
