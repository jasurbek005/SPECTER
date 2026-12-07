import math

from dataclasses import dataclass, asdict


@dataclass(frozen=True)
class TimingResult:
    mode: str
    event_time: float
    detection_time: float
    recovery_time: float
    detection_latency: float
    recovery_duration: float
    total_elapsed: float
    unit: str

    def to_dict(self):
        return asdict(self)


class TimingEvaluator:

    MAX_TIMESTAMP = 1_000_000_000

    @classmethod
    def _validate_timestamp(cls, value):

        if type(value) not in (int, float):
            raise TypeError(
                "Timestamp must be numeric"
            )

        if not 0 <= value <= cls.MAX_TIMESTAMP:
            raise ValueError(
                "Timestamp outside allowed range"
            )

        if not math.isfinite(value):
            raise ValueError(
                "Timestamp must be finite"
            )

        return float(value)

    def evaluate(
        self,
        event_time,
        detection_time,
        recovery_time
    ):
        event = self._validate_timestamp(
            event_time
        )

        detection = self._validate_timestamp(
            detection_time
        )

        recovery = self._validate_timestamp(
            recovery_time
        )

        if detection < event:
            raise ValueError(
                "Detection precedes event"
            )

        if recovery < detection:
            raise ValueError(
                "Recovery precedes detection"
            )

        return TimingResult(
            mode="offline-synthetic-timing",
            event_time=event,
            detection_time=detection,
            recovery_time=recovery,
            detection_latency=detection - event,
            recovery_duration=recovery - detection,
            total_elapsed=recovery - event,
            unit="seconds"
        )
