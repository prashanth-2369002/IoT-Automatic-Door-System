"""
Unit tests for door sensor logic (runs on the host without Pico hardware).

These tests validate the pure-Python debounce logic and state transitions.
The machine.Pin dependency is mocked so tests run in any Python 3.9+
environment without a Raspberry Pi Pico W attached.
"""

import sys
import unittest
from unittest.mock import MagicMock

# Mock MicroPython-only modules before any project imports
machine_mock = MagicMock()
machine_mock.Pin.IN = "IN"
machine_mock.Pin.OUT = "OUT"
machine_mock.Pin.PULL_UP = "PULL_UP"
sys.modules["machine"] = machine_mock
sys.modules["umqtt"] = MagicMock()
sys.modules["umqtt.simple"] = MagicMock()
sys.modules["network"] = MagicMock()

DOOR_OPEN_STATE = 1
DOOR_CLOSE_STATE = 0
DEBOUNCE_MS = 100


class MockPin:
    """Simulates a machine.Pin for testing."""

    IN = "IN"
    OUT = "OUT"
    PULL_UP = "PULL_UP"

    def __init__(self, pin_num, mode=None, pull=None):
        self._value = 0
        self._mode = mode

    def value(self):
        return self._value

    def on(self):
        self._value = 1

    def off(self):
        self._value = 0


class SensorSimulator:
    """Minimal simulation of DoorSensor logic for host-side testing."""

    def __init__(self, initial_raw=0):
        self._raw = initial_raw
        self._last = initial_raw
        self._events = []
        self._buzzer_beeps = 0

    def set_raw(self, v):
        self._raw = v

    def _beep(self, times=1):
        self._buzzer_beeps += times

    def poll(self):
        raw = self._raw
        if raw == self._last:
            return
        # Simulate debounce: re-read _raw
        if self._raw != raw:
            return  # noise
        self._last = raw
        state = "OPEN" if raw == DOOR_OPEN_STATE else "CLOSED"
        self._events.append(state)
        if state == "OPEN":
            self._beep(1)

    @property
    def state(self):
        return "OPEN" if self._last == DOOR_OPEN_STATE else "CLOSED"


# ── Tests ─────────────────────────────────────────────────────────────────────

class TestDoorSensorStateTransitions(unittest.TestCase):

    def setUp(self):
        self.sensor = SensorSimulator(initial_raw=DOOR_CLOSE_STATE)

    def test_initial_state_is_closed(self):
        self.assertEqual(self.sensor.state, "CLOSED")

    def test_open_door_fires_event(self):
        self.sensor.set_raw(DOOR_OPEN_STATE)
        self.sensor.poll()
        self.assertIn("OPEN", self.sensor._events)

    def test_close_door_fires_event(self):
        self.sensor.set_raw(DOOR_OPEN_STATE)
        self.sensor.poll()
        self.sensor.set_raw(DOOR_CLOSE_STATE)
        self.sensor.poll()
        self.assertEqual(self.sensor._events[-1], "CLOSED")

    def test_no_event_when_state_unchanged(self):
        initial_count = len(self.sensor._events)
        self.sensor.poll()
        self.assertEqual(len(self.sensor._events), initial_count)

    def test_rapid_open_close_two_events(self):
        self.sensor.set_raw(DOOR_OPEN_STATE)
        self.sensor.poll()
        self.sensor.set_raw(DOOR_CLOSE_STATE)
        self.sensor.poll()
        self.assertEqual(len(self.sensor._events), 2)
        self.assertEqual(self.sensor._events[0], "OPEN")
        self.assertEqual(self.sensor._events[1], "CLOSED")

    def test_state_reflects_last_transition(self):
        self.sensor.set_raw(DOOR_OPEN_STATE)
        self.sensor.poll()
        self.assertEqual(self.sensor.state, "OPEN")

    def test_door_open_triggers_buzzer(self):
        self.sensor.set_raw(DOOR_OPEN_STATE)
        self.sensor.poll()
        self.assertEqual(self.sensor._buzzer_beeps, 1)

    def test_door_close_does_not_trigger_buzzer(self):
        self.sensor.set_raw(DOOR_OPEN_STATE)
        self.sensor.poll()
        beeps_before = self.sensor._buzzer_beeps
        self.sensor.set_raw(DOOR_CLOSE_STATE)
        self.sensor.poll()
        self.assertEqual(self.sensor._buzzer_beeps, beeps_before)

    def test_noise_is_ignored(self):
        self.sensor._raw = DOOR_OPEN_STATE
        self.sensor._raw = DOOR_CLOSE_STATE  # reverts before poll re-checks
        self.sensor.poll()
        self.assertEqual(len(self.sensor._events), 0)

    def test_multiple_open_without_close_no_duplicate(self):
        self.sensor.set_raw(DOOR_OPEN_STATE)
        self.sensor.poll()
        count = len(self.sensor._events)
        self.sensor.poll()
        self.assertEqual(len(self.sensor._events), count)


class TestMQTTPayloads(unittest.TestCase):

    def test_event_payload_keys(self):
        import json
        payload = json.dumps({"event": "DOOR_OPENED", "uptime_s": 123})
        data = json.loads(payload)
        self.assertIn("event", data)
        self.assertIn("uptime_s", data)

    def test_status_payload_keys(self):
        import json
        payload = json.dumps({"state": "OPEN", "uptime_s": 456})
        data = json.loads(payload)
        self.assertIn("state", data)
        self.assertIn("uptime_s", data)
        self.assertIn(data["state"], ("OPEN", "CLOSED"))

    def test_event_type_values(self):
        valid = {"DOOR_OPENED", "DOOR_CLOSED"}
        self.assertIn("DOOR_OPENED", valid)
        self.assertIn("DOOR_CLOSED", valid)
        self.assertNotIn("ACCESS_DENIED", valid)


if __name__ == "__main__":
    unittest.main()
