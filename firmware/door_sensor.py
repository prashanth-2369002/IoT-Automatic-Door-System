"""
Reed switch door sensor for Raspberry Pi Pico W.

Wiring:
  Reed switch leg A  →  GP15  (with internal pull-up enabled)
  Reed switch leg B  →  GND

State logic:
  Door CLOSED  →  magnet holds switch contacts CLOSED  →  GPIO reads LOW  (0)
  Door OPEN    →  magnet moves away → contacts open     →  GPIO reads HIGH (1)
"""

from machine import Pin, Timer
import time
from config import PIN_REED_SWITCH, PIN_LED_GREEN, PIN_LED_RED, PIN_BUZZER
from config import DOOR_OPEN_STATE, DEBOUNCE_MS, BUZZER_ON_MS, BUZZER_OFF_MS


class DoorSensor:
    """
    Manages the magnetic reed switch and LED/buzzer indicators.

    Usage:
        sensor = DoorSensor(on_change=my_callback)
        while True:
            sensor.poll()
            time.sleep_ms(50)
    """

    def __init__(self, on_change=None):
        """
        on_change: callable(state: str) — called with "OPEN" or "CLOSED"
                   whenever the door state transitions.
        """
        self._reed   = Pin(PIN_REED_SWITCH, Pin.IN,  Pin.PULL_UP)
        self._green  = Pin(PIN_LED_GREEN,   Pin.OUT)
        self._red    = Pin(PIN_LED_RED,     Pin.OUT)
        self._buzzer = Pin(PIN_BUZZER,      Pin.OUT)

        self._on_change   = on_change
        self._last_state  = self._read_raw()
        self._last_change = time.ticks_ms()

        self._update_leds(self._last_state)
        print(f"[Sensor] Initialized — door is {self.state}")

    # ── Public API ─────────────────────────────────────────────────────────────

    @property
    def state(self) -> str:
        return "OPEN" if self._last_state == DOOR_OPEN_STATE else "CLOSED"

    @property
    def is_open(self) -> bool:
        return self._last_state == DOOR_OPEN_STATE

    def poll(self):
        """
        Call in the main loop.  Reads the GPIO with software debounce
        and fires on_change if the state has transitioned.
        """
        raw = self._read_raw()
        if raw == self._last_state:
            return

        # Debounce: wait DEBOUNCE_MS before accepting the change
        time.sleep_ms(DEBOUNCE_MS)
        if self._read_raw() != raw:
            return   # Noise — ignore

        self._last_state  = raw
        self._last_change = time.ticks_ms()
        self._update_leds(raw)

        new_state = "OPEN" if raw == DOOR_OPEN_STATE else "CLOSED"
        print(f"[Sensor] Door {new_state}")

        if new_state == "OPEN":
            self._beep(times=1)

        if self._on_change:
            self._on_change(new_state)

    def uptime_since_change_s(self) -> int:
        return time.ticks_diff(time.ticks_ms(), self._last_change) // 1000

    # ── Private ────────────────────────────────────────────────────────────────

    def _read_raw(self) -> int:
        return self._reed.value()

    def _update_leds(self, raw: int):
        if raw == DOOR_OPEN_STATE:
            self._red.on()
            self._green.off()
        else:
            self._green.on()
            self._red.off()

    def _beep(self, times: int = 1):
        for i in range(times):
            self._buzzer.on()
            time.sleep_ms(BUZZER_ON_MS)
            self._buzzer.off()
            if i < times - 1:
                time.sleep_ms(BUZZER_OFF_MS)
