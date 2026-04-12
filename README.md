# Solar Battery Monitor System

Real-time battery monitoring system with Arduino sensors and Raspberry Pi web dashboard.

![System Status](https://img.shields.io/badge/status-production%20ready-brightgreen)
![Hardware](https://img.shields.io/badge/hardware-Arduino%20%2B%20RaspberryPi-blue)
![License](https://img.shields.io/badge/license-MIT-green)

---

## 🌟 Features

- **Real-Time Monitoring**: Live voltage, current, power, and battery percentage
- **Web Dashboard**: Beautiful, responsive interface accessible from any device
- **Data Visualization**: Interactive charts showing power output, battery level, and hourly energy
- **Solar Tracking**: Astronomical sun position calculator with visual tracker
- **Energy Analytics**: Total energy generation, CO₂ savings, and efficiency metrics
- **Local Display**: Optional Grove LCD for at-a-glance monitoring
- **Accurate Readings**: Calibrated sensors with averaging for stable measurements

---

## 📸 Dashboard Preview

```
┌─────────────────────────────────────────────────────────────┐
│  ☀ SolarOS                                    ● Live  12:34 │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ⚡ Voltage    〰 Current    ◈ Power      ◉ Energy         │
│  12.45 V      2.34 A        29.1 W       145.2 Wh          │
│                                                             │
│  ┌─────────────────────┐  ┌─────────────────────┐          │
│  │ Power Output        │  │ Battery Level       │          │
│  │ [Live Chart]        │  │ [Live Chart]        │          │
│  └─────────────────────┘  └─────────────────────┘          │
│                                                             │
│  ┌───────────────────────────────────────────────────────┐ │
│  │ Hourly Energy Generation                              │ │
│  │ [Bar Chart - Last 24 Hours]                           │ │
│  └───────────────────────────────────────────────────────┘ │
│                                                             │
│  Battery: 81% ⚡  |  Sun: ☀ 45° El, 180° Az               │
│  CO₂ Saved: 0.12 kg  |  Remaining: 3.2 hours              │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## 🚀 Quick Start

### 1. Hardware Setup (15 minutes)

Connect your sensors to Arduino:
```
Current Sensor (ACS712):     Voltage Sensor:
  VCC → Arduino 5V             VCC → Arduino 5V
  GND → Arduino GND            GND → Arduino GND
  OUT → Arduino A0             S   → Arduino A1
```

Connect sensors to battery:
```
Voltage Sensor:              Current Sensor:
  + → Battery (+)              IN  → Battery (+)
  - → Battery (-)              OUT → Load (+)
```

Connect Arduino to Raspberry Pi via USB cable.

**See [WIRING_DIAGRAM.txt](WIRING_DIAGRAM.txt) for detailed visual guide.**

### 2. Arduino Setup (5 minutes)

1. Install [Arduino IDE](https://www.arduino.cc/en/software)
2. Open `arduino_sensor_reader.ino`
3. Select Board: Arduino UNO
4. Select Port: (your Arduino)
5. Click Upload

### 3. Raspberry Pi Setup (10 minutes)

```bash
# Install dependencies
pip3 install flask flask-cors pyserial

# Configure
export HARDWARE_MODE=1
export ARDUINO_PORT=/dev/ttyACM0

# Run
python3 app.py
```

### 4. Access Dashboard

Open browser to: `http://raspberrypi.local:5000`

**That's it! You're monitoring your battery in real-time.** ✅

---

## 📚 Documentation

| Document | Description |
|----------|-------------|
| **[QUICK_START.md](QUICK_START.md)** | Get running in 30 minutes |
| **[HARDWARE_SETUP.md](HARDWARE_SETUP.md)** | Complete wiring and connections |
| **[WIRING_DIAGRAM.txt](WIRING_DIAGRAM.txt)** | Visual wiring diagrams |
| **[CALIBRATION_GUIDE.md](CALIBRATION_GUIDE.md)** | Sensor calibration procedures |
| **[PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)** | Technical specifications |

---

## 🛠️ Hardware Requirements

### Required Components
- Arduino UNO (or compatible)
- Raspberry Pi (any model with USB)
- ACS712 Hall Effect Current Sensor (5A/20A/30A)
- 0-25V Voltage Sensor Module
- USB Cable (Type A to Type B)
- Jumper wires
- 12V Battery to monitor

### Optional Components
- Grove LCD RGB Backlight (for local display)
- Enclosure/case
- Heat sinks
- Fuses for protection

**Total Cost: ~$50-80 USD**

---

## 💻 Software Requirements

### Arduino
- Arduino IDE 1.8.x or 2.x
- No additional libraries needed

### Raspberry Pi
- Raspberry Pi OS (Debian-based)
- Python 3.7+
- Flask, Flask-CORS, pyserial
- Optional: smbus2 (for Grove LCD)

---

## 📊 System Specifications

| Specification | Value |
|---------------|-------|
| Voltage Range | 0-25V (configurable) |
| Current Range | 0-30A (depends on sensor) |
| Accuracy | ±2% after calibration |
| Update Rate | 1 Hz (1 second) |
| Dashboard Port | 5000 (HTTP) |
| Serial Baud | 9600 |
| ADC Resolution | 10-bit (1024 levels) |

---

## 🎯 Key Features Explained

### Real-Time Monitoring
- Voltage, current, power updated every second
- Battery percentage calculated from voltage
- Estimated time remaining based on current draw
- Peak power tracking

### Data Visualization
- Power output chart (last 2 minutes)
- Battery level chart (last 2 minutes)
- Hourly energy generation (last 24 hours)
- Smooth animations and transitions

### Solar Tracking
- Astronomical sun position calculation
- Based on GPS coordinates and local time
- Visual sun tracker with elevation/azimuth
- Useful for solar panel alignment

### Energy Analytics
- Total energy generated (Wh/kWh)
- Hourly energy accumulation
- CO₂ savings estimation (0.82 kg/kWh)
- Efficiency calculations

### Optional LCD Display
- Shows voltage and battery percentage
- Updates every 10 seconds
- RGB backlight (customizable color)
- I2C connection to Raspberry Pi

---

## ⚙️ Configuration

### Environment Variables

```bash
# Hardware mode (1=real sensors, 0=simulation)
export HARDWARE_MODE=1

# Arduino serial port
export ARDUINO_PORT=/dev/ttyACM0

# Your GPS coordinates (for sun tracking)
export SOLAR_LAT=28.61
export SOLAR_LON=77.21

# Disable LCD if not using
export DISABLE_GROVE_LCD=1
```

### Battery Settings (in app.py)

```python
BATTERY_CAPACITY_WH = 100.0   # Your battery capacity in Wh
BATTERY_FULL_V = 12.6         # Fully charged voltage
BATTERY_EMPTY_V = 11.0        # Cutoff voltage
```

### Sensor Calibration (in arduino_sensor_reader.ino)

```cpp
// Current sensor (choose your model)
const float ACS_SENSITIVITY = 0.185;  // ACS712-5A
// const float ACS_SENSITIVITY = 0.100;  // ACS712-20A
// const float ACS_SENSITIVITY = 0.066;  // ACS712-30A

// Voltage sensor
const float VOLTAGE_RATIO = 5.0;  // Adjust after calibration
```

---

## 🔧 Calibration

For accurate readings, calibrate your sensors:

1. **Voltage Sensor**
   - Measure battery with multimeter
   - Compare with Arduino reading
   - Adjust `VOLTAGE_RATIO` in code

2. **Current Sensor**
   - Verify zero current reading (should be 2.5V)
   - Test with known load
   - Adjust `ACS_SENSITIVITY` if needed

**See [CALIBRATION_GUIDE.md](CALIBRATION_GUIDE.md) for detailed instructions.**

---

## 🌐 Network Access

### Local Access
- http://localhost:5000 (on Raspberry Pi)
- http://raspberrypi.local:5000 (from network)
- http://192.168.1.xxx:5000 (using IP address)

### Mobile Access
- Same URLs work on phones/tablets
- Responsive design adapts to screen size
- Bookmark for quick access

### Remote Access (Optional)
- Port forward 5000 on your router
- Use dynamic DNS service
- Or set up VPN for secure access

---

## 🔄 Auto-Start on Boot

Create systemd service:

```bash
sudo nano /etc/systemd/system/solar-monitor.service
```

```ini
[Unit]
Description=Solar Battery Monitor
After=network.target

[Service]
Type=simple
User=pi
WorkingDirectory=/home/pi/solar-monitor
Environment="HARDWARE_MODE=1"
Environment="ARDUINO_PORT=/dev/ttyACM0"
ExecStart=/usr/bin/python3 app.py
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable solar-monitor.service
sudo systemctl start solar-monitor.service
```

---

## 🐛 Troubleshooting

### Dashboard shows "SIMULATION MODE"
```bash
export HARDWARE_MODE=1
python3 app.py
```

### Cannot find Arduino
```bash
# Check USB connection
lsusb

# Check serial ports
ls -l /dev/ttyUSB* /dev/ttyACM*

# Add user to dialout group
sudo usermod -a -G dialout $USER
```

### Incorrect readings
- Check sensor connections
- Verify polarity (+ and -)
- Calibrate sensors with multimeter
- See [CALIBRATION_GUIDE.md](CALIBRATION_GUIDE.md)

### Cannot access dashboard from other devices
- Check Raspberry Pi IP: `hostname -I`
- Verify Flask binds to 0.0.0.0 (in app.py)
- Check firewall settings

**See [HARDWARE_SETUP.md](HARDWARE_SETUP.md) for more troubleshooting.**

---

## 📈 Future Enhancements

- [ ] SQLite database for historical data
- [ ] Data export (CSV, JSON)
- [ ] Email/SMS alerts for low battery
- [ ] Mobile app
- [ ] MQTT integration
- [ ] Home Assistant integration
- [ ] Multiple battery monitoring
- [ ] Temperature sensor support
- [ ] Solar panel voltage/current monitoring
- [ ] Relay control for loads

---

## 🔒 Safety Notes

⚠️ **Important Safety Warnings:**

1. Never connect battery directly to Arduino pins
2. Always use voltage sensor module with voltage divider
3. Check polarity before connecting (Red=+, Black=-)
4. Current sensor must be in series with load
5. Add fuse protection between battery and sensors
6. Secure all connections to prevent shorts
7. Keep high voltage away from logic circuits

---

## 📝 Project Structure

```
solar-monitor/
├── arduino_sensor_reader.ino    # Arduino code
├── app.py                        # Flask backend
├── index.html                    # Web dashboard
├── grove_lcd.py                  # LCD driver (optional)
├── README.md                     # This file
├── QUICK_START.md                # Quick setup guide
├── HARDWARE_SETUP.md             # Detailed wiring
├── WIRING_DIAGRAM.txt            # Visual diagrams
├── CALIBRATION_GUIDE.md          # Calibration procedures
└── PROJECT_SUMMARY.md            # Technical specs
```

---

## 🤝 Contributing

Contributions welcome! Feel free to:
- Report bugs
- Suggest features
- Submit pull requests
- Improve documentation

---

## 📄 License

This project is provided as-is for educational and personal use.

---

## 🙏 Acknowledgments

- **Arduino** - Microcontroller platform
- **Raspberry Pi** - Single-board computer
- **Flask** - Python web framework
- **Chart.js** - Beautiful charts library

---

## 📞 Support

Need help?

1. Check the documentation files
2. Review troubleshooting sections
3. Verify hardware connections
4. Test components individually

---

## 🎓 Learning Resources

- [Arduino Reference](https://www.arduino.cc/reference/)
- [Raspberry Pi Documentation](https://www.raspberrypi.org/documentation/)
- [Flask Documentation](https://flask.palletsprojects.com/)
- [Chart.js Documentation](https://www.chartjs.org/docs/)

---

## ⭐ Star This Project

If you find this project useful, please give it a star! ⭐

---

## 📊 Project Stats

- **Lines of Code**: ~1500
- **Documentation Pages**: 6
- **Setup Time**: 30 minutes
- **Cost**: $50-80 USD
- **Difficulty**: Intermediate

---

**Built with ❤️ for the solar and DIY community**

**Happy Monitoring! ☀️🔋⚡**

---

## 🚦 Status Indicators

| Indicator | Meaning |
|-----------|---------|
| 🟢 Green | System operating normally |
| 🟡 Yellow | Warning - check battery level |
| 🔴 Red | Alert - battery critically low |
| 🔵 Blue | Information - system status |

---

## 📅 Version History

- **v1.0** (2024) - Initial release
  - Real-time monitoring
  - Web dashboard
  - Arduino sensor integration
  - Optional LCD display
  - Complete documentation

---

**End of README**
