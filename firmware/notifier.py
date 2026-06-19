"""
MQTT notification dispatcher for Raspberry Pi Pico W.
Publishes door events and status to an MQTT broker, subscribes to
commands from the mobile dashboard.

Requires: umqtt.simple  (ships with MicroPython firmware >= 1.19)
"""

import json
import time
from umqtt.simple import MQTTClient
from config import (
    MQTT_BROKER, MQTT_PORT, MQTT_CLIENT_ID, MQTT_USER, MQTT_PASS,
    TOPIC_STATUS, TOPIC_EVENT, TOPIC_COMMAND, TOPIC_HEARTBEAT,
    MQTT_RECONNECT_WAIT,
)


class Notifier:
    """
    Thin wrapper around umqtt.simple that handles reconnection and
    provides typed publish methods.
    """

    def __init__(self, on_command=None):
        """
        on_command: callable(cmd: str) — called with incoming command strings
                    such as "STATUS", "OPEN_LOCK", "CLOSE_LOCK".
        """
        self._on_command = on_command
        self._client: MQTTClient | None = None
        self._connect()

    # ── Connection ─────────────────────────────────────────────────────────────

    def _connect(self):
        print(f"[MQTT] Connecting to {MQTT_BROKER}:{MQTT_PORT}...", end="")
        try:
            client = MQTTClient(
                client_id=MQTT_CLIENT_ID,
                server=MQTT_BROKER,
                port=MQTT_PORT,
                user=MQTT_USER or None,
                password=MQTT_PASS or None,
                keepalive=60,
            )
            client.set_callback(self._message_cb)
            client.connect()
            client.subscribe(TOPIC_COMMAND)
            self._client = client
            print(" connected")
        except Exception as exc:
            print(f" failed: {exc}")
            self._client = None

    def ensure_connected(self) -> bool:
        """Attempt reconnect if the broker link is down. Returns True if live."""
        if self._client is None:
            self._connect()
        return self._client is not None

    def check_messages(self):
        """Non-blocking check for incoming MQTT messages. Call in main loop."""
        if self._client is None:
            return
        try:
            self._client.check_msg()
        except Exception as exc:
            print(f"[MQTT] check_msg error: {exc} — reconnecting in {MQTT_RECONNECT_WAIT}s")
            self._client = None
            time.sleep(MQTT_RECONNECT_WAIT)
            self._connect()

    # ── Publish ────────────────────────────────────────────────────────────────

    def publish_event(self, event: str, uptime_s: int):
        """Publish an ACCESS/DOOR event to door/event."""
        payload = json.dumps({
            "event":    event,
            "uptime_s": uptime_s,
        })
        self._publish(TOPIC_EVENT, payload, retain=False)

    def publish_status(self, door_state: str, uptime_s: int):
        """Publish the current door state to door/status (retained)."""
        payload = json.dumps({
            "state":    door_state,
            "uptime_s": uptime_s,
        })
        self._publish(TOPIC_STATUS, payload, retain=True)

    def publish_heartbeat(self, door_state: str, uptime_s: int):
        """Publish a periodic health ping to door/heartbeat."""
        payload = json.dumps({
            "state":    door_state,
            "uptime_s": uptime_s,
        })
        self._publish(TOPIC_HEARTBEAT, payload, retain=False)

    # ── Private ────────────────────────────────────────────────────────────────

    def _publish(self, topic: bytes, payload: str, retain: bool = False):
        if self._client is None:
            print(f"[MQTT] Not connected — dropping: {payload}")
            return
        try:
            self._client.publish(topic, payload.encode(), retain=retain)
            print(f"[MQTT] Published → {topic.decode()}: {payload}")
        except Exception as exc:
            print(f"[MQTT] Publish error: {exc}")
            self._client = None

    def _message_cb(self, topic: bytes, msg: bytes):
        cmd = msg.decode().strip().upper()
        print(f"[MQTT] Command received: {cmd}")
        if self._on_command:
            self._on_command(cmd)
