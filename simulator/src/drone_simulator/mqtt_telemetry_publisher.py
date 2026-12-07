"""The MQTT adapter for the TelemetryPublisher port, built on aiomqtt.

Connection handling lives here, so the drones keep flying while the broker is down:
messages sent while disconnected are dropped (QoS 0: the next reading replaces them),
and the gap shows up as missing seq numbers downstream.
"""

import asyncio
import logging

import aiomqtt

from drone_simulator.telemetry import Telemetry, telemetry_topic

log = logging.getLogger(__name__)

RECONNECT_DELAY_S = 2.0
TELEMETRY_QOS = 0  # a lost position is replaced a second later, so no delivery guarantee needed


class MqttTelemetryPublisher:
    def __init__(self, host: str, port: int, client_id: str) -> None:
        self._host = host
        self._port = port
        self._client_id = client_id
        self._client: aiomqtt.Client | None = None
        self._connection_lost = asyncio.Event()

    async def keep_connected(self) -> None:
        """Runs forever as a background task: connect, wait for a failure, reconnect."""
        while True:
            try:
                async with aiomqtt.Client(
                    self._host, self._port, identifier=self._client_id
                ) as client:
                    self._client = client
                    log.info("Connected to MQTT broker at %s:%s", self._host, self._port)
                    await self._connection_lost.wait()
            except aiomqtt.MqttError as error:
                log.warning("MQTT connection problem: %s", error)
            self._client = None
            self._connection_lost.clear()
            log.info("Reconnecting in %.0f s…", RECONNECT_DELAY_S)
            await asyncio.sleep(RECONNECT_DELAY_S)

    async def publish(self, telemetry: Telemetry) -> bool:
        if self._client is None:
            return False
        try:
            await self._client.publish(
                telemetry_topic(telemetry.drone_id), telemetry.to_json(), qos=TELEMETRY_QOS
            )
            return True
        except aiomqtt.MqttError:
            self._connection_lost.set()  # wake keep_connected() so it reconnects
            return False
