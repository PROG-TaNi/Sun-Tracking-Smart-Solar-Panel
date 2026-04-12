# Combined Solar Tracker + Battery Monitor - Wiring Guide

This guide shows how to add battery monitoring to your existing solar tracker without changing its behavior.

---

## 📋 What's Different

Your existing Arduino already has:
- **A0** - LDR sensor 2 (solar tracker)
- **A1** - LDR sensor 1 (solar tracker)
- **Pin 2** - Calibration switch
- **Pin 10** - Servo motor

We're adding:
- **A2** - Current sensor (NEW)
- **A3** - Voltage sensor (NEW)
- **USB** - Serial communication to Raspberry Pi

---

## 🔌 Complete Pin Assignment

| Pin | Function | Connected To |
|-----|----------|--------------|
| A0 | Analog Input | LDR Sensor 2 (existing) |
| A1 | Analog Input | LDR Sensor 1 (existing) |
| **A2** | **Analog Input** | **Current Sensor OUT (NEW)** |
| **A3** | **Analog Input** | **Voltage Sensor S (NEW)** |
| Pin 2 | Digital Input | Calibration Switch (existing) |
| Pin 10 | PWM Output | Servo Motor (existing) |
| 5V | Power Output | LDRs + Servo + **New Sensors** |
| GND | Ground | All components |
| USB | Serial + Power | Raspberry Pi |

---

