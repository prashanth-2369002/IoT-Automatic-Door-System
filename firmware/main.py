"""
WiFi Door Sensor with Real-Time Mobile Updates
Raspberry Pi Pico W  ·  MicroPython  ·  MQTT

Hardware:
  - Raspberry Pi Pico W
  - Magnetic reed switch (GP15 → GND)
  - Green LED (GP13, via 220Ω)
  - Red   LED (GP14, via 220Ω)
  - Active buzzer (GP12)

Author  : M Prashanth
License : MIT
"""

import time
from config import HEARTBEAT_INTERVAL, MQTT_RECONNECT_WAIT
import wifi_manager
from door_sensor import DoorSensor
from notifier import Notifier


# ─── Boot ─────────────────────────────────────────────────────────────────────

print("\n" + "=" * 50)
print("  WiFi Door Sensor  v1.0")
print("  Raspberry Pi Pico W + Reed Switch")
print("=" * 50 + "\n")

boot_time = time.time()
wlan = wifi_manager.connect()

# ─── State ────────────────────────────────────────────────────────────────────

last_heartbeat = 0
pending_events: list[tuple[str, int]] = []   # queued while MQTT is down


def uptime() -> int:
    return int(time.time() - boot_time)


# ─── Callbacks ────────────────────────────────────────────────────────────────

notifier: "Notifier | None" = None


def on_door_change(state: str):
    """Called by DoorSensor whenever the reed switch transitions."""
    t = uptime()
    event = "DOOR_OPENED" if state == "OPEN" else "DOOR_CLOSED"
    if notifier and notifier.ensure_connected():
        notifier.publish_event(event, t)
        notifier.publish_status(state, t)
    else:
        pending_events.append((event, t))
        print(f"[Main] Event queued (MQTT offline): {event}")


def on_command(cmd: str):
    """Called by Notifier when a dashboard command arrives."""
    if cmd == "STATUS":
        notifier.publish_status(sensor.state, uptime())
    else:
        print(f"[Main] Unhandled command: {cmd}")


# ─── Init sensors & MQTT ──────────────────────────────────────────────────────

sensor   = DoorSensor(on_change=on_door_change)
notifier = Notifier(on_command=on_command)

# Publish initial state so dashboard is up to date immediately
if notifier.ensure_connected():
    notifier.publish_status(sensor.state, uptime())

# ─── Main Loop ────────────────────────────────────────────────────────────────

print("[Main] Entering main loop")

while True:
    # Flush events queued while MQTT was offline
    if pending_events and notifier.ensure_connected():
        while pending_events:
            ev, t = pending_events.pop(0)
            notifier.publish_event(ev, t)

    # Poll reed switch (software debounce inside DoorSensor.poll)
    sensor.poll()

    # Check for incoming MQTT commands
    notifier.check_messages()

    # Periodic heartbeat
    now = time.time()
    if now - last_heartbeat >= HEARTBEAT_INTERVAL:
        last_heartbeat = now
        if notifier.ensure_connected():
            notifier.publish_heartbeat(sensor.state, uptime())

    # Keep WiFi alive
    wlan = wifi_manager.ensure_connected(wlan)

    time.sleep_ms(50)   # 50 ms poll cycle — fast enough for human-speed doors
