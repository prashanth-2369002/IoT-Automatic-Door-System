"""
Flask REST API tests — run without a live MQTT broker.
The MQTT background thread is not started during tests;
we interact only with the HTTP API and the SQLite in-memory database.
"""

import json
import os
import pathlib
import sqlite3
import sys
import unittest
from unittest.mock import MagicMock, patch

# Stub paho-mqtt and set env vars before importing server
sys.modules.setdefault("paho", MagicMock())
sys.modules.setdefault("paho.mqtt", MagicMock())
sys.modules.setdefault("paho.mqtt.client", MagicMock())

os.environ.setdefault("DB_PATH", ":memory:")
os.environ.setdefault("MQTT_BROKER", "localhost")
os.environ.setdefault("SECRET_KEY", "test_secret_key")

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "backend"))

import server  # noqa: E402 — must come after env-var setup

import pytest  # noqa: E402


class TestFlaskAPI(unittest.TestCase):

    def setUp(self):
        server.app.config["TESTING"] = True
        server._db_conn = sqlite3.connect(":memory:", check_same_thread=False)
        server._db_conn.row_factory = sqlite3.Row
        server.init_db()
        self.client = server.app.test_client()
        server.door_state.update({"state": "UNKNOWN", "updated_at": None})

    def tearDown(self):
        if server._db_conn:
            server._db_conn.close()
            server._db_conn = None

    def test_status_returns_200(self):
        resp = self.client.get("/api/status")
        self.assertEqual(resp.status_code, 200)

    def test_status_has_state_key(self):
        resp = self.client.get("/api/status")
        data = json.loads(resp.data)
        self.assertIn("state", data)

    def test_status_reflects_door_state(self):
        server.door_state["state"] = "OPEN"
        resp = self.client.get("/api/status")
        data = json.loads(resp.data)
        self.assertEqual(data["state"], "OPEN")

    def test_logs_empty_returns_list(self):
        resp = self.client.get("/api/logs")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(json.loads(resp.data), [])

    def test_logs_after_insert(self):
        server.log_event("DOOR_OPENED", "", "reed_switch", '{"event":"DOOR_OPENED"}')
        resp = self.client.get("/api/logs")
        data = json.loads(resp.data)
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]["event"], "DOOR_OPENED")

    def test_logs_filter_by_event(self):
        server.log_event("DOOR_OPENED", "", "reed_switch", "{}")
        server.log_event("DOOR_CLOSED", "", "reed_switch", "{}")
        resp = self.client.get("/api/logs?event=DOOR_OPENED")
        data = json.loads(resp.data)
        self.assertTrue(all(r["event"] == "DOOR_OPENED" for r in data))

    def test_command_invalid_returns_400(self):
        resp = self.client.post(
            "/api/command",
            data=json.dumps({"command": "EXPLODE"}),
            content_type="application/json",
        )
        self.assertEqual(resp.status_code, 400)

    def test_command_status_returns_sent(self):
        with patch("server.mqtt_lib") as mock_mqtt:
            mock_mqtt.Client.return_value = MagicMock()
            resp = self.client.post(
                "/api/command",
                data=json.dumps({"command": "STATUS"}),
                content_type="application/json",
            )
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(json.loads(resp.data)["sent"], "STATUS")

    def test_clear_requires_admin_key(self):
        resp = self.client.delete("/api/logs/clear")
        self.assertEqual(resp.status_code, 401)

    def test_clear_with_correct_key(self):
        server.log_event("DOOR_OPENED", "", "reed", "{}")
        resp = self.client.delete(
            "/api/logs/clear",
            headers={"X-Admin-Key": "test_secret_key"},
        )
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(json.loads(resp.data)["cleared"])

    def test_export_returns_csv(self):
        server.log_event("DOOR_OPENED", "", "reed", "{}")
        resp = self.client.get("/api/logs/export")
        self.assertEqual(resp.status_code, 200)
        self.assertIn("text/csv", resp.content_type)
        self.assertIn(b"DOOR_OPENED", resp.data)

    def test_on_message_door_opened_updates_state(self):
        msg = MagicMock()
        msg.topic = "door/event"
        msg.payload = b'{"event":"DOOR_OPENED","uptime_s":100}'
        server.on_message(None, None, msg)
        self.assertEqual(server.door_state["state"], "OPEN")

    def test_on_message_door_closed_updates_state(self):
        msg = MagicMock()
        msg.topic = "door/event"
        msg.payload = b'{"event":"DOOR_CLOSED","uptime_s":200}'
        server.on_message(None, None, msg)
        self.assertEqual(server.door_state["state"], "CLOSED")

    def test_on_message_invalid_json_handled(self):
        msg = MagicMock()
        msg.topic = "door/event"
        msg.payload = b"not json"
        try:
            server.on_message(None, None, msg)
        except Exception as exc:
            self.fail(f"on_message raised unexpectedly: {exc}")