## 🔧 Wiring Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                        ARDUINO UNO                               │
│                                                                  │
│  EXISTING CONNECTIONS (Don't Change):                           │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │  A0  ◀─── LDR Sensor 2                                     │ │
│  │  A1  ◀─── LDR Sensor 1                                     │ │
│  │  Pin 2  ◀─── Calibration Switch                            │ │
│  │  Pin 10 ───▶ Servo Motor                                   │ │
│  └────────────────────────────────────────────────────────────┘ │
│                                                                  │
│  NEW CONNECTIONS (Add These):                                   │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │  A2  ◀─── Current Sensor (ACS712) OUT                      │ │
│  │  A3  ◀─── Voltage Sensor S                                 │ │
│  │  5V  ───▶ Both New Sensors VCC                             │ │
│  │  GND ───▶ Both New Sensors GND                             │ │
│  │  USB ───▶ Raspberry Pi (for data transmission)             │ │
│  └────────────────────────────────────────────────────────────┘ │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🔌 Step-by-Step Wiring

### Step 1: Current Sensor (ACS712)

```
ACS712 Module          Arduino UNO
─────────────────      ────────────
VCC (5V)          ───▶ 5V (share with existing components)
GND               ───▶ GND (share with existing components)
OUT (Analog)      ───▶ A2 (NEW connection)
```

**Current Path (Battery Circuit):**
```
Battery (+) ───▶ ACS712 IN ───▶ ACS712 OUT ───▶ Load (+)
```

### Step 2: Voltage Sensor

```
Voltage Sensor         Arduino UNO
──────────────────     ────────────
VCC               ───▶ 5V (share with existing components)
GND               ───▶ GND (share with existing components)
S (Signal/OUT)    ───▶ A3 (NEW connection)
```

**Voltage Measurement:**
```
Voltage Sensor         Battery
──────────────────     ────────
+ (Input)         ───▶ Battery Positive (+)
- (Input)         ───▶ Battery Negative (-)
```

### Step 3: USB to Raspberry Pi

```
Arduino USB Port ───▶ Raspberry Pi USB Port
```

This provides:
- Power to Arduino (from Raspberry Pi)
- Serial communication (9600 baud)
- Data transmission (voltage, current)

---

## 📊 Complete System Diagram

```
                    ┌─────────────┐
                    │   BATTERY   │
                    │     12V     │
                    └──┬───────┬──┘
                       │       │
                       │ +     │ -
                       │       │
        ┌──────────────┤       └──────────────┐
        │              │                      │
        │              │                      │
┌───────▼──────┐       │              ┌───────▼──────┐
│   Voltage    │       │              │   Current    │
│   Sensor     │       │              │   Sensor     │
│              │       │              │   ACS712     │
│  + Input ◀───┘       │              │              │
│  - Input ◀───────────┘              │  IN  ◀───────┘
│              │                      │  OUT ────────┐
│  VCC ────────┼──────────────────────┼─ VCC         │
│  GND ────────┼──────────────────────┼─ GND         │
│  S   ────────┼──────┐               │  OUT ────┐   │
└──────────────┘      │               └──────────┼───┘
                      │                          │
                      │                          │
                ┌─────▼──────────────────────────▼─────┐
                │         ARDUINO UNO                  │
                │                                      │
                │  EXISTING:                           │
                │  A0 ◀─ LDR Sensor 2                  │
                │  A1 ◀─ LDR Sensor 1                  │
                │  Pin 2 ◀─ Cal Switch                 │
                │  Pin 10 ─▶ Servo                     │
                │                                      │
                │  NEW:                                │
                │  A2 ◀─ Current Sensor                │
                │  A3 ◀─ Voltage Sensor                │
                │                                      │
                │  USB ─────────────────────┐          │
                └───────────────────────────┼──────────┘
                                            │
                                            │ USB Cable
                                            │
                ┌───────────────────────────▼──────────┐
                │       RASPBERRY PI                   │
                │                                      │
                │  USB ◀─ Arduino Data                 │
                │  I2C ─▶ Grove LCD (optional)         │
                │  WiFi ─▶ Dashboard                   │
                │                                      │
                └──────────────────────────────────────┘
                                │
                                │ HTTP (Port 5000)
                                │
                ┌───────────────▼──────────────────────┐
                │   WEB BROWSER DASHBOARD              │
                │   http://raspberrypi:5000            │
                │                                      │
                │  Shows: Voltage, Current, Power      │
                │         Battery %, Energy, Charts    │
                └──────────────────────────────────────┘
```

---

## ⚙️ Power Distribution

```
Wall Adapter (5V 2.5A)
        │
        ▼
Raspberry Pi
        │
        │ USB (5V 500mA)
        ▼
Arduino UNO
        │
        ├─── Existing: LDR sensors, Servo
        │
        └─── NEW: Voltage sensor, Current sensor
```

**Note:** The new sensors draw very little power (~10mA each), so they won't affect your existing solar tracker.

---

## 🔍 What Doesn't Change

Your existing solar tracker continues to work exactly as before:
- ✅ LDR sensors on A0 and A1 still work
- ✅ Servo motor on Pin 10 still works
- ✅ Calibration switch on Pin 2 still works
- ✅ EEPROM calibration still works
- ✅ Tracking algorithm unchanged
- ✅ All timing and delays unchanged

---

## 🆕 What's Added

New functionality runs in parallel:
- ✅ Reads voltage from A3 every second
- ✅ Reads current from A2 every second
- ✅ Sends data to Raspberry Pi via Serial
- ✅ Non-blocking (doesn't interfere with servo)
- ✅ Uses `millis()` for timing (no extra delays)

---

## 📝 Installation Steps

### 1. Upload New Code

1. Open `arduino_combined_tracker_monitor.ino` in Arduino IDE
2. **Important:** Adjust these values for your sensors:
   ```cpp
   // For ACS712-5A:
   const float ACS_SENSITIVITY = 0.185;
   
   // For ACS712-20A:
   // const float ACS_SENSITIVITY = 0.100;
   
   // For ACS712-30A:
   // const float ACS_SENSITIVITY = 0.066;
   
   // Voltage ratio (calibrate later):
   const float VOLTAGE_RATIO = 5.0;
   ```
3. Upload to Arduino
4. Open Serial Monitor (9600 baud)
5. You should see:
   - `ARDUINO_READY`
   - Then: `12.45,2.34` (voltage,current) every second

### 2. Connect New Sensors

**Without disconnecting existing wires:**

1. Connect current sensor:
   - VCC → Arduino 5V (use breadboard if needed)
   - GND → Arduino GND (use breadboard if needed)
   - OUT → Arduino A2

2. Connect voltage sensor:
   - VCC → Arduino 5V (share with current sensor)
   - GND → Arduino GND (share with current sensor)
   - S → Arduino A3

3. Connect sensors to battery:
   - Voltage sensor + → Battery +
   - Voltage sensor - → Battery -
   - Current sensor IN → Battery +
   - Current sensor OUT → Load +

### 3. Test Everything

1. **Test Solar Tracker:**
   - Cover one LDR → servo should move
   - Press calibration switch → should calibrate
   - Everything should work as before

2. **Test Battery Monitor:**
   - Open Serial Monitor
   - Should see voltage and current readings
   - Compare voltage with multimeter

3. **Test Raspberry Pi:**
   - Connect Arduino USB to Raspberry Pi
   - Run: `cat /dev/ttyACM0`
   - Should see voltage,current data

---

## 🔧 Calibration

### Current Sensor

1. **Identify your ACS712 model** (5A, 20A, or 30A)
2. **Update sensitivity** in code:
   ```cpp
   const float ACS_SENSITIVITY = 0.185;  // Change based on model
   ```
3. **Zero calibration:**
   - Disconnect all loads (no current)
   - Measure voltage on A2 (should be ~2.5V)
   - Update if different:
   ```cpp
   const float ACS_ZERO_CURRENT = 2.5;  // Change to your reading
   ```

### Voltage Sensor

1. **Measure actual voltage** with multimeter
2. **Compare with Arduino reading** in Serial Monitor
3. **Calculate correction:**
   ```
   Correction = Actual Voltage / Arduino Reading
   ```
4. **Update code:**
   ```cpp
   const float VOLTAGE_RATIO = 5.0 * Correction;
   ```

See **CALIBRATION_GUIDE.md** for detailed instructions.

---

## 🐛 Troubleshooting

### Solar Tracker Not Working
- Check that you didn't disconnect existing wires
- Verify LDRs still on A0 and A1
- Check servo still on Pin 10
- Calibration switch still on Pin 2

### No Battery Data
- Check new sensors connected to A2 and A3
- Verify Serial Monitor shows data
- Check sensor power (5V and GND)
- Verify USB cable to Raspberry Pi

### Wrong Readings
- Calibrate sensors (see above)
- Check sensor connections
- Verify battery voltage with multimeter
- Check current sensor polarity (IN → OUT)

---

## 📊 Serial Data Format

The Arduino sends data every second in CSV format:

```
ARDUINO_READY
12.450,2.340
12.448,2.335
12.451,2.342
...
```

Format: `voltage,current\n`
- Voltage: 3 decimal places (V)
- Current: 3 decimal places (A)
- Separator: comma
- Line ending: newline

---

## 🚀 Raspberry Pi Setup

Once Arduino is working, set up Raspberry Pi:

```bash
# Install dependencies
pip3 install flask flask-cors pyserial

# Run dashboard
cd ~/solar-monitor
export HARDWARE_MODE=1
export ARDUINO_PORT=/dev/ttyACM0
python3 app.py
```

Access dashboard: http://raspberrypi.local:5000

---

## ✅ Final Checklist

Before powering on:
- [ ] Existing solar tracker wires unchanged
- [ ] New sensors connected to A2 and A3
- [ ] Sensors powered from 5V and GND
- [ ] Voltage sensor connected to battery
- [ ] Current sensor in series with load
- [ ] USB cable to Raspberry Pi
- [ ] Code uploaded to Arduino

After powering on:
- [ ] Solar tracker still works (servo moves)
- [ ] Calibration switch still works
- [ ] Serial Monitor shows voltage,current data
- [ ] Readings update every second
- [ ] No interference between tracker and monitor

---

## 💡 Tips

1. **Use a breadboard** to share 5V and GND between multiple sensors
2. **Label your wires** to avoid confusion
3. **Test one thing at a time** (tracker first, then monitor)
4. **Keep sensor wires short** to reduce noise
5. **Secure all connections** to prevent intermittent issues

---

**Your solar tracker now monitors battery health while continuing to track the sun!** ☀️🔋⚡
