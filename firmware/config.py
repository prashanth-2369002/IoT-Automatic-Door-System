# ─── WiFi Credentials ─────────────────────────────────────────────────────────
WIFI_SSID     = "YOUR_WIFI_SSID"
WIFI_PASSWORD = "YOUR_WIFI_PASSWORD"

# ─── MQTT Broker ──────────────────────────────────────────────────────────────
MQTT_BROKER   = "192.168.1.100"   # Replace with your broker IP or cloud host
MQTT_PORT     = 1883
MQTT_CLIENT_ID = "pico_door_01"
MQTT_USER     = ""                # Leave empty if broker has no auth
MQTT_PASS     = ""

# ─── MQTT Topics ──────────────────────────────────────────────────────────────
TOPIC_STATUS    = b"door/status"     # Publish: OPEN / CLOSED
TOPIC_EVENT     = b"door/event"      # Publish: JSON event payload
TOPIC_COMMAND   = b"door/command"    # Subscribe: OPEN_LOCK / CLOSE_LOCK / STATUS
TOPIC_HEARTBEAT = b"door/heartbeat"  # Publish: periodic health ping

# ─── GPIO Pin Assignments (Raspberry Pi Pico W) ───────────────────────────────
PIN_REED_SWITCH = 15   # GP15 — one leg to pin, other leg to GND (internal pull-up)
PIN_LED_GREEN   = 13   # GP13 — door CLOSED indicator (via 220Ω resistor)
PIN_LED_RED     = 14   # GP14 — door OPEN indicator   (via 220Ω resistor)
PIN_BUZZER      = 12   # GP12 — active buzzer for audio alerts

# ─── Sensor Logic ─────────────────────────────────────────────────────────────
# Reed switch wiring: switch between GP15 and GND, internal pull-up enabled.
# Door CLOSED → magnet holds reed closed → GPIO reads LOW  (0)
# Door OPEN   → magnet moves away → reed opens → GPIO reads HIGH (1)
DOOR_OPEN_STATE  = 1   # GPIO level that indicates door is OPEN
DOOR_CLOSE_STATE = 0   # GPIO level that indicates door is CLOSED

# ─── Timing ───────────────────────────────────────────────────────────────────
DEBOUNCE_MS         = 100    # Reed switch debounce window (milliseconds)
HEARTBEAT_INTERVAL  = 30     # Seconds between heartbeat MQTT publishes
MQTT_RECONNECT_WAIT = 5      # Seconds between reconnection attempts
WIFI_TIMEOUT        = 15     # Seconds to wait for WiFi association

# ─── Buzzer ───────────────────────────────────────────────────────────────────
BUZZER_ON_MS  = 200   # Buzzer beep duration on door-open event
BUZZER_OFF_MS = 100   # Gap between beeps
