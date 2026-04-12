# Solar Battery Monitor - Project Summary

Real-time battery monitoring system with Arduino sensors and Raspberry Pi dashboard.

---

## 📁 Project Files

### Arduino Code
- **arduino_sensor_reader.ino** - Reads voltage and current sensors, sends data via Serial

### Raspberry Pi Code
- **app.py** - Flask backend, receives Arduino data, serves dashboard
- **index.html** - Web dashboard with real-time charts and metrics
- **grove_lcd.py** - Optional Grove LCD display driver

### Documentation
- **QUICK_START.md** - Get running in 30 minutes
- **HARDWARE_SETUP.md** - Complete wiring diagrams and connections
- **CALIBRATION_GUIDE.md** - Sensor calibration procedures
- **PROJECT_SUMMARY.md** - This file

---

## 🔌 Hardware Components

### Required
1. **Arduino UNO** - ADC for analog sensors
2. **Raspberry Pi** - Web server and dashboard host
3. **ACS712 Hall Effect Sensor** - Current measurement (5A/20A/30A)
4. **Voltage Sensor Module** - Battery voltage measurement (0-25V)
5. **USB Cable** - Arduino to Raspberry Pi connection
6. **Jumper Wires** - Sensor connections
7. **12V Battery** - System to monitor

### Optional
8. **Grove LCD RGB Backlight** - Local display on Raspberry Pi

---

## 🔧 System Architecture

```
Battery → Sensors → Arduino → USB → Raspberry Pi → Web Dashboard
                                          ↓
                                      Grove LCD
                                      (optional)
```

### Data Flow
1. **Sensors** measure voltage and current from battery
2. **Arduino** reads analog values, converts to voltage/current
3. **Arduino** sends data via Serial (9600 baud): "voltage,current"
4. **Raspberry Pi** reads Serial data via USB
5. **Flask app** processes data, calculates power, battery %, energy
6. **Web dashboard** displays real-time data with charts
7. **Grove LCD** shows voltage and battery % locally (optional)

---

## ⚙️ Key Features

### Real-Time Monitoring
- Battery voltage (V)
- Current flow (A)
- Power consumption/generation (W)
- Battery percentage (%)
- Estimated time remaining

### Data Visualization
- Live updating metrics
- Power output chart (last 120 seconds)
- Battery level chart (last 120 seconds)
- Hourly energy generation (last 24 hours)

### Solar Tracking
- Astronomical sun position calculator
- Based on GPS coordinates and time
- Visual sun tracker display
- Elevation and azimuth angles

### Energy Analytics
- Total energy generated (Wh/kWh)
- Hourly energy accumulation
- CO₂ savings calculation
- Peak power tracking

### Optional Features
- Grove LCD local display
- I2C communication
- Auto-refresh every 10 seconds

---

## 📊 Technical Specifications

### Arduino
- **Board**: Arduino UNO (ATmega328P)
- **ADC**: 10-bit (0-1023)
- **Reference**: 5V
- **Sampling**: 10 samples averaged per reading
- **Update Rate**: 1 Hz (every 1 second)
- **Serial**: 9600 baud, 8N1
- **Data Format**: CSV - "voltage,current\n"

### Sensors
- **Voltage Sensor**: 0-25V input, 0-5V output, 5:1 ratio
- **Current Sensor**: ACS712, ±5A/±20A/±30A, 2.5V zero point
- **Voltage Range**: 0-25V (configurable)
- **Current Range**: 0-30A (depends on sensor model)
- **Accuracy**: ±2% after calibration

### Raspberry Pi
- **OS**: Raspberry Pi OS (Debian-based)
- **Python**: 3.7+
- **Web Server**: Flask (development server)
- **Port**: 5000 (HTTP)
- **Update Rate**: 1 Hz (polling)
- **History**: 3600 seconds (1 hour)
- **Chart Points**: 120 (last 2 minutes)

### Dashboard
- **Framework**: Vanilla JavaScript + Chart.js
- **Update Method**: AJAX polling (1 second interval)
- **Charts**: Line charts (power, battery), bar chart (hourly)
- **Responsive**: Mobile-friendly design
- **Theme**: Dark mode with solar-themed colors

---

## 🔐 Safety Features

### Hardware Protection
- Voltage sensor isolates high voltage from Arduino
- Current sensor provides galvanic isolation
- Arduino powered by Raspberry Pi (USB)
- No direct battery connection to logic circuits

