# Sensor Workflow — Magnetic Reed Switch

## Reed Switch State Machine

```
                        ┌─────────────────────────────────────┐
                        │            SYSTEM BOOT               │
                        │  WiFi → MQTT subscribe → publish     │
                        │  initial door/status (retained)      │
                        └──────────────────┬──────────────────┘
                                           │
                            ┌──────────────▼──────────────┐
                            │  poll()  every 50 ms         │
                            │  read GP15 value             │
                            └──────┬──────────────┬────────┘
                                   │              │
                               CHANGED         UNCHANGED
                                   │              │
                      ┌────────────▼──┐      [stay in
                      │ wait 100 ms   │       current
                      │ (debounce)    │       state]
                      └────────────┬──┘
                                   │
                      ┌────────────▼────────────┐
                      │  re-read GP15            │
                      │  still different?        │
                      └──────┬──────────┬────────┘
                            YES         NO
                             │          │
                             │    [ignore — noise]
                             ▼
              ┌──────────────────────────────────┐
              │  Determine new state             │
              │  GP15 HIGH → OPEN                │
              │  GP15 LOW  → CLOSED              │
              └──────┬───────────────────────────┘
                     │
          ┌──────────▼──────────────────────────────────┐
          │         Update LEDs + Buzzer                 │
          │  OPEN  : Red ON,  Green OFF, Buzzer 1 beep   │
          │  CLOSED: Green ON, Red OFF,  Buzzer silent   │
          └──────────┬──────────────────────────────────┘
                     │
          ┌──────────▼──────────────────────────────────┐
          │         Publish MQTT                         │
          │  door/event   → {event, uptime_s}            │
          │  door/status  → {state, uptime_s} (retained) │
          └──────────┬──────────────────────────────────┘
                     │
          ┌──────────▼──────────────────────────────────┐
          │     Mobile dashboard receives update         │
          │     (via MQTT subscription or retained msg)  │
          └─────────────────────────────────────────────┘
```

---

## Debounce Explanation

Reed contacts physically bounce when they close or open — the contacts make and break contact several times in rapid succession within the first 1–10 ms. Without debounce, a single door movement would generate dozens of MQTT messages.

**Software debounce approach used:**
1. Detect initial GPIO level change
2. Wait 100 ms (longer than any mechanical bounce)
3. Re-read GPIO — if still changed, accept the new state
4. If reverted to original, discard (it was noise)

This guarantees at most one MQTT event per real door movement.

---

## Timing Characteristics

| Event | Typical Latency |
|-------|----------------|
| Reed switch actuation → GPIO change | < 1 ms |
| Debounce window | 100 ms (fixed) |
| poll() detection | ≤ 50 ms (poll cycle) |
| MQTT publish | 10 – 50 ms (WiFi TX) |
| Mobile app update | 50 – 200 ms (MQTT delivery) |
| **End-to-end: door moves → phone updates** | **< 400 ms** |

---

## Offline Behavior

If the MQTT broker is unreachable (router rebooting, power cut):

1. `notifier.ensure_connected()` returns `False`
2. Event stored in `pending_events` list (in RAM)
3. Main loop retries MQTT every cycle
4. When connection restores: all queued events are flushed in order
5. `door/status` (retained) is republished so dashboard shows correct current state

The reed switch and LED indicators continue working during an outage — only the WiFi push notification is delayed.

---

## MQTT Event Schema

Every door transition publishes to `door/event`:

```json
{
  "event":    "DOOR_OPENED",
  "uptime_s": 1234
}
```

**Event types:**

| Event | Trigger |
|-------|---------|
| `DOOR_OPENED` | Reed switch → OPEN transition (GP15 HIGH) |
| `DOOR_CLOSED` | Reed switch → CLOSED transition (GP15 LOW) |
