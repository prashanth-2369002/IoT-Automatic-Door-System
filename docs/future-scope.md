# Future Scope

## Roadmap

### Phase 2 — Enhanced Sensing & Feedback (Near-term)

| Feature | Technology | Effort | Impact |
|---------|-----------|--------|--------|
| **Multiple door support** | Multiple Pico W units, MQTT topic per door | Low | High |
| **Battery backup** | LiPo + TP4056 charger + power-save deep sleep | Medium | High |
| **Tamper detection** | Accelerometer (MPU-6050) to detect sensor removal | Medium | High |
| **Visitor camera snapshot** | OV2640 camera module via SPI | High | High |
| **PIR motion pre-alert** | HC-SR501 on second GPIO — alert before door opens | Low | Medium |

**Deep sleep power management (Pico W):**
```python
import machine
# Wake on reed-switch GPIO edge — drops to ~25 µA during idle
machine.deepsleep()          # wake on EXT0 (reed change)
```

---

### Phase 3 — Cloud Integration (Medium-term)

| Feature | Technology | Benefit |
|---------|-----------|---------|
| **Push notifications** | Firebase Cloud Messaging (FCM) via HTTP | Instant phone alerts even when app is closed |
| **Cloud MQTT broker** | HiveMQ Cloud free tier / AWS IoT Core | Remote access without port forwarding |
| **Access history dashboard** | Grafana + InfluxDB time-series | Visual open/close timeline |
| **Event export** | Google Sheets via Zapier webhook | Audit trail in spreadsheet |
| **Voice alert** | Raspberry Pi speaker + pyttsx3 | Audio "Front door opened" announcement |

**FCM push notification snippet (backend addition):**
```python
import requests
def send_push(state: str):
    requests.post(
        "https://fcm.googleapis.com/fcm/send",
        headers={"Authorization": f"key={FCM_SERVER_KEY}"},
        json={"to": DEVICE_TOKEN, "notification": {"title": "Door Alert", "body": f"Door is {state}"}}
    )
```

---

### Phase 4 — Smart Home Integration (Long-term)

| Feature | Description |
|---------|-------------|
| **Home Assistant** | MQTT sensor entity — live tile in HA dashboard |
| **Google Home / Alexa** | "Hey Google, is the front door open?" |
| **IFTTT automation** | "If door opens after 10 PM → send SMS" |
| **Node-RED flow** | Visual automation: door open → turn on porch light via smart plug |
| **NFC tag unlock** | PN532 module → NFC phone tap logs visitor entry |

**Home Assistant configuration.yaml:**
```yaml
mqtt:
  binary_sensor:
    - name: "Front Door"
      state_topic: "door/status"
      value_template: "{{ value_json.state }}"
      payload_on: "OPEN"
      payload_off: "CLOSED"
      device_class: door
```

---

### Phase 5 — Production Hardening (Future)

| Improvement | Detail |
|-------------|--------|
| **Custom PCB** | KiCad design replaces breadboard — vibration-resistant, compact |
| **3D-printed enclosure** | PETG housing with IP44 (splash-proof) rating |
| **Solar power** | 1W panel + LiPo — fully wireless, outdoor-capable |
| **TLS MQTT** | Encrypt broker connection: `umqtt.simple` with SSL context |
| **OTA firmware** | `mpremote` or custom HTTP OTA — update firmware over WiFi |
| **Multi-user notifications** | Register multiple FCM tokens; alert all household members |

---

## Integration Reference

### Node-RED Dashboard

Import `scripts/nodered_flow.json` to get:
- Real-time door status indicator (green/red)
- Open/close event timeline chart
- Daily summary (how many times door opened)
- Remote command buttons

### IFTTT Webhook (example)

Connect Node-RED HTTP output node to IFTTT Webhooks:
- "Door opened between 10 PM – 6 AM → send SMS via Twilio"
- "Door left open 10+ minutes → push notification"
- "Front door opened → log to Google Sheets"
