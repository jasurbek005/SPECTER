from dataclasses import dataclass
from types import MappingProxyType


@dataclass(frozen=True)
class ProtocolProfile:
    protocol_id: str
    name: str
    description: str


class ProtocolRegistry:

    def __init__(self):
        profiles = (
            ProtocolProfile(
                "P01", "Wi-Fi",
                "Virtual wireless network"
            ),
            ProtocolProfile(
                "P02", "Bluetooth",
                "Virtual short-range communication"
            ),
            ProtocolProfile(
                "P03", "Cellular",
                "Virtual mobile communication"
            ),
            ProtocolProfile(
                "P04", "GNSS",
                "Virtual navigation data"
            ),
            ProtocolProfile(
                "P05", "IoT",
                "Virtual sensor communication"
            ),
            ProtocolProfile(
                "P06", "UAV",
                "Synthetic telemetry dataset"
            ),
            ProtocolProfile(
                "P07", "Radio",
                "Synthetic audio communication"
            ),
            ProtocolProfile(
                "P08", "Video",
                "Synthetic video communication"
            )
        )

        self._profiles = MappingProxyType({
            profile.protocol_id: profile
            for profile in profiles
        })

    def get(self, protocol_id):
        if type(protocol_id) is not str:
            raise TypeError("Protocol ID must be a string")

        if protocol_id not in self._profiles:
            raise ValueError("Unknown virtual protocol")

        return self._profiles[protocol_id]

    def list_profiles(self):
        return tuple(self._profiles.values())

    def count(self):
        return len(self._profiles)
