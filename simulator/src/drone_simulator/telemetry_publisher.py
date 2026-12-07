"""The port: what the simulator needs from any transport.

The rest of the simulator only talks to this interface, never to MQTT directly,
so swapping MQTT for another transport means writing a new adapter, not
touching the drone code (ports and adapters).
"""

from typing import Protocol

from drone_simulator.telemetry import Telemetry


class TelemetryPublisher(Protocol):
    async def publish(self, telemetry: Telemetry) -> bool:
        """Send one message. Returns False if it was dropped (e.g. disconnected)."""
        ...