### Software Protection
- Input validation and range checking
- Sanity checks on sensor readings
- Error handling for serial communication
- Graceful degradation (falls back to simulation)

### Monitoring Limits
- Voltage: 0-30V (software limit)
- Current: 0-50A (software limit)
- Negative values clamped to zero
- Outlier rejection through averaging

---

## 📈 Calculations

### Battery Percentage
```
Battery % = (Current Voltage - Empty Voltage) / (Full Voltage - Empty Voltage) × 100
```
Example: (12.3V - 11.0V) / (12.6V - 11.0V) × 100 = 81.25%

### Power
```
Power (W) = Voltage (V) × Current (A)
```
Example: 12.3V × 2.5A = 30.75W

### Energy
```
Energy (Wh) = Power (W) × Time (h)
```
Accumulated every second: Energy += Power × (1/3600)

### Remaining Time
```
Remaining Time (h) = (Battery % / 100) × Capacity (Wh) / Power (W)
```
Example: (80% / 100) × 100Wh / 25W = 3.2 hours

### CO₂ Savings
```
CO₂ Saved (kg) = Energy (kWh) × 0.82 kg/kWh
```
Example: 1.5 kWh × 0.82 = 1.23 kg CO₂

---

## 🌍 Configuration Options

### Environment Variables

```bash
# Hardware mode (1=real sensors, 0=simulation)
export HARDWARE_MODE=1

# Arduino serial port
export ARDUINO_PORT=/dev/ttyACM0

# Arduino baud rate
export ARDUINO_BAUD=9600

# GPS coordinates for sun tracking
export SOLAR_LAT=28.61
export SOLAR_LON=77.21

# Sun horizon angle (0=center, -0.83=upper limb)
export SUN_HORIZON_DEG=0

# Disable Grove LCD
export DISABLE_GROVE_LCD=1

# Grove LCD RGB address (0x62 or 0x30)
export GROVE_RGB_ADDR=0x30
```

### Battery Configuration (in app.py)

```python
BATTERY_CAPACITY_WH = 100.0   # Battery capacity in Wh
BATTERY_FULL_V = 12.6         # Fully charged voltage
BATTERY_EMPTY_V = 11.0        # Cutoff voltage
CO2_FACTOR = 0.82             # kg CO₂ per kWh
```

### Arduino Configuration (in .ino file)

```cpp
const float ACS_SENSITIVITY = 0.185;    // Current sensor sensitivity
const float ACS_ZERO_CURRENT = 2.5;     // Zero current voltage
const float VOLTAGE_RATIO = 5.0;        // Voltage divider ratio
const int SAMPLE_RATE = 1000;           // Update rate (ms)
const int NUM_SAMPLES = 10;             // Samples to average
```

---

## 🚀 Quick Start Commands

### Arduino
```bash
# Open Arduino IDE
# Load arduino_sensor_reader.ino
# Select Board: Arduino UNO
# Select Port: (your Arduino)
# Click Upload
```

### Raspberry Pi
```bash
# Install dependencies
pip3 install flask flask-cors pyserial

# Configure
export HARDWARE_MODE=1
export ARDUINO_PORT=/dev/ttyACM0

# Run
python3 app.py

# Access dashboard
# http://localhost:5000
```

---

## 📱 Dashboard Access

### Local Access
- http://localhost:5000
- http://127.0.0.1:5000

### Network Access
- http://raspberrypi.local:5000
- http://[raspberry-pi-ip]:5000
- Example: http://192.168.1.100:5000

### Mobile Access
- Same URLs as network access
- Responsive design adapts to mobile screens
- Bookmark for quick access

---

## 🔄 Update Rates

| Component | Rate | Notes |
|-----------|------|-------|
| Arduino sampling | 1 Hz | Every 1 second |
| Serial transmission | 1 Hz | Matches sampling |
| Raspberry Pi read | 1 Hz | Continuous polling |
| Dashboard update | 1 Hz | AJAX polling |
| Chart update | 1 Hz | Real-time plotting |
| Hourly accumulation | 1/hour | On the hour |
| LCD update | 0.1 Hz | Every 10 seconds |

---

## 💾 Data Storage

### In-Memory (Current Session)
- Last 3600 seconds of power/battery data
- Last 24 hours of hourly energy data
- Total energy since start
- Peak power since start

### Persistent Storage (Future Enhancement)
- SQLite database for historical data
- CSV export functionality
- Long-term trend analysis
- Data backup and restore

---

## 🎨 Dashboard Theme

