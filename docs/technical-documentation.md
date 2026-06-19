# Technical Documentation

## System Specifications

| Parameter | Value |
|-----------|-------|
| Microcontroller | Raspberry Pi Pico W (RP2040 dual-core, 133 MHz) |
| RAM | 264 KB SRAM |
| Flash | 2 MB |
| WiFi | 802.11b/g/n 2.4 GHz (CYW43439 module) |
| Firmware language | MicroPython v1.23+ |
| Door sensor | Magnetic reed switch (NO type) |
| GPIO logic level | 3.3 V |
| MQTT QoS | 0 (at-most-once; QoS 1 available in umqtt.robust) |
| Debounce window | 100 ms (software) |
| Poll cycle | 50 ms |
| Heartbeat interval | 30 s |
| Response latency | < 200 ms (reed switch → MQTT publish) |
| Offline queue | Up to 100 events held in RAM while MQTT is unreachable |
| Power supply | 5 V via Micro-USB |

---

## Firmware Architecture

```
main.py
├── boot sequence
│   ├── wifi_manager.connect()         WiFi association + IP assignment
│   ├── DoorSensor(on_change=...)      Reed switch init, initial LED state
│   └── Notifier(on_command=...)       MQTT connect + subscribe door/command
│
└── main loop  (50 ms cycle)
    ├── sensor.poll()                  Read GPIO, debounce, fire on_change
    ├── notifier.check_messages()      Non-blocking MQTT message poll
    ├── flush pending_events queue     Replay events queued while offline
    ├── heartbeat (every 30 s)         Publish state + uptime to door/heartbeat
    └── wifi_manager.ensure_connected  Reconnect if link drops
```

---

## MQTT Topic Design

```
door/
├── command      ← Pico W subscribes    Accepted: STATUS | OPEN_LOCK | CLOSE_LOCK
├── status       → Pico W publishes     JSON: {state, uptime_s}  (retained=true)
├── event        → Pico W publishes     JSON: {event, uptime_s}  one per transition
└── heartbeat    → Pico W publishes     JSON: {state, uptime_s}  every 30 s
```

**Retained `door/status`:** Any new MQTT subscriber (mobile app opening the dashboard) immediately receives the last known door state without waiting for the next event.

**Event types published to `door/event`:**
| Event string | Trigger |
|---|---|
| `DOOR_OPENED` | Reed switch → OPEN transition |
| `DOOR_CLOSED` | Reed switch → CLOSED transition |

---

## Reed Switch Operation — Deep Dive

A magnetic reed switch contains two ferromagnetic contacts sealed in a glass envelope filled with inert gas.

```
  Normal (NO type, door OPEN):
  ┌──────────────────────────────────┐
  │  Contact A  gap  Contact B       │  ← contacts apart, circuit OPEN
  │  GPIO15 HIGH (pull-up to 3.3V)  │
  └──────────────────────────────────┘

  Magnet present (door CLOSED):
  ┌──────────────────────────────────┐
  │  Contact A ──── Contact B        │  ← magnet pulls contacts together
  │  GPIO15 LOW (pulled to GND)      │
  └──────────────────────────────────┘
```

**Software debounce:**  
Reed contacts can bounce (rapidly open-close multiple times in the first 1–5 ms after actuation). The firmware reads the pin, waits 100 ms, then reads again — only accepting a transition when both readings agree. This eliminates spurious MQTT events.

---

## WiFi Communication Flow

```
Pico W                    Router / AP               MQTT Broker        Mobile App
  │                           │                         │                   │
  │── connect(SSID, pass) ───►│                         │                   │
  │◄── IP assigned ───────────│                         │                   │
  │                           │                         │                   │
  │── TCP connect ────────────────────────────────────►│                   │
  │── MQTT CONNECT ───────────────────────────────────►│                   │
  │── SUBSCRIBE door/command ─────────────────────────►│                   │
  │◄── CONNACK ───────────────────────────────────────│                   │
  │                           │                         │                   │
  │  [door opens]             │                         │                   │
  │── PUBLISH door/event ─────────────────────────────►│── push/notify ───►│
  │── PUBLISH door/status (retain) ───────────────────►│                   │
  │                           │                         │                   │
  │                           │          [app opens]    │                   │
  │                           │         ◄── SUBSCRIBE ──────────────────────│
  │                           │         retained msg ──────────────────────►│
```

---

## Backend API Reference

### GET /api/status
Returns current door state (updated by MQTT listener thread).
```json
{
  "state":      "CLOSED",
  "updated_at": "2024-11-20T14:30:00.123456",
  "uptime_s":   3600
}
```

### GET /api/logs?limit=100&offset=0&event=DOOR_OPENED
Returns paginated event log from SQLite.
```json
[
  {
    "id":        42,
    "timestamp": "2024-11-20T14:25:10.000000",
    "event":     "DOOR_OPENED",
    "uptime_s":  1200,
    "raw_json":  "{...}"
  }
]
```

### POST /api/command
Body: `{"command": "STATUS"}` — publishes to `door/command` MQTT topic.
```json
{"sent": "STATUS"}
```

### GET /api/stats
```json
{
  "total_events":  150,
  "door_opened":    75,
  "door_closed":    75,
  "uptime_hours":   12.5
}
```

### GET /api/logs/export
Returns CSV download of all events.

### DELETE /api/logs/clear
Requires `X-Admin-Key` header. Clears all log records.

---

## Database Schema

```sql
CREATE TABLE events (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp  TEXT    NOT NULL,   -- ISO 8601 UTC
    event      TEXT    NOT NULL,   -- DOOR_OPENED or DOOR_CLOSED
    uptime_s   INTEGER,            -- seconds since Pico W boot
    raw_json   TEXT                -- original MQTT payload
);
```

---

## Error Handling

| Error Condition | Behavior |
|----------------|----------|
| WiFi lost | `wifi_manager.ensure_connected()` retries every loop cycle |
| MQTT broker unreachable | Events queued in `pending_events` list; replayed when reconnected |
| Reed switch bounce | 100 ms software debounce suppresses false transitions |
| Pico W reboot | Boot sequence re-connects WiFi + MQTT; publishes retained status |
| USB power loss | System halts; no special handling needed (reed switch is passive) |

---

## MicroPython Library Dependencies

| Library | Source | Purpose |
|---------|--------|---------|
| `umqtt.simple` | Built into MicroPython firmware | MQTT client |
| `network` | Built-in | WiFi (WLAN) management |
| `machine` | Built-in | GPIO, Timer |
| `json` | Built-in | Payload serialization |
| `time` | Built-in | Delays, uptime |

No external packages need to be installed. All dependencies ship with the official MicroPython Pico W firmware (`.uf2`).
