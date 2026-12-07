import json
from pathlib import Path
from dataclasses import dataclass


@dataclass(frozen=True)
class SeverityProfile:
    level: int
    name: str
    packet_loss: float


class SeverityController:

    def __init__(self, config_path=None):
        if config_path is None:
            config_path = (
                Path(__file__).resolve().parents[2]
                / "configs"
                / "severity.json"
            )

        self._profiles = self._load_config(config_path)
        self._level = 0
        self._emergency = False

    @staticmethod
    def _load_config(path):
        with open(path, encoding="utf-8") as file:
            config = json.load(file)

        if config.get("mode") != "simulation":
            raise ValueError("Simulation mode required")

        levels = config["levels"]

        if set(levels) != set(map(str, range(6))):
            raise ValueError("Invalid severity configuration")

        profiles = {}

        for key, value in levels.items():
            loss = value["packet_loss"]

            if type(loss) not in (int, float):
                raise ValueError("Invalid packet loss type")

            if not 0 <= loss <= 1:
                raise ValueError("Invalid packet loss value")

            name = value["name"]

            if not isinstance(name, str) or not name.strip():
                raise ValueError("Invalid profile name")

            level = int(key)

            profiles[level] = SeverityProfile(
                level=level,
                name=name,
                packet_loss=float(loss)
            )

        if profiles[0].packet_loss != 0:
            raise ValueError("Standby must have zero loss")

        if profiles[5].packet_loss != 1:
            raise ValueError("Maximum profile must equal one")

        for level in range(1, 6):
            if profiles[level].packet_loss <= profiles[level - 1].packet_loss:
                raise ValueError("Severity must increase")

        return profiles

    def set_level(self, level):
        if type(level) is not int:
            raise TypeError("Severity must be an integer")

        if not 0 <= level <= 5:
            raise ValueError("Severity must be between 0 and 5")

        if self._emergency:
            raise RuntimeError("Emergency stop is active")

        self._level = level
        return self.current_profile()

    def current_profile(self):
        return self._profiles[self._level]

    def stop(self):
        self._level = 0
        return self.current_profile()

    def emergency_stop(self):
        self._level = 0
        self._emergency = True

    def reset_emergency(self):
        self._level = 0
        self._emergency = False

    @property
    def emergency_active(self):
        return self._emergency

    def status(self):
        profile = self.current_profile()

        return {
            "mode": "simulation",
            "level": profile.level,
            "name": profile.name,
            "virtual_packet_loss": profile.packet_loss,
            "emergency_active": self._emergency
        }