### Color Palette
- Background: Dark blue-gray (#080c10)
- Cards: Slightly lighter (#0d1318)
- Borders: Subtle white (#ffffff10)
- Solar: Orange (#f5a623)
- Green: Success/battery (#2dce89)
- Blue: Info/voltage (#11cdef)
- Purple: Energy (#8965e0)
- Yellow: Warning (#ffd600)
- Red: Alert (#f5365c)

### Typography
- Headings: Syne (bold, modern)
- Monospace: JetBrains Mono (metrics, data)
- Base size: 16px
- Responsive scaling

---

## 🔌 Pin Assignments

### Arduino UNO
| Pin | Function | Connected To |
|-----|----------|--------------|
| A0 | Analog Input | Current Sensor OUT |
| A1 | Analog Input | Voltage Sensor S |
| 5V | Power Output | Both Sensors VCC |
| GND | Ground | Both Sensors GND |
| USB | Serial + Power | Raspberry Pi USB |

### Raspberry Pi (40-pin header)
| Pin | GPIO | Function | Connected To |
|-----|------|----------|--------------|
| 1 | 3.3V | Power | Grove LCD VCC |
| 3 | GPIO2 | I2C SDA | Grove LCD SDA |
| 5 | GPIO3 | I2C SCL | Grove LCD SCL |
| 6 | GND | Ground | Grove LCD GND |
| USB | - | Serial | Arduino USB |

---

## 🛠️ Maintenance

### Regular Tasks
- **Weekly**: Check sensor connections
- **Monthly**: Verify calibration accuracy
- **Quarterly**: Clean sensor contacts
- **Yearly**: Replace sensors if degraded

### Calibration Schedule
- Initial setup: Full calibration
- After 1 week: Verify and adjust
- Every 6 months: Re-calibrate
- After sensor replacement: Full calibration

### Software Updates
- Check for Flask security updates
- Update Chart.js library periodically
- Review Arduino libraries
- Backup configuration before updates

---

## 🐛 Common Issues

### Hardware
- Loose connections → Check all wiring
- Wrong sensor readings → Calibrate sensors
- No data → Check serial connection
- Noisy readings → Add capacitors, increase averaging

### Software
- "SIMULATION MODE" → Set HARDWARE_MODE=1
- Cannot find Arduino → Check port, permissions
- Dashboard not accessible → Check firewall, binding
- LCD not working → Enable I2C, check address

---

## 📚 Learning Resources

### Arduino
- Official Arduino Reference: https://www.arduino.cc/reference/
- Serial Communication: https://www.arduino.cc/reference/en/language/functions/communication/serial/
- Analog Input: https://www.arduino.cc/reference/en/language/functions/analog-io/analogread/

### Raspberry Pi
- Raspberry Pi Documentation: https://www.raspberrypi.org/documentation/
- GPIO Pinout: https://pinout.xyz/
- I2C Setup: https://learn.adafruit.com/adafruits-raspberry-pi-lesson-4-gpio-setup/configuring-i2c

### Flask
- Flask Documentation: https://flask.palletsprojects.com/
- Flask Tutorial: https://flask.palletsprojects.com/tutorial/

### Chart.js
- Chart.js Documentation: https://www.chartjs.org/docs/
- Chart.js Examples: https://www.chartjs.org/samples/

---

## 🎯 Future Enhancements

### Hardware
- [ ] Add temperature sensor
- [ ] Add humidity sensor
- [ ] Multiple battery monitoring
- [ ] Solar panel voltage/current
- [ ] Relay control for loads

### Software
- [ ] SQLite database for history
- [ ] Data export (CSV, JSON)
- [ ] Email/SMS alerts
- [ ] Mobile app
- [ ] MQTT integration
- [ ] Home Assistant integration

### Dashboard
- [ ] User authentication
- [ ] Multiple themes
- [ ] Customizable widgets
- [ ] Historical data viewer
- [ ] Comparison charts
- [ ] Predictive analytics

---

## 📄 License

This project is provided as-is for educational and personal use.

---

## 🙏 Credits

- **Chart.js** - Beautiful charts
- **Flask** - Python web framework
- **Arduino** - Microcontroller platform
- **Raspberry Pi** - Single-board computer

---

## 📞 Support

For issues and questions:
1. Check the documentation files
2. Review troubleshooting sections
3. Verify hardware connections
4. Test components individually

---

**Project Version**: 1.0
**Last Updated**: 2024
**Status**: Production Ready ✅

---

**Happy Monitoring! ☀️🔋⚡**
