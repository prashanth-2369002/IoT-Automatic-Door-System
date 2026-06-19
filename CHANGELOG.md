# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [1.0.0] — 2026-06-19

### Added
- **MicroPython firmware** for Raspberry Pi Pico W
  - `firmware/main.py` — entry point with 50 ms poll loop
  - `firmware/door_sensor.py` — `DoorSensor` class with software debounce (100 ms)
  - `firmware/wifi_manager.py` — WiFi connect / auto-reconnect
  - `firmware/notifier.py` — MQTT publish/subscribe via `umqtt.simple`
  - `firmware/config.py` — single configuration file (WiFi, MQTT, GPIO pins)
- **Python Flask backend** (`backend/server.py`)
  - MQTT subscriber updating in-memory door state
  - SQLite event log with timestamp, event type, raw JSON payload
  - REST API: `/api/status`, `/api/logs`, `/api/command`, `/api/stats`, `/api/logs/export`
  - Admin-key protected `DELETE /api/logs/clear`
- **Test suite** (`tests/`)
  - `test_door_sensor.py` — 9 unit tests for reed switch state machine and debounce
  - `test_backend_api.py` — 13 Flask API tests using in-memory SQLite
- **Documentation** (`docs/`)
  - `hardware-components.md` — full BOM with Pico W + reed switch specs and wiring
  - `technical-documentation.md` — system specs, firmware architecture, MQTT topic design
  - `sensor-workflow.md` — debounce explanation, timing diagram, state machine flowchart
  - `future-scope.md` — battery backup, FCM push, Home Assistant integration roadmap
- **GitHub Actions CI** (`.github/workflows/ci.yml`) — runs tests on push
- **MIT License**
- **CONTRIBUTING.md** — development setup, branch naming, PR checklist
- **CODE_OF_CONDUCT.md** — Contributor Covenant v2.1
- **Node-RED flow** (`scripts/nodered_flow.json`) for dashboard visualization

### Hardware supported
- Raspberry Pi Pico W (RP2040 + CYW43439 WiFi)
- Magnetic reed switch (NO type, GP15 with internal pull-up)
- Green LED (GP13), Red LED (GP14), Active Buzzer (GP12)

---

## [Unreleased]

### Planned
- Firebase Cloud Messaging push notifications (no app required for alerts)
- Battery + deep-sleep mode (target < 30 µA idle current)
- Grafana time-series dashboard for open/close history
- Custom PCB design (KiCad)
- Home Assistant MQTT binary sensor integration
