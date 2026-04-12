# Solar Battery Monitor - Hardware Setup Guide

Complete wiring and setup instructions for the real sensor system with Arduino UNO and Raspberry Pi.

---

## 📋 Table of Contents

1. [Components Required](#components-required)
2. [System Architecture](#system-architecture)
3. [Arduino Connections](#arduino-connections)
4. [Raspberry Pi Connections](#raspberry-pi-connections)
5. [Battery & Sensor Connections](#battery--sensor-connections)
6. [Software Installation](#software-installation)
7. [Calibration](#calibration)
8. [Troubleshooting](#troubleshooting)

---

## 🛠️ Components Required

### Main Components
- **Arduino UNO** (or compatible board)
- **Raspberry Pi** (any model with USB port, tested on Pi 3/4)
- **Hall Effect Current Sensor** - ACS712 (5A, 20A, or 30A model)
- **Voltage Sensor Module** - 0-25V voltage divider module
- **Grove LCD RGB Backlight** (optional, for local display)
- **Battery** - 12V lead-acid, LiFePO4, or Li-ion pack
- **USB Cable** - Type A to Type B (Arduino to Raspberry Pi)

### Additional Items
- Jumper wires (male-to-male, male-to-female)
- Breadboard (optional, for prototyping)
- Power supply for Raspberry Pi
- MicroSD card with Raspberry Pi OS

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        BATTERY SYSTEM                        │
│  ┌──────────┐         ┌──────────┐         ┌──────────┐    │
│  │  Solar   │────────▶│ Battery  │────────▶│   Load   │    │
│  │  Panel   │         │  12V     │         │ (Device) │    │
│  └──────────┘         └────┬─────┘         └──────────┘    │
│                            │                                 │
│                    ┌───────┴────────┐                       │
│                    │                │                       │
└────────────────────┼────────────────┼───────────────────────┘
                     │                │
              ┌──────▼──────┐  ┌─────▼──────┐
              │   Voltage   │  │  Current   │
              │   Sensor    │  │  Sensor    │
              │  (0-25V)    │  │  (ACS712)  │
              └──────┬──────┘  └─────┬──────┘
                     │                │
                     │  Analog Out    │  Analog Out
                     │                │
              ┌──────▼────────────────▼──────┐
              │      ARDUINO UNO             │
              │  ┌────────────────────────┐  │
              │  │  A0: Current Sensor    │  │
              │  │  A1: Voltage Sensor    │  │
              │  │  5V: Sensor Power      │  │
              │  │  GND: Common Ground    │  │
              │  └────────────────────────┘  │
              └──────────────┬───────────────┘
                             │ USB Serial
                             │ (9600 baud)
              ┌──────────────▼───────────────┐
              │     RASPBERRY PI             │
              │  ┌────────────────────────┐  │
              │  │  USB: Arduino Data     │  │
              │  │  I2C: Grove LCD (opt)  │  │
              │  │  WiFi: Dashboard       │  │
              │  └────────────────────────┘  │
              └──────────────────────────────┘
                             │
                             │ HTTP (Port 5000)
                             │
              ┌──────────────▼───────────────┐
              │   WEB BROWSER DASHBOARD      │
              │   http://raspberrypi:5000    │
              └──────────────────────────────┘
```

---

## 🔌 Arduino Connections

### Current Sensor (ACS712)

The ACS712 Hall Effect sensor measures current flowing through it.

```
ACS712 Module          Arduino UNO
─────────────────      ────────────
VCC (5V)          ───▶ 5V
GND               ───▶ GND
OUT (Analog)      ───▶ A0
```

**Important Notes:**
- The ACS712 must be connected **in series** with the battery circuit
- Current flows through the sensor: Battery → ACS712 → Load
- Choose the right model based on your expected current:
  - ACS712-5A: Up to 5A (sensitivity: 185 mV/A)
  - ACS712-20A: Up to 20A (sensitivity: 100 mV/A)
  - ACS712-30A: Up to 30A (sensitivity: 66 mV/A)

### Voltage Sensor Module

The voltage sensor uses a voltage divider to safely measure battery voltage.

```
Voltage Sensor         Arduino UNO
──────────────────     ────────────
VCC               ───▶ 5V
GND               ───▶ GND
S (Signal/OUT)    ───▶ A1
```

**Voltage Sensor to Battery:**
```
Voltage Sensor         Battery
──────────────────     ────────
+ (Input)         ───▶ Battery Positive (+)
- (Input)         ───▶ Battery Negative (-)
```

**Important Notes:**
- Most modules support 0-25V input range
- The module outputs 0-5V to Arduino (safe for ADC)
- Typical voltage divider ratio: 5:1
- **DO NOT** connect battery directly to Arduino analog pins!

### Complete Arduino Wiring Diagram

```
                    ┌─────────────────────┐
                    │    ARDUINO UNO      │
                    │                     │
    Current Sensor  │  A0 ◀───────────────┼─── ACS712 OUT
    Voltage Sensor  │  A1 ◀───────────────┼─── Voltage Module S
                    │                     │
    Sensor Power    │  5V ────────────────┼─── Both Sensors VCC
    Common Ground   │  GND ───────────────┼─── Both Sensors GND
                    │                     │
    To Raspberry Pi │  USB ───────────────┼─── USB Cable
                    │                     │
                    └─────────────────────┘
```

---

## 🥧 Raspberry Pi Connections

### USB Connection to Arduino

```
Raspberry Pi           Arduino UNO
────────────────       ────────────
USB Port (any)    ───▶ USB Type B Port
```

The Arduino will appear as `/dev/ttyUSB0` or `/dev/ttyACM0` on the Raspberry Pi.

### Grove LCD RGB Backlight (Optional)

If you want a local display on the Raspberry Pi:

```
Grove LCD              Raspberry Pi (40-pin header)
─────────────────      ────────────────────────────
VCC (Red)         ───▶ Pin 1  (3.3V)
GND (Black)       ───▶ Pin 6  (GND)
SDA (White)       ───▶ Pin 3  (GPIO2 / SDA)
SCL (Yellow)      ───▶ Pin 5  (GPIO3 / SCL)
```

**Enable I2C on Raspberry Pi:**
```bash
sudo raspi-config
# Navigate to: Interface Options → I2C → Yes
sudo reboot
```

**Verify I2C devices:**
```bash
i2cdetect -y 1
```
You should see:
- `0x3e` - LCD text display
- `0x62` or `0x30` - RGB backlight controller

---

## 🔋 Battery & Sensor Connections

### Complete System Wiring

```
┌──────────────────────────────────────────────────────────────┐
│                    BATTERY CIRCUIT                            │
│                                                               │
│   ┌─────────┐                                                │
│   │  Solar  │                                                │
│   │  Panel  │                                                │
│   └────┬────┘                                                │
│        │                                                      │
│        │ +                                                    │
│   ┌────▼─────────────────────────────────┐                  │
│   │         Battery (12V)                 │                  │
│   │  ┌─────────────────────────────────┐ │                  │
│   │  │  + Terminal    - Terminal       │ │                  │
│   │  └──┬──────────────────┬───────────┘ │                  │
│   └─────┼──────────────────┼─────────────┘                  │
│         │                  │                                  │
│         │ +                │ -                                │
│         │                  │                                  │
│    ┌────▼────┐        ┌───▼────┐                            │
│    │ Voltage │        │        │                             │
│    │ Sensor  │        │        │                             │
│    │ + Input │        │        │                             │
│    └────┬────┘        │        │                             │
│         │             │        │                             │
│         │ (to Arduino)│        │                             │
│         │             │        │                             │
│    ┌────▼─────────────▼────────▼─────┐                      │
│    │      ACS712 Current Sensor      │                      │
│    │  IN ──────────────────────▶ OUT │                      │
│    └─────────────────┬───────────────┘                      │
│                      │                                       │
│                      │ (to Arduino)                          │
│                      │                                       │
│                 ┌────▼────┐                                  │
│                 │  Load   │                                  │
│                 │ Device  │                                  │
│                 └─────────┘                                  │
│                                                               │
└───────────────────────────────────────────────────────────────┘
```

### Step-by-Step Connection

1. **Voltage Sensor to Battery:**
   - Connect voltage sensor `+` input to battery positive terminal
   - Connect voltage sensor `-` input to battery negative terminal

2. **Current Sensor in Series:**
   - Disconnect the positive wire going to your load
   - Connect battery positive to ACS712 `IN` terminal
   - Connect ACS712 `OUT` terminal to load positive
   - Current now flows: Battery(+) → ACS712 → Load → Battery(-)

3. **Sensors to Arduino:**
   - Connect both sensor VCC pins to Arduino 5V
   - Connect both sensor GND pins to Arduino GND
   - Connect voltage sensor signal to Arduino A1
   - Connect current sensor signal to Arduino A0

4. **Arduino to Raspberry Pi:**
   - Connect USB cable from Arduino to any Raspberry Pi USB port

5. **Power Everything:**
   - Arduino gets power from Raspberry Pi via USB
   - Raspberry Pi needs its own power supply
   - Sensors get power from Arduino 5V pin

---

## 💻 Software Installation

### 1. Arduino Setup

**Install Arduino IDE:**
- Download from: https://www.arduino.cc/en/software
- Install on your computer (Windows/Mac/Linux)

**Upload the Code:**
1. Open `arduino_sensor_reader.ino` in Arduino IDE
2. Connect Arduino to your computer via USB
3. Select board: Tools → Board → Arduino UNO
4. Select port: Tools → Port → (your Arduino port)
5. Click Upload button (→)

**Verify Operation:**
1. Open Serial Monitor: Tools → Serial Monitor
2. Set baud rate to 9600
3. You should see: `ARDUINO_READY`
4. Then continuous data: `12.45,2.34` (voltage,current)

### 2. Raspberry Pi Setup

**Install Required Packages:**
```bash
# Update system
sudo apt update
sudo apt upgrade -y

# Install Python dependencies
pip3 install flask flask-cors pyserial

# Optional: For Grove LCD
pip3 install smbus2
# OR
sudo apt install python3-smbus
```

**Enable I2C (if using Grove LCD):**
```bash
sudo raspi-config
# Interface Options → I2C → Yes
sudo reboot
```

**Find Arduino Serial Port:**
```bash
# List USB devices
ls -l /dev/ttyUSB* /dev/ttyACM*

# Common ports:
# /dev/ttyUSB0  - USB-to-Serial adapter
# /dev/ttyACM0  - Arduino UNO
```

**Configure Serial Port:**
```bash
# Set environment variable (temporary)
export ARDUINO_PORT=/dev/ttyACM0
export HARDWARE_MODE=1

# Or add to ~/.bashrc for permanent:
echo 'export ARDUINO_PORT=/dev/ttyACM0' >> ~/.bashrc
echo 'export HARDWARE_MODE=1' >> ~/.bashrc
source ~/.bashrc
```

**Run the Dashboard:**
```bash
# Navigate to project directory
cd /path/to/your/project

# Run the Flask app
python3 app.py
```

**Access Dashboard:**
- On Raspberry Pi: http://localhost:5000
- From other devices: http://raspberrypi.local:5000
- Or use IP: http://192.168.1.xxx:5000

### 3. Auto-Start on Boot (Optional)

Create a systemd service:

```bash
sudo nano /etc/systemd/system/solar-monitor.service
```

Add this content:
```ini
[Unit]
Description=Solar Battery Monitor Dashboard
After=network.target

[Service]
Type=simple
User=pi
WorkingDirectory=/home/pi/solar-monitor
Environment="ARDUINO_PORT=/dev/ttyACM0"
Environment="HARDWARE_MODE=1"
Environment="SOLAR_LAT=28.61"
Environment="SOLAR_LON=77.21"
ExecStart=/usr/bin/python3 /home/pi/solar-monitor/app.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl daemon-reload
sudo systemctl enable solar-monitor.service
sudo systemctl start solar-monitor.service

# Check status
sudo systemctl status solar-monitor.service
```

---

## 🎯 Calibration

### Current Sensor Calibration

1. **Identify Your ACS712 Model:**
   - Look for marking on the chip: ACS712-05B (5A), -20A, or -30A

2. **Update Arduino Code:**
   Edit `arduino_sensor_reader.ino`:
   ```cpp
   // For ACS712-5A:
   const float ACS_SENSITIVITY = 0.185;
   
   // For ACS712-20A:
   const float ACS_SENSITIVITY = 0.100;
   
   // For ACS712-30A:
   const float ACS_SENSITIVITY = 0.066;
   ```

3. **Zero Current Calibration:**
   - Disconnect all loads (no current flowing)
   - Read the voltage on A0 using Serial Monitor
   - Should be around 2.5V
   - If different, update:
   ```cpp
   const float ACS_ZERO_CURRENT = 2.5;  // Change to your reading
   ```

### Voltage Sensor Calibration

1. **Measure Actual Battery Voltage:**
   - Use a multimeter to measure battery voltage
   - Example: 12.45V

2. **Read Arduino Value:**
   - Check Serial Monitor for voltage reading
   - Example: 11.80V

3. **Calculate Correction Factor:**
   ```
   Correction = Actual / Measured
   Correction = 12.45 / 11.80 = 1.055
   ```

4. **Update Arduino Code:**
   ```cpp
   const float VOLTAGE_RATIO = 5.0 * 1.055;  // Apply correction
   ```

5. **Re-upload and Verify:**
   - Upload updated code
   - Check that readings match multimeter

---

## 🔧 Troubleshooting

### Arduino Issues

**Problem: No data in Serial Monitor**
- Check USB connection
- Verify correct COM port selected
- Check baud rate is 9600
- Press Arduino reset button

**Problem: Incorrect current readings**
- Verify ACS712 model and sensitivity setting
- Check current sensor is in series with load
- Ensure proper polarity (current flows IN → OUT)
- Calibrate zero current offset

**Problem: Incorrect voltage readings**
- Check voltage sensor connections to battery
- Verify voltage divider ratio (usually 5:1)
- Calibrate using multimeter
- Ensure battery voltage is within sensor range (0-25V)

### Raspberry Pi Issues

**Problem: Cannot find Arduino**
```bash
# Check if Arduino is detected
lsusb
# Should show: "Arduino" or "USB Serial"

# Check serial ports
ls -l /dev/ttyUSB* /dev/ttyACM*

# Check permissions
sudo usermod -a -G dialout pi
# Logout and login again
```

**Problem: Permission denied on serial port**
```bash
sudo chmod 666 /dev/ttyACM0
# Or permanently:
sudo usermod -a -G dialout $USER
```

**Problem: Dashboard shows "SIMULATION MODE"**
- Check HARDWARE_MODE environment variable:
  ```bash
  echo $HARDWARE_MODE
  # Should output: 1
  ```
- Set it if not set:
  ```bash
  export HARDWARE_MODE=1
  ```

**Problem: Grove LCD not working**
```bash
# Check I2C is enabled
sudo raspi-config
# Interface Options → I2C → Yes

# Check I2C devices
i2cdetect -y 1
# Should show 0x3e and 0x62 or 0x30

# If wrong RGB address, set environment variable:
export GROVE_RGB_ADDR=0x30
```

### Sensor Issues

**Problem: Readings are noisy/jumping**
- Add capacitors across sensor outputs (0.1µF)
- Increase NUM_SAMPLES in Arduino code
- Use shielded cables for sensor connections
- Keep sensor wires away from power cables

**Problem: Current always shows zero**
- Check ACS712 is in series with load
- Verify load is actually drawing current
- Check sensor polarity (IN → OUT)
- Test sensor with multimeter on output pin

**Problem: Voltage reading is always 5V or 0V**
- Check voltage sensor input connections
- Verify battery voltage is present
- Test sensor module separately
- Check for damaged voltage divider resistors

### Network Issues

**Problem: Cannot access dashboard from other devices**
```bash
# Check Raspberry Pi IP address
hostname -I

# Check Flask is binding to 0.0.0.0
# In app.py, verify:
# app.run(host="0.0.0.0", port=5000)

# Check firewall (if enabled)
sudo ufw allow 5000
```

---

## 📊 Configuration Options

### Environment Variables

Set these before running `app.py`:

```bash
# Hardware mode (1=real sensors, 0=simulation)
export HARDWARE_MODE=1

# Arduino serial port
export ARDUINO_PORT=/dev/ttyACM0

# Arduino baud rate (must match Arduino code)
export ARDUINO_BAUD=9600

# Your location for sun tracking
export SOLAR_LAT=28.61
export SOLAR_LON=77.21

# Disable Grove LCD if not using
export DISABLE_GROVE_LCD=1

# Grove LCD RGB address (if V5 board)
export GROVE_RGB_ADDR=0x30
```

### Battery Configuration

Edit `app.py` to match your battery:

```python
BATTERY_CAPACITY_WH   = 100.0   # Your battery capacity in Wh
BATTERY_FULL_V        = 12.6    # Fully charged voltage
BATTERY_EMPTY_V       = 11.0    # Cutoff voltage
```

**Common Battery Voltages:**
- 12V Lead-Acid: Full=12.6V, Empty=11.0V
- 12V LiFePO4: Full=13.6V, Empty=10.0V
- 3S Li-ion: Full=12.6V, Empty=9.0V

---

## 🎉 Testing the Complete System

### Step-by-Step Test

1. **Test Arduino Alone:**
   ```
   - Upload code to Arduino
   - Open Serial Monitor
   - Verify voltage and current readings
   - Compare with multimeter
   ```

2. **Test Raspberry Pi Connection:**
   ```bash
   # Check Arduino is detected
   ls -l /dev/ttyACM0
   
   # Read serial data manually
   cat /dev/ttyACM0
   # Should show: voltage,current lines
   ```

3. **Test Dashboard:**
   ```bash
   # Run with hardware mode
   export HARDWARE_MODE=1
   export ARDUINO_PORT=/dev/ttyACM0
   python3 app.py
   
   # Open browser to http://raspberrypi.local:5000
   # Verify real-time data updates
   ```

4. **Test Under Load:**
   ```
   - Connect a known load to battery
   - Verify current reading matches expected value
   - Check power calculation (V × A = W)
   - Monitor battery percentage changes
   ```

---

## 📝 Quick Reference

### Pin Summary

| Component | Pin | Connects To |
|-----------|-----|-------------|
| ACS712 VCC | 5V | Arduino 5V |
| ACS712 GND | GND | Arduino GND |
| ACS712 OUT | Analog | Arduino A0 |
| Voltage Sensor VCC | 5V | Arduino 5V |
| Voltage Sensor GND | GND | Arduino GND |
| Voltage Sensor S | Analog | Arduino A1 |
| Arduino USB | USB-B | Raspberry Pi USB |
| Grove LCD VCC | 3.3V | Pi Pin 1 |
| Grove LCD GND | GND | Pi Pin 6 |
| Grove LCD SDA | I2C | Pi Pin 3 |
| Grove LCD SCL | I2C | Pi Pin 5 |

### Command Cheat Sheet

```bash
# Find Arduino port
ls -l /dev/tty*

# Test serial connection
cat /dev/ttyACM0

# Check I2C devices
i2cdetect -y 1

# Run dashboard
export HARDWARE_MODE=1
python3 app.py

# View logs
sudo journalctl -u solar-monitor.service -f

# Restart service
sudo systemctl restart solar-monitor.service
```

---

## 🆘 Support

If you encounter issues:

1. Check all physical connections
2. Verify voltages with multimeter
3. Test Arduino separately first
4. Check serial communication
5. Review error messages in terminal
6. Ensure all software dependencies installed

---

**Happy Monitoring! ☀️🔋⚡**
