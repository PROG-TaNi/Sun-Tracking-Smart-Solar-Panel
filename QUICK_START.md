# Quick Start Guide

Get your solar battery monitor up and running in 30 minutes!

---

## 🚀 Overview

This system monitors your battery voltage and current using:
- **Arduino UNO** - Reads analog sensors
- **Raspberry Pi** - Hosts web dashboard
- **Hall Effect Sensor** - Measures current
- **Voltage Sensor** - Measures battery voltage

---

## 📦 What You Need

### Hardware
- [ ] Arduino UNO
- [ ] Raspberry Pi (any model with USB)
- [ ] ACS712 Hall Effect Current Sensor (5A/20A/30A)
- [ ] 0-25V Voltage Sensor Module
- [ ] USB Cable (Type A to Type B)
- [ ] Jumper wires
- [ ] 12V Battery to monitor
- [ ] Grove LCD (optional)

### Software
- [ ] Arduino IDE (on your computer)
- [ ] Raspberry Pi OS (on your Pi)
- [ ] This project files

---

## ⚡ 5-Minute Hardware Setup

### Step 1: Connect Sensors to Arduino

```
Current Sensor (ACS712):
  VCC → Arduino 5V
  GND → Arduino GND
  OUT → Arduino A0

Voltage Sensor:
  VCC → Arduino 5V
  GND → Arduino GND
  S   → Arduino A1
```

### Step 2: Connect Sensors to Battery

```
Voltage Sensor:
  + Input → Battery Positive (+)
  - Input → Battery Negative (-)

Current Sensor:
  Place IN SERIES with battery circuit:
  Battery (+) → ACS712 IN → ACS712 OUT → Load (+)
```

### Step 3: Connect Arduino to Raspberry Pi

```
Arduino USB Port → Raspberry Pi USB Port
```

**That's it for hardware!** ✅

---

## 💻 Software Setup

### Part 1: Arduino (5 minutes)

1. **Download Arduino IDE**
   - Get it from: https://www.arduino.cc/en/software
   - Install on your computer

2. **Open the Arduino Code**
   - Open `arduino_sensor_reader.ino` in Arduino IDE

3. **Configure for Your Sensors**
   
   Find these lines and update if needed:
   ```cpp
   // For ACS712-5A (most common):
   const float ACS_SENSITIVITY = 0.185;
   
   // For ACS712-20A:
   // const float ACS_SENSITIVITY = 0.100;
   
   // For ACS712-30A:
   // const float ACS_SENSITIVITY = 0.066;
   ```

4. **Upload to Arduino**
   - Connect Arduino to your computer via USB
   - Select: Tools → Board → Arduino UNO
   - Select: Tools → Port → (your Arduino port)
   - Click Upload button (→)

5. **Verify It Works**
   - Open: Tools → Serial Monitor
   - Set baud rate: 9600
   - You should see: `ARDUINO_READY`
   - Then data like: `12.45,2.34`

### Part 2: Raspberry Pi (10 minutes)

1. **Install Dependencies**
   ```bash
   sudo apt update
   pip3 install flask flask-cors pyserial
   ```

2. **Copy Project Files**
   ```bash
   # Create project directory
   mkdir ~/solar-monitor
   cd ~/solar-monitor
   
   # Copy these files here:
   # - app.py
   # - index.html
   # - grove_lcd.py (if using LCD)
   ```

3. **Find Arduino Port**
   ```bash
   ls -l /dev/ttyUSB* /dev/ttyACM*
   ```
   Common results:
   - `/dev/ttyACM0` - Arduino UNO
   - `/dev/ttyUSB0` - USB-Serial adapter

4. **Configure Environment**
   ```bash
   export HARDWARE_MODE=1
   export ARDUINO_PORT=/dev/ttyACM0
   ```

5. **Run the Dashboard**
   ```bash
   python3 app.py
   ```

6. **Access Dashboard**
   - On Pi: http://localhost:5000
   - From other devices: http://raspberrypi.local:5000
   - Or use IP: http://192.168.1.xxx:5000

**You're live!** 🎉

---

## 🎯 First Time Checklist

After starting the dashboard:

### Check 1: Data is Updating
- [ ] Voltage shows a reasonable value (10-15V for 12V battery)
- [ ] Current shows 0A when no load connected
- [ ] Current shows >0A when load is connected
- [ ] Values update every second
- [ ] No "SIMULATION MODE" badge (if using real sensors)

### Check 2: Accuracy
- [ ] Compare voltage with multimeter (should be within 0.5V)
- [ ] Current makes sense for your load
- [ ] Power = Voltage × Current (check the math)

### Check 3: Dashboard Features
- [ ] Real-time graphs are updating
- [ ] Battery percentage changes with voltage
- [ ] Sun tracker shows current position
- [ ] Hourly energy chart accumulates data

---

## 🔧 Quick Troubleshooting

### "SIMULATION MODE" badge shows
```bash
# Make sure hardware mode is enabled:
export HARDWARE_MODE=1
python3 app.py
```

### Voltage reads 0V or 5V constantly
- Check voltage sensor connections to battery
- Verify battery has voltage (use multimeter)
- Check sensor wiring to Arduino A1

