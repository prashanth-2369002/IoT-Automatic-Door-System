# Hardware Components

## Bill of Materials (BOM)

| # | Component | Model / Spec | Qty | Unit Cost (₹) | Total (₹) | Notes |
|---|-----------|--------------|-----|---------------|-----------|-------|
| 1 | Microcontroller | Raspberry Pi Pico W | 1 | 600 | 600 | RP2040 + CYW43439 WiFi |
| 2 | Magnetic Reed Switch | NC/NO, 10 W, 0.5 A | 1 | 60 | 60 | Includes bar magnet |
| 3 | LED — Green | 5 mm, 2.1 V, 20 mA | 1 | 5 | 5 | Door CLOSED indicator |
| 4 | LED — Red | 5 mm, 2.0 V, 20 mA | 1 | 5 | 5 | Door OPEN indicator |
| 5 | Active Buzzer | 5 V, 85 dB | 1 | 30 | 30 | Audio alert on state change |
| 6 | Resistor 220 Ω | 1/4 W, 5% | 3 | 1 | 3 | Current limiting for LEDs |
| 7 | Micro-USB Cable | 1 m | 1 | 80 | 80 | Power + flashing |
| 8 | USB Power Adapter | 5 V, 1 A | 1 | 150 | 150 | Pico W draws < 150 mA active |
| 9 | Breadboard | 830-tie point | 1 | 80 | 80 | Prototyping |
| 10 | Jumper Wires | M-M / M-F 20 cm | 20 | 2 | 40 | Connections |

**Total estimated BOM cost: ₹1,053 (≈ USD 13)**

---

## Wiring Reference

### Reed Switch → Pico W (GP15)

```
Reed Switch Leg A  →  GP15  (Pin 20)    ← internal pull-up via software
Reed Switch Leg B  →  GND   (Pin 18 or any GND)
Bar Magnet         →  mount on door frame aligned with sensor body
Sensor Body        →  mount on door leaf
```

> **How it works:**  
> The internal pull-up keeps GP15 HIGH when the circuit is open.  
> When the magnet brings the reed contacts together, GP15 is pulled LOW through the reed switch → GND path.  
> `Pin(15, Pin.IN, Pin.PULL_UP).value()` reads:
> - `0` (LOW)  = contacts closed = magnet present = **door CLOSED**
> - `1` (HIGH) = contacts open   = magnet absent  = **door OPEN**

### Green LED → GP13

```
GP13 (Pin 17)  →  220 Ω resistor  →  LED Anode (+)
LED Cathode (−)  →  GND
```

### Red LED → GP14

```
GP14 (Pin 19)  →  220 Ω resistor  →  LED Anode (+)
LED Cathode (−)  →  GND
```

### Active Buzzer → GP12

```
GP12 (Pin 16)  →  Buzzer Positive (+)
GND            →  Buzzer Negative (−)
```

> Active buzzer contains its own oscillator — driving the pin HIGH makes it beep.

---

## Pin Mapping Table

| Pico W GPIO | Physical Pin | Direction | Connected To | Function |
|------------|-------------|-----------|--------------|----------|
| GP12 | 16 | OUT | Buzzer + | Audio alert |
| GP13 | 17 | OUT | Green LED (220 Ω) | Door CLOSED indicator |
| GP14 | 19 | OUT | Red LED (220 Ω) | Door OPEN indicator |
| GP15 | 20 | IN (pull-up) | Reed Switch | Door state detection |
| VBUS | 40 | PWR | USB 5V | System power input |
| GND | 18 | GND | Common ground | — |

---

## Pico W Key Specifications

| Parameter | Value |
|-----------|-------|
| MCU | RP2040 (dual-core Arm Cortex-M0+, 133 MHz) |
| RAM | 264 KB SRAM |
| Flash | 2 MB |
| WiFi | 802.11b/g/n 2.4 GHz (CYW43439) |
| GPIO voltage | 3.3 V logic |
| Operating voltage | 1.8 – 5.5 V (USB 5 V nominal) |
| Typical active current (WiFi) | 80 – 120 mA |
| MicroPython firmware | v1.23+ |
| Cost | ~₹600 / USD 6 |

---

## Reed Switch Specifications

| Parameter | Value |
|-----------|-------|
| Contact type | Normally Open (NO) — closes when magnet present |
| Contact rating | 10 W max |
| Switching voltage | 100 V DC max |
| Switching current | 0.5 A max |
| Actuation distance | 10 – 25 mm (depends on magnet strength) |
| Operating temperature | −40 °C to +70 °C |

---

## Power Budget

| Component | Typical Current |
|-----------|----------------|
| Pico W (WiFi active, transmitting) | 120 mA |
| Pico W (WiFi active, idle) | 80 mA |
| Reed switch (contacts closed) | ~0 mA (passive) |
| Green or Red LED | 10 mA |
| Active buzzer (beeping) | 25 mA |
| **Total (worst case)** | **~155 mA** |

**Recommended supply:** 5 V 1 A USB adapter — provides 5× headroom.

---

## Tools Required

- Micro-USB cable (for power and flashing firmware)
- Computer with [Thonny IDE](https://thonny.org/) or `mpremote` CLI
- Multimeter (optional, for continuity checks)
- Wire stripper / cutters
- Small screwdriver (for attaching sensor to door frame)
- Hot glue or double-sided tape (for mounting)
