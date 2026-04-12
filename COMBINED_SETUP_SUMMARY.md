# Combined Solar Tracker + Battery Monitor - Quick Summary

## 📋 What Changed

### Your Existing Arduino Code
- ✅ **Keeps working exactly as before**
- ✅ Solar tracking unchanged
- ✅ Servo control unchanged
- ✅ Calibration unchanged
- ✅ LDR sensors on A0, A1 unchanged

### What's Added
- ✅ Battery voltage monitoring on A3
- ✅ Current monitoring on A2
- ✅ Serial data output to Raspberry Pi
- ✅ Non-blocking code (doesn't interfere)

---

## 🔌 Pin Usage Summary

| Pin | Original Use | New Use | Status |
|-----|--------------|---------|--------|
| A0 | LDR Sensor 2 | LDR Sensor 2 | ✅ Unchanged |
| A1 | LDR Sensor 1 | LDR Sensor 1 | ✅ Unchanged |
| A2 | Not used | **Current Sensor** | 🆕 NEW |
| A3 | Not used | **Voltage Sensor** | 🆕 NEW |
| Pin 2 | Cal Switch | Cal Switch | ✅ Unchanged |
| Pin 10 | Servo | Servo | ✅ Unchanged |
| 5V | LDRs + Servo | LDRs + Servo + **New Sensors** | ✅ Shared |
| GND | Ground | Ground | ✅ Shared |
| USB | Not used | **To Raspberry Pi** | 🆕 NEW |

---

## 🔧 Hardware Connections

### Don't Touch (Existing)
```
A0  ← LDR Sensor 2
A1  ← LDR Sensor 1
Pin 2 ← Calibration Switch
Pin 10 → Servo Motor
```

### Add These (New)
```
A2  ← Current Sensor OUT
A3  ← Voltage Sensor S
5V  → Both New Sensors VCC
GND → Both New Sensors GND
USB → Raspberry Pi
```

### Battery Connections (New)
```
Voltage Sensor:
  + Input → Battery (+)
  - Input → Battery (-)

Current Sensor:
  IN  → Battery (+)
  OUT → Load (+)
```

---

## 💻 Software Changes

### Arduino Code
**File:** `arduino_combined_tracker_monitor.ino`

**Key Changes:**
1. Added Serial communication (9600 baud)
2. Added voltage reading function on A3
3. Added current reading function on A2
4. Sends data every 1 second (non-blocking)
5. Original tracking code **completely unchanged**

**Configuration:**
```cpp
// Adjust for your current sensor model:
const float ACS_SENSITIVITY = 0.185;  // ACS712-5A
// const float ACS_SENSITIVITY = 0.100;  // ACS712-20A
// const float ACS_SENSITIVITY = 0.066;  // ACS712-30A

// Adjust after calibration:
const float VOLTAGE_RATIO = 5.0;
```

### Raspberry Pi Code
**File:** `app.py` (already updated)

**No changes needed** - already supports reading from Arduino via Serial.

---

## 🚀 Installation Steps

### 1. Upload New Arduino Code (5 minutes)

```bash
1. Open arduino_combined_tracker_monitor.ino in Arduino IDE
2. Adjust ACS_SENSITIVITY for your sensor model
3. Upload to Arduino
4. Open Serial Monitor (9600 baud)
5. Verify you see: ARDUINO_READY, then voltage,current data
```

### 2. Connect New Sensors (10 minutes)

```bash
1. Connect current sensor:
   VCC → Arduino 5V
   GND → Arduino GND
   OUT → Arduino A2

2. Connect voltage sensor:
   VCC → Arduino 5V
   GND → Arduino GND
   S   → Arduino A3

3. Connect to battery:
   Voltage sensor + → Battery +
   Voltage sensor - → Battery -
   Current sensor IN → Battery +
   Current sensor OUT → Load +

4. Connect Arduino USB → Raspberry Pi USB
```

### 3. Test Solar Tracker (2 minutes)

```bash
1. Cover one LDR → servo should move
2. Press calibration switch → should calibrate
3. Verify tracking still works normally
```

### 4. Test Battery Monitor (2 minutes)

```bash
1. Open Serial Monitor (9600 baud)
2. Should see voltage,current every second
3. Compare voltage with multimeter
4. Verify current shows 0A with no load
```

### 5. Start Raspberry Pi Dashboard (2 minutes)

```bash
cd ~/solar-monitor
export HARDWARE_MODE=1
export ARDUINO_PORT=/dev/ttyACM0
python3 app.py
```

Access: http://raspberrypi.local:5000

---

## 📊 What You'll See

### Serial Monitor (Arduino)
```
ARDUINO_READY
12.450,2.340
12.448,2.335
12.451,2.342
...
```

### Dashboard (Raspberry Pi)
```
┌─────────────────────────────────────────┐
│  Voltage: 12.45 V                       │
│  Current: 2.34 A                        │
│  Power: 29.1 W                          │
│  Battery: 81.2%                         │
│  [Live Charts]                          │
└─────────────────────────────────────────┘
```

### Solar Tracker
```
- Continues to track sun
- Servo moves based on LDR readings
- Calibration works as before
- No interference from monitoring
```

---

## 🔍 How It Works

### Parallel Operation

```
┌─────────────────────────────────────────────┐
│           ARDUINO MAIN LOOP                 │
│                                             │
│  ┌───────────────────────────────────────┐ │
│  │  SOLAR TRACKER (Original)             │ │
│  │  - Read LDR sensors (A0, A1)          │ │
│  │  - Calculate error                    │ │
│  │  - Move servo                         │ │
│  │  - Handle calibration                 │ │
│  │  - Runs continuously                  │ │
│  └───────────────────────────────────────┘ │
│                                             │
│  ┌───────────────────────────────────────┐ │
│  │  BATTERY MONITOR (New)                │ │
│  │  - Check if 1 second passed           │ │
│  │  - If yes:                            │ │
│  │    - Read voltage (A3)                │ │
│  │    - Read current (A2)                │ │
│  │    - Send via Serial                  │ │
│  │  - Non-blocking (uses millis())       │ │
│  └───────────────────────────────────────┘ │
│                                             │
└─────────────────────────────────────────────┘
```

**Key Point:** Battery monitoring uses `millis()` for timing, so it doesn't add any `delay()` that would slow down the solar tracker.

---

## ⚠️ Important Notes

### What NOT to Do
- ❌ Don't disconnect existing LDR sensors
- ❌ Don't change A0, A1 connections
- ❌ Don't modify servo connection
- ❌ Don't remove calibration switch
- ❌ Don't change existing delays in tracker code

### What TO Do
- ✅ Use A2 and A3 for new sensors (they were unused)
- ✅ Share 5V and GND with existing components
- ✅ Connect USB to Raspberry Pi
- ✅ Test tracker first, then monitor
- ✅ Calibrate new sensors for accuracy

---

## 🔧 Calibration Quick Reference

### Current Sensor
```cpp
// 1. Identify your model (5A, 20A, or 30A)
// 2. Update sensitivity:
const float ACS_SENSITIVITY = 0.185;  // Change this

// 3. Zero calibration (no load):
const float ACS_ZERO_CURRENT = 2.5;   // Adjust if needed
```

### Voltage Sensor
```cpp
// 1. Measure with multimeter: 12.45V
// 2. Read Arduino: 11.80V
// 3. Calculate: 12.45 / 11.80 = 1.055
// 4. Update:
const float VOLTAGE_RATIO = 5.0 * 1.055;  // = 5.275
```

---

## 🐛 Troubleshooting

| Problem | Solution |
|---------|----------|
| Tracker stopped working | Check A0, A1, Pin 2, Pin 10 connections |
| Servo not moving | Verify existing code unchanged |
| No battery data | Check A2, A3 connections |
| Wrong voltage | Calibrate VOLTAGE_RATIO |
| Wrong current | Check ACS_SENSITIVITY |
| Serial shows garbage | Check baud rate (9600) |
| Raspberry Pi can't read | Check USB connection, port |

---

## 📁 Files You Need

| File | Purpose |
|------|---------|
| `arduino_combined_tracker_monitor.ino` | Upload to Arduino |
| `app.py` | Run on Raspberry Pi |
| `index.html` | Dashboard (auto-served) |
| `COMBINED_WIRING.md` | Detailed wiring guide |
| `CALIBRATION_GUIDE.md` | Sensor calibration |

---

## ✅ Success Checklist

### Arduino
- [ ] New code uploaded successfully
- [ ] Serial Monitor shows ARDUINO_READY
- [ ] Voltage and current data appears every second
- [ ] Solar tracker still moves servo
- [ ] Calibration switch still works

### Sensors
- [ ] Current sensor on A2
- [ ] Voltage sensor on A3
- [ ] Both sensors powered (5V, GND)
- [ ] Voltage sensor connected to battery
- [ ] Current sensor in series with load

### Raspberry Pi
- [ ] Arduino connected via USB
- [ ] Can read serial data: `cat /dev/ttyACM0`
- [ ] Dashboard runs: `python3 app.py`
- [ ] Can access: http://raspberrypi.local:5000
- [ ] Real-time data updates

### System
- [ ] Solar tracker works normally
- [ ] Battery monitor shows data
- [ ] No interference between systems
- [ ] Readings are accurate (±10%)
- [ ] System stable for 10+ minutes

---

## 🎯 Quick Commands

### Test Arduino
```bash
# Open Serial Monitor in Arduino IDE
# Set baud rate: 9600
# Should see: ARDUINO_READY, then voltage,current
```

### Test Raspberry Pi
```bash
# Check Arduino is detected
ls -l /dev/ttyACM0

# Read serial data
cat /dev/ttyACM0

# Run dashboard
cd ~/solar-monitor
HARDWARE_MODE=1 ARDUINO_PORT=/dev/ttyACM0 python3 app.py
```

### Access Dashboard
```
http://localhost:5000           (on Pi)
http://raspberrypi.local:5000   (from network)
http://192.168.1.xxx:5000       (using IP)
```

---

## 💡 Pro Tips

1. **Use a breadboard** to organize connections
2. **Label wires** with tape (A2, A3, etc.)
3. **Test incrementally** (tracker → sensors → Pi)
4. **Keep original code backup** (just in case)
5. **Document your calibration values**
6. **Take photos** of your wiring for reference

---

## 🎉 You're Done!

Your Arduino now:
- ✅ Tracks the sun (original function)
- ✅ Monitors battery voltage
- ✅ Monitors current flow
- ✅ Sends data to Raspberry Pi
- ✅ Powers a beautiful web dashboard

**All without changing the original solar tracking behavior!**

---

**For detailed instructions, see:**
- COMBINED_WIRING.md
- CALIBRATION_GUIDE.md
- HARDWARE_SETUP.md

**Happy tracking and monitoring!** ☀️🔋⚡