# ── pytest-style fixtures ──────────────────────────────────────────────────────

@pytest.fixture
def client():
    server._db_conn = None
    server.app.config["TESTING"] = True
    with server.app.test_client() as c:
        with server.app.app_context():
            server.init_db()
            yield c
    server._db_conn = None


def test_status_endpoint(client):
    resp = client.get("/api/status")
    assert resp.status_code == 200
    data = json.loads(resp.data)
    assert "state" in data


def test_logs_empty(client):
    resp = client.get("/api/logs")
    assert resp.status_code == 200
    assert json.loads(resp.data) == []


def test_log_event_and_retrieve(client):
    with server.app.app_context():
        server.log_event("DOOR_OPENED", "", "reed", "{}")
        server.log_event("DOOR_CLOSED", "", "reed", "{}")

    resp = client.get("/api/logs")
    data = json.loads(resp.data)
    assert len(data) == 2
    assert data[0]["event"] == "DOOR_CLOSED"  # descending order


def test_logs_filter_by_event(client):
    with server.app.app_context():
        server.log_event("DOOR_OPENED", "", "reed", "{}")
        server.log_event("DOOR_CLOSED", "", "reed", "{}")

    resp = client.get("/api/logs?event=DOOR_OPENED")
    data = json.loads(resp.data)
    assert all(r["event"] == "DOOR_OPENED" for r in data)


def test_logs_pagination(client):
    with server.app.app_context():
        for _ in range(5):
            server.log_event("DOOR_OPENED", "", "test", "{}")

    resp = client.get("/api/logs?limit=2&offset=0")
    assert len(json.loads(resp.data)) == 2


def test_command_invalid(client):
    resp = client.post(
        "/api/command",
        data=json.dumps({"command": "EXPLODE"}),
        content_type="application/json",
    )
    assert resp.status_code == 400


def test_clear_logs_unauthorized(client):
    resp = client.delete("/api/logs/clear")
    assert resp.status_code == 401


def test_clear_logs_authorized(client):
    with server.app.app_context():
        server.log_event("TEST", "", "", "{}")
    resp = client.delete(
        "/api/logs/clear",
        headers={"X-Admin-Key": server.SECRET_KEY},
    )
    assert resp.status_code == 200

    resp2 = client.get("/api/logs")
    assert json.loads(resp2.data) == []


def test_stats_endpoint(client):
    with server.app.app_context():
        server.log_event("DOOR_OPENED", "", "reed_switch", "{}")
        server.log_event("DOOR_CLOSED", "", "reed_switch", "{}")

    resp = client.get("/api/stats")
    data = json.loads(resp.data)
    assert data["door_opened"] == 1
    assert data["door_closed"] == 1
    assert data["total_events"] == 2


def test_export_csv(client):
    with server.app.app_context():
        server.log_event("DOOR_OPENED", "", "test", "{}")

    resp = client.get("/api/logs/export")
    assert resp.status_code == 200
    assert b"timestamp" in resp.data
    assert b"DOOR_OPENED" in resp.data


if __name__ == "__main__":
    unittest.main()