### Current always reads 0A
- Verify ACS712 is in series with load
- Check load is actually on
- Confirm sensor wiring to Arduino A0
- Try connecting a known load (LED, fan, etc.)

### Cannot access dashboard from other devices
```bash
# Check Raspberry Pi IP:
hostname -I

# Make sure Flask binds to all interfaces:
# In app.py, verify: app.run(host="0.0.0.0", port=5000)
```

### Arduino not found on Raspberry Pi
```bash
# Check USB connection:
lsusb

# Check serial ports:
ls -l /dev/tty*

# Add user to dialout group:
sudo usermod -a -G dialout $USER
# Then logout and login again
```

---

## 📊 Understanding the Dashboard

### Main Metrics (Top Row)
- **Voltage**: Battery terminal voltage
- **Current**: Current flowing from battery
- **Power**: Instantaneous power (V × A)
- **Energy**: Total energy generated since start

### Battery Panel (Right Side)
- **Battery graphic**: Visual charge level
- **Percentage**: Calculated from voltage
- **ETA**: Estimated time remaining at current draw

### Charts
- **Power Output**: Real-time power over time
- **Battery Level**: Battery percentage over time
- **Hourly Energy**: Energy generated per hour (last 24h)

### Sun Tracker
- Shows astronomical sun position
- Based on your location and time
- Useful for solar panel alignment

### Carbon Savings
- Estimates CO₂ saved
- Based on 0.82 kg CO₂ per kWh
- Compares to grid electricity

---

## ⚙️ Configuration

### Set Your Location (for sun tracking)
```bash
export SOLAR_LAT=28.61    # Your latitude
export SOLAR_LON=77.21    # Your longitude
```

### Set Your Battery Specs
Edit `app.py`:
```python
BATTERY_CAPACITY_WH = 100.0   # Your battery Wh
BATTERY_FULL_V = 12.6         # Fully charged voltage
BATTERY_EMPTY_V = 11.0        # Cutoff voltage
```

### Auto-Start on Boot
```bash
# Create service file
sudo nano /etc/systemd/system/solar-monitor.service
```

Paste this:
```ini
[Unit]
Description=Solar Monitor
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

Enable it:
```bash
sudo systemctl enable solar-monitor.service
sudo systemctl start solar-monitor.service
```

---

## 🎓 Next Steps

### 1. Calibrate Your Sensors
For best accuracy, calibrate using a multimeter:
- See `CALIBRATION_GUIDE.md` for detailed instructions
- Takes 10-15 minutes
- Improves accuracy significantly

### 2. Add Grove LCD (Optional)
Display voltage and battery % locally:
- Connect Grove LCD to Pi I2C pins
- Enable I2C: `sudo raspi-config`
- LCD will show data automatically

### 3. Customize the Dashboard
- Edit `index.html` for different colors/layout
- Modify `app.py` for different calculations
- Add more sensors (temperature, etc.)

### 4. Set Up Remote Access
Access dashboard from anywhere:
- Port forward 5000 on your router
- Use dynamic DNS service
- Or use VPN for secure access

---

## 📚 Documentation

- **HARDWARE_SETUP.md** - Complete wiring diagrams and connections
- **CALIBRATION_GUIDE.md** - Sensor calibration procedures
- **app.py** - Main Python code with inline comments
- **arduino_sensor_reader.ino** - Arduino code with explanations

---

## 🆘 Getting Help

If you're stuck:

1. **Check the detailed guides**
   - HARDWARE_SETUP.md for wiring issues
   - CALIBRATION_GUIDE.md for accuracy problems

2. **Verify basics**
   - All connections secure?
   - Correct voltages on sensor pins?
   - Arduino Serial Monitor showing data?
   - Raspberry Pi can see Arduino?

3. **Test components separately**
   - Test Arduino alone first
   - Verify sensors with multimeter
   - Check Raspberry Pi serial connection

4. **Check logs**
   ```bash
   # If using systemd service:
   sudo journalctl -u solar-monitor.service -f
   ```

---

## ✅ Success Checklist

You're all set when:
- [ ] Dashboard loads in browser
- [ ] Real-time data updates every second
- [ ] Voltage matches multimeter (±0.5V)
- [ ] Current shows 0A with no load
- [ ] Current increases when load connected
- [ ] Power = Voltage × Current
- [ ] Battery percentage makes sense
- [ ] Graphs are plotting data
- [ ] No error messages in terminal

---

## 🎉 You're Done!

Your solar battery monitor is now running!

**Access your dashboard:**
- Local: http://localhost:5000
- Network: http://raspberrypi.local:5000

**Monitor your system:**
- Watch real-time voltage and current
- Track energy generation
- See battery health
- Optimize solar panel positioning

**Enjoy your new monitoring system!** ☀️🔋⚡

---

## 💡 Pro Tips

1. **Bookmark the dashboard** on your phone/tablet
2. **Check calibration** after first week of use
3. **Monitor trends** to optimize your system
4. **Set up alerts** for low battery (future enhancement)
5. **Log data** for long-term analysis (future enhancement)

---

**Need more details? Check the other documentation files!**
