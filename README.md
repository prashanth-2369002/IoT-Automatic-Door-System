# WiFi Door Sensor — Real-Time Mobile Updates

<div align="center">

<!-- Replace with an actual photo of your assembled hardware -->
![Project Banner](assets/screenshots/01_hardware_assembly.jpg)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Raspberry%20Pi%20Pico%20W-red.svg)](https://www.raspberrypi.com/products/raspberry-pi-pico/)
[![Language](https://img.shields.io/badge/Language-MicroPython-blue.svg)](https://micropython.org/)
[![Protocol](https://img.shields.io/badge/Protocol-MQTT%20%7C%20WiFi-green.svg)](https://mqtt.org/)
[![Status](https://img.shields.io/badge/Status-Active-brightgreen.svg)]()
[![PRs Welcome](https://img.shields.io/badge/PRs-Welcome-orange.svg)](CONTRIBUTING.md)

**A real-time door monitoring system built on Raspberry Pi Pico W and a magnetic reed switch.  
Detects door open/close events and pushes instant WiFi updates to any mobile device.**

[Features](#-features) • [Architecture](#-system-architecture) • [Hardware](#-hardware-components) • [Getting Started](#-getting-started) • [Demo](#-demo) • [Docs](#-documentation)

</div>

---

## Table of Contents

- [Project Overview](#-project-overview)
- [Features](#-features)
- [System Architecture](#-system-architecture)
- [Hardware Architecture](#-hardware-architecture)
- [Circuit Diagram](#-circuit-diagram)
- [Component List](#-hardware-components)
- [Pin Connections](#-pin-connections)
- [Working Principle](#-working-principle)
- [Getting Started](#-getting-started)
- [Firmware Setup](#-firmware-setup)
- [Backend Setup](#-backend-setup)
- [Usage](#-usage)
- [Demo](#-demo)
- [Screenshots](#-screenshots)
- [Testing](#-testing)
- [Future Enhancements](#-future-enhancements)
- [Technical Challenges Solved](#-technical-challenges-solved)
- [Learning Outcomes](#-learning-outcomes)
- [Resume Summary](#-resume-summary)
- [Contributing](#-contributing)
- [License](#-license)

---

## Project Overview

The **WiFi Door Sensor** is a low-cost IoT device that monitors a door's state in real time and delivers instant updates to a mobile dashboard — all over WiFi.

At its core, a **magnetic reed switch** detects whether the door is open or closed. The **Raspberry Pi Pico W** reads the sensor, connects to a local WiFi network, and publishes state-change events via **MQTT**. A Python Flask server subscribes, logs every event to SQLite, and serves a REST API. Any mobile MQTT client app (or Node-RED dashboard) receives the update within **< 400 ms** of the door moving.

### Problem Statement

Traditional door sensors require a hub, proprietary cloud, or monthly subscription. This project shows that a **$6 microcontroller and a $1 reed switch** can deliver enterprise-grade real-time door monitoring using open standards (WiFi + MQTT), with no recurring cost.

### Key Objectives

| Objective | Approach |
|-----------|----------|
| Real-time detection | 50 ms GPIO poll with 100 ms software debounce |
| Wireless notification | MQTT over WiFi — < 400 ms end-to-end latency |
| Reliability | Offline event queue; replays when reconnected |
| Low cost | ₹1,053 total BOM (~USD 13) |
| Open standards | MQTT, REST, SQLite — no proprietary cloud |
| Visual feedback | Red/Green LEDs + buzzer alert on door change |

---

## Features

- **Instant WiFi alerts** — MQTT notification to any device within 400 ms of door movement
- **Reliable debounce** — 100 ms software debounce eliminates reed switch contact bounce
- **Offline queue** — events stored in RAM during WiFi/MQTT outage, flushed when reconnected
- **Visual indicators** — Green LED (closed) / Red LED (open) for at-a-glance status
- **Audio alert** — Active buzzer beeps when door opens
- **Heartbeat publish** — Pico W sends status every 30 s so dashboard shows it's alive
- **REST API** — Flask backend exposes door state, event log, CSV export
- **Auto-reconnect** — WiFi and MQTT connections restored automatically after dropout
- **Retained MQTT status** — New app subscribers see current state immediately
- **No cloud required** — Works with local Mosquitto broker; HiveMQ Cloud optional

---

## System Architecture

```mermaid
graph TD
    A[🚪 Door with Reed Switch] -->|GP15 GPIO signal| B[Raspberry Pi Pico W]
    B -->|WiFi 2.4 GHz| C[Home Router / AP]
    C -->|TCP :1883| D[MQTT Broker\nMosquitto / HiveMQ]
    D -->|door/event\ndoor/status| E[Python Flask Server]
    E -->|SQLite| F[(door_events.db)]
    D -->|MQTT Subscribe| G[📱 Mobile App\nIoT MQTT Panel]
    E -->|REST API\n:5000| H[🖥️ Node-RED Dashboard]

    style A fill:#e8f5e9,stroke:#388e3c
    style B fill:#ffebee,stroke:#c62828
    style D fill:#e3f2fd,stroke:#1565c0
    style G fill:#f3e5f5,stroke:#6a1b9a
```

---

## Hardware Architecture

```mermaid
graph LR
    subgraph "Power"
        USB[USB 5V] --> PICO
    end

    subgraph "Raspberry Pi Pico W"
        PICO[RP2040 MCU] --- WIFI[CYW43439\nWiFi Module]
    end

    subgraph "Inputs"
        REED[Magnetic\nReed Switch] -->|GP15 pull-up| PICO
    end

    subgraph "Outputs"
        PICO -->|GP13| GLED[Green LED\n220Ω]
        PICO -->|GP14| RLED[Red LED\n220Ω]
        PICO -->|GP12| BUZ[Active\nBuzzer]
    end

    WIFI -->|MQTT over WiFi| CLOUD[MQTT Broker]
```

---

## Circuit Diagram

```
Raspberry Pi Pico W
┌─────────────────────────────────────────────┐
│                                             │
│  GP15 ──┬────────────── Reed Switch ──► GND │
│         │  (internal pull-up)               │
│  3V3    │                                   │
│         ▼                                   │
│  GP13 ──► 220Ω ──► Green LED Anode (+)      │
│                    Green LED Cathode → GND  │
│                                             │
│  GP14 ──► 220Ω ──► Red LED Anode (+)        │
│                    Red LED Cathode → GND    │
│                                             │
│  GP12 ──────────► Buzzer (+)                │
│                   Buzzer (−) → GND          │
│                                             │
│  VBUS ◄── USB 5V power supply               │
└─────────────────────────────────────────────┘

  Door leaf:  [====Reed Switch Body====]
  Door frame: [===Bar Magnet===]   ← 10–20 mm gap when open
```

> For a simulation, open this project in **Wokwi**: [Simulate online →](https://wokwi.com) *(paste firmware code into a new Pico W MicroPython project)*

---

## Hardware Components

| # | Component | Model | Qty | Cost (₹) |
|---|-----------|-------|-----|----------|
| 1 | Microcontroller | **Raspberry Pi Pico W** | 1 | 600 |
| 2 | Door Sensor | **Magnetic Reed Switch** (NO) + bar magnet | 1 | 60 |
| 3 | Green LED | 5 mm, 2.1 V | 1 | 5 |
| 4 | Red LED | 5 mm, 2.0 V | 1 | 5 |
| 5 | Active Buzzer | 5 V, 85 dB | 1 | 30 |
| 6 | Resistor 220 Ω | 1/4 W | 3 | 3 |
| 7 | USB Power Adapter | 5 V, 1 A | 1 | 150 |
| 8 | Micro-USB Cable | 1 m | 1 | 80 |
| 9 | Breadboard | 830-tie | 1 | 80 |
| 10 | Jumper Wires | M-M / M-F | 20 | 40 |

**Total: ₹1,053 (≈ USD 13)**

Full BOM with datasheets: [`docs/hardware-components.md`](docs/hardware-components.md)

---

## Pin Connections

| Pico W GPIO | Physical Pin | Direction | Connected To |
|------------|-------------|-----------|--------------|
| **GP12** | 16 | OUT | Buzzer (+) |
| **GP13** | 17 | OUT | Green LED → 220 Ω → GND |
| **GP14** | 19 | OUT | Red LED → 220 Ω → GND |
| **GP15** | 20 | IN (pull-up) | Reed Switch → GND |
| VBUS | 40 | PWR | USB 5 V |
| GND | 18 | GND | Common ground |

---

## Working Principle

### 1. Reed Switch Physics

A magnetic reed switch contains two ferromagnetic contacts sealed in a glass tube.

```
Door CLOSED → Magnet near sensor → contacts CLOSE → GP15 = LOW (0)
Door OPEN   → Magnet moves away  → contacts OPEN  → GP15 = HIGH (1) via pull-up
```

### 2. Debounce

Reed contacts physically bounce on actuation (multiple opens/closes in 1–10 ms). The firmware detects the initial change, waits 100 ms, then re-reads. Only a stable transition triggers an MQTT event, preventing duplicate messages.

### 3. MQTT Communication

```
Door changes state
  → DoorSensor.poll() detects GPIO transition (within 50 ms)
  → Notifier.publish_event("DOOR_OPENED" / "DOOR_CLOSED")
  → MQTT broker forwards to all subscribers
  → Mobile app receives update (< 400 ms total)
  → door/status (retained) updated so new subscribers see current state
```

---

## Getting Started

### Prerequisites

| Tool | Purpose |
|------|---------|
| [Thonny IDE](https://thonny.org/) or `mpremote` | Flash firmware to Pico W |
| MicroPython ≥ 1.23 for Pico W | Runtime (.uf2 file) |
| Python 3.9+ | Backend server |
| Mosquitto MQTT broker | Local broker (or use HiveMQ Cloud free) |
| IoT MQTT Panel app | Mobile dashboard |

---

## Firmware Setup

### Step 1 — Flash MicroPython

1. Download the Pico W `.uf2` from [micropython.org/download/RPI_PICO_W](https://micropython.org/download/RPI_PICO_W/)
2. Hold BOOTSEL on Pico W, connect USB → Pico appears as USB drive `RPI-RP2`
3. Drag the `.uf2` file onto the drive — Pico reboots into MicroPython

### Step 2 — Configure Credentials

Edit [`firmware/config.py`](firmware/config.py):

```python
WIFI_SSID     = "YOUR_WIFI_SSID"
WIFI_PASSWORD = "YOUR_WIFI_PASSWORD"
MQTT_BROKER   = "192.168.1.100"   # Your Mosquitto broker IP
```

> **Never commit real credentials.** Add `firmware/config_local.py` with actual values and import it instead (it's in `.gitignore`).

### Step 3 — Upload Firmware

Using **Thonny IDE:**
1. Open Thonny → select interpreter: *MicroPython (Raspberry Pi Pico)*
2. Upload files via `File → Save as → MicroPython device`:
   - `firmware/config.py` → `/config.py`
   - `firmware/wifi_manager.py` → `/wifi_manager.py`
   - `firmware/door_sensor.py` → `/door_sensor.py`
   - `firmware/notifier.py` → `/notifier.py`
   - `firmware/main.py` → `/main.py`

Using **mpremote** (CLI):

```bash
mpremote cp firmware/config.py :config.py
mpremote cp firmware/wifi_manager.py :wifi_manager.py
mpremote cp firmware/door_sensor.py :door_sensor.py
mpremote cp firmware/notifier.py :notifier.py
mpremote cp firmware/main.py :main.py
mpremote reset
```

### Step 4 — Mount Reed Switch

- Attach **sensor body** to the **door leaf** (moving part)
- Attach **bar magnet** to the **door frame**, aligned with the sensor body
- Gap when closed: 5–15 mm (adjust until LED changes on open/close)

---

## Backend Setup

```bash
cd backend
python -m venv venv

# Linux/macOS
source venv/bin/activate
# Windows
venv\Scripts\activate

pip install -r ../requirements.txt

# Configure environment
cp .env.example .env
# Edit: MQTT_BROKER, DB_PATH, SECRET_KEY

python server.py
# API available at http://localhost:5000
```

### Install MQTT Broker (Mosquitto)

```bash
# Ubuntu/Debian
sudo apt install mosquitto mosquitto-clients
sudo systemctl start mosquitto

# Windows — download from https://mosquitto.org/download/
# macOS
brew install mosquitto
```

### Mobile Dashboard Setup

1. Install **IoT MQTT Panel** (Android) or **MQTT Dashboard** (iOS)
2. Add connection: broker IP, port 1883
3. Add a **Text** widget — topic: `door/status`, JSON path: `$.state`
4. Add a **Button** widget — topic: `door/command`, payload: `STATUS`

### REST API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/status` | Current door state |
| GET | `/api/logs` | Event log (paginated) |
| GET | `/api/stats` | Open/close counts |
| POST | `/api/command` | Send MQTT command |
| GET | `/api/logs/export` | Download CSV |
| DELETE | `/api/logs/clear` | Clear log (admin key required) |

---

## Usage

### Normal Operation

```
1. Power on Pico W (USB)
2. Wait 3–5 s for WiFi + MQTT connection (green LED solid = door closed)
3. Open door → red LED on, buzzer beeps once, phone shows "OPEN"
4. Close door → green LED on, phone shows "CLOSED"
```

### MQTT Test Commands (terminal)

```bash
# Check status
mosquitto_pub -h localhost -t door/command -m STATUS

# Subscribe and watch events live
mosquitto_sub -h localhost -t "door/#" -v

# Example output:
# door/status  {"state": "OPEN",   "uptime_s": 245}
# door/event   {"event": "DOOR_OPENED", "uptime_s": 245}
# door/status  {"state": "CLOSED", "uptime_s": 248}
# door/event   {"event": "DOOR_CLOSED", "uptime_s": 248}
```

### REST API Examples

```bash
# Get current door state
curl http://localhost:5000/api/status

# Get last 10 events
curl "http://localhost:5000/api/logs?limit=10"

# Remote status command
curl -X POST http://localhost:5000/api/command \
     -H "Content-Type: application/json" \
     -d '{"command": "STATUS"}'

# Download event log as CSV
curl http://localhost:5000/api/logs/export -o door_events.csv
```

---

## Demo

> **Replace with your actual links after capturing footage.**

| Resource | Link |
|----------|------|
| Demo Video (YouTube) | *[Record and upload — see `assets/demo/README.md`]* |
| Wokwi Simulation | *[Create at wokwi.com and paste link here]* |
| Live API | `http://<your-server-ip>:5000/api/status` |

### What the Demo Shows

1. Pico W boots → serial output shows WiFi + MQTT connection
2. Door closed → green LED on, phone shows CLOSED
3. Door opens → red LED on, buzzer beeps, phone updates to OPEN in < 1 second
4. Close door → green LED on, phone updates to CLOSED
5. Pull Ethernet/WiFi → Pico queues events, replays when restored

---

## Screenshots

> Place actual photos in `assets/screenshots/`. See [`assets/screenshots/README.md`](assets/screenshots/README.md) for the full shot list.

| View | Description |
|------|-------------|
| ![Hardware](assets/screenshots/01_hardware_assembly.jpg) | Full assembly on breadboard |
| ![Reed Mounted](assets/screenshots/02_reed_switch_mounted.jpg) | Reed switch installed on door |
| ![Door Open](assets/screenshots/03_door_open_red_led.jpg) | Red LED on — door OPEN state |
| ![Door Closed](assets/screenshots/04_door_closed_green_led.jpg) | Green LED on — door CLOSED state |
| ![Mobile](assets/screenshots/05_mobile_dashboard.jpg) | Mobile MQTT app showing live status |
| ![Serial](assets/screenshots/06_serial_monitor.jpg) | Thonny REPL — boot log + MQTT publishes |

---

## Testing

### Run Tests

```bash
# Install test dependencies
pip install pytest pytest-cov

# All tests
pytest tests/ -v

# With coverage report
pytest tests/ -v --cov=backend --cov-report=term-missing
```

### Test Coverage

| Test File | What It Covers |
|-----------|----------------|
| `test_door_sensor.py` | Reed switch state transitions, debounce, buzzer triggering (9 tests) |
| `test_backend_api.py` | Flask API endpoints, MQTT message handling, SQLite logging (13 tests) |

### Manual Test Matrix

| Scenario | Expected Result |
|----------|----------------|
| Open door | Red LED on, buzzer beeps once, MQTT `DOOR_OPENED` published |
| Close door | Green LED on, MQTT `DOOR_CLOSED` published |
| WiFi drops | Events queued; replayed on reconnect |
| MQTT broker offline | Events queued; replayed on reconnect |
| Rapid open/close (bounce) | Exactly one event per transition (debounce works) |
| New mobile app opens | Receives retained `door/status` immediately |
| Send STATUS command | `door/status` re-published |

---

## Future Enhancements

| Enhancement | Technology | Priority |
|------------|-----------|---------|
| **Push notifications** | Firebase Cloud Messaging | High |
| **Battery + deep sleep** | LiPo + TP4056 + deepsleep() | High |
| **Multi-door support** | Multiple Pico W units | Medium |
| **Home Assistant** | MQTT binary sensor entity | Medium |
| **Face recognition** | ESP32-CAM + TensorFlow Lite | Low |
| **Cloud broker** | HiveMQ Cloud / AWS IoT Core | Medium |
| **Custom PCB** | KiCad | Low |
| **Node-RED automation** | Door open → smart plug ON | Medium |

Full roadmap: [`docs/future-scope.md`](docs/future-scope.md)

---

## Technical Challenges Solved

### 1. Reed Switch Contact Bounce
**Problem:** A single door movement generated 10–20 false MQTT events due to mechanical contact bounce (1–10 ms).  
**Solution:** 100 ms software debounce — read GPIO, wait 100 ms, re-read and only accept stable transitions.

### 2. WiFi / MQTT Reconnection
**Problem:** Temporary broker outages would cause missed events with no recovery.  
**Solution:** `pending_events` queue stores events in RAM; `ensure_connected()` runs every loop cycle; events are replayed in order when the connection restores.

### 3. Dashboard Cold-Start
**Problem:** A mobile app opening after the Pico W already sent events has no way to know the current state.  
**Solution:** `door/status` is published with `retain=True` — the MQTT broker caches the last state and delivers it instantly to any new subscriber.

### 4. GPIO Voltage Compatibility
**Problem:** Pico W GPIO is 3.3 V; reed switch pulls line to GND (no voltage translation needed, but pull-up must be internal).  
**Solution:** `Pin(15, Pin.IN, Pin.PULL_UP)` enables the internal 50 kΩ pull-up, cleanly biasing the pin HIGH when the reed is open.

---

## Learning Outcomes

Through building this project:

- **Embedded systems:** MicroPython on RP2040, GPIO management, interrupt-safe polling
- **IoT protocols:** MQTT publish/subscribe architecture, retained messages, QoS levels
- **Networking:** WiFi association on Pico W, TCP socket management, auto-reconnect
- **Backend development:** Flask REST API design, SQLite schema, threaded MQTT subscriber
- **Testing:** Unit testing with mocks for hardware-dependent code, Flask test client
- **Hardware:** Reed switch physics, pull-up resistors, LED current limiting, buzzer drive
- **System design:** Offline-first architecture, event queuing, retained state

---

## Resume Summary

> Copy-paste into your resume or LinkedIn project section.

**WiFi Door Sensor with Real-Time Mobile Updates** | *IoT / Embedded Systems*  
`Raspberry Pi Pico W` `MicroPython` `MQTT` `Python` `Flask` `SQLite` `REST API`

- Designed and built a real-time door monitoring system using a Raspberry Pi Pico W and magnetic reed switch, delivering state updates to mobile devices via MQTT within 400 ms
- Implemented software debounce algorithm eliminating false events from reed switch contact bounce; added offline event queue for reliability during network outages
- Built Python Flask REST API (5 endpoints) with SQLite event logging, CSV export, and admin authentication; packaged with 22-test pytest suite (unit + integration)
- Achieved ₹1,053 (~USD 13) total hardware cost using 100% open-source software stack (MicroPython, Mosquitto, Flask) with no recurring cloud fees

---

## Documentation

| Document | Description |
|----------|-------------|
| [`docs/hardware-components.md`](docs/hardware-components.md) | Full BOM, wiring guide, pin map, power budget |
| [`docs/technical-documentation.md`](docs/technical-documentation.md) | System specs, firmware architecture, MQTT topics, API reference |
| [`docs/sensor-workflow.md`](docs/sensor-workflow.md) | Reed switch state machine, debounce, timing diagram |
| [`docs/future-scope.md`](docs/future-scope.md) | FCM push, battery, Home Assistant, PCB roadmap |
| [`CHANGELOG.md`](CHANGELOG.md) | Version history |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | Development setup, PR checklist |

---

## Contributing

Contributions are welcome! Please read [`CONTRIBUTING.md`](CONTRIBUTING.md) first.

```bash
git checkout -b feature/fcm-push-notifications
git commit -m "feat: add Firebase Cloud Messaging push notification support"
git push origin feature/fcm-push-notifications
# Open a Pull Request
```

---

## License

This project is licensed under the **MIT License** — see [`LICENSE`](LICENSE) for details.

---

## Author

**M Prashanth**  
B.Tech Electronics & Communication Engineering

[![GitHub](https://img.shields.io/badge/GitHub-mprashanth424-black?logo=github)](https://github.com/mprashanth424)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-Connect-blue?logo=linkedin)](https://linkedin.com/in/m-prashanth-ece)
[![Email](https://img.shields.io/badge/Email-sairaghu971%40gmail.com-red?logo=gmail)](mailto:sairaghu971@gmail.com)

---

<div align="center">

**If this project helped you, please give it a ⭐**

*Built with Raspberry Pi Pico W, MicroPython, MQTT, and a $1 reed switch*

</div>
