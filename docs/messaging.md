# Messaging

Every MQTT topic and (later) NATS subject in the system: name, payload, who publishes, who listens.
Change this file and the matching schema in `contracts/` together.

## MQTT

### `fleet/drones/{droneId}/telemetry`

| | |
|---|---|
| Publisher | simulator, one message per drone about once a second |
| Subscribers | gateway (`fleet/drones/+/telemetry`) |
| QoS | 0: a lost reading is replaced a second later |
| Retained | No: an old position is useless |
| Schema | `contracts/telemetry.v1.schema.json` (from step 2) |

Payload (JSON):

```json
{
  "schemaVersion": 1,
  "droneId": "drone-01",
  "seq": 42,
  "ts": "2026-12-05T15:46:00.123Z",
  "position": { "lat": 39.4699, "lon": -0.3763 },
  "altitudeM": 120,
  "headingDeg": 87,
  "speedMps": 12.4,
  "batteryPct": 76,
  "mode": "patrol",
  "state": "flying"
}
```

| Field | Type | Meaning |
|---|---|---|
| `schemaVersion` | int | Contract version, `1` for now |
| `droneId` | string | e.g. `drone-01` |
| `seq` | int | Counts up by 1 per message from this drone; gaps mean lost messages |
| `ts` | string | ISO 8601 UTC time the drone created the message; used for latency |
| `position` | `{ lat, lon }` | Degrees |
| `altitudeM` | number | Metres |
| `headingDeg` | number | 0–359, 0 = north |
| `speedMps` | number | Metres per second |
| `batteryPct` | number | 0–100 |
| `mode` | string | `patrol` \| `waypoints` \| `random` |
| `state` | string | `flying` \| `returning` \| `charging` |

## WebSocket (gateway → browser)

Every message is an envelope: `{ "type": "telemetry", "data": <telemetry payload above> }`.
The `type` field leaves room for `alert` and `ack` in Tier 2.
