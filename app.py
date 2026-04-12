"""
Solar Tracking & Monitoring System - Backend
============================================
Flask API server for the Raspberry Pi solar dashboard.
Reads from ADS1115 ADC via I2C for all analog sensors.

Wiring (Raspberry Pi 40-pin header)
----------------------------------
I2C bus (share with multiple devices — same pins for LCD + ADS1115):
  • Pin 1  3.3V  → Grove LCD VCC, ADS1115 VDD (use 3.3 V if your modules allow)
  • Pin 6  GND   → common ground for LCD, ADS1115, sensors
  • Pin 3  GPIO2 / SDA → Grove LCD SDA, ADS1115 SDA
  • Pin 5  GPIO3 / SCL → Grove LCD SCL, ADS1115 SCL

Analog inputs must go through the ADS1115 (the Pi has no ADC):
  • A0 → voltage divider output (battery / rail to measure)
  • A1 → current sensor analog out (e.g. ACS712 “OUT” to A1, sensor VCC/GND per module)
  • A2, A3 → optional photodiodes / sun sensors (or tie to GND / mid-rail if unused)

Enable I2C: sudo raspi-config → Interface Options → I2C → Yes, then reboot.
Check bus: i2cdetect -y 1  (expect 0x48 ADS1115, 0x3e LCD, 0x62 or 0x30 RGB)

Dashboard on LAN: http://<pi-ip>:5000/   (Flask binds 0.0.0.0:5000)
Optional: DISABLE_GROVE_LCD=1  or  GROVE_RGB_ADDR=0x30  for RGB V5 boards.
"""

from __future__ import annotations

import json
import os
import time
import math
import random
import threading
from datetime import datetime, timedelta, timezone
from collections import deque
from flask import Flask, jsonify, Response, send_from_directory
from flask_cors import CORS

_BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ─── Hardware Mode Detection ─────────────────────────────────────────────────
# Set to True to read from Arduino via Serial, False for simulation
HARDWARE_MODE = os.environ.get("HARDWARE_MODE", "").lower() in ("1", "true", "yes")

if HARDWARE_MODE:
    try:
        import serial
        print("[INFO] Hardware mode: Will read from Arduino via Serial.")
    except ImportError:
        HARDWARE_MODE = False
        print("[WARN] pyserial not installed. Run: pip install pyserial")
        print("[INFO] Falling back to simulation mode.")
else:
    print("[INFO] Simulation mode: Using random data. Set HARDWARE_MODE=1 to use Arduino.")

# ─── Constants ────────────────────────────────────────────────────────────────
BATTERY_CAPACITY_WH   = 100.0   # Wh — change to your pack capacity
BATTERY_FULL_V        = 12.6    # Volts (fully charged)
BATTERY_EMPTY_V       = 11.0    # Volts (cut-off)
CO2_FACTOR            = 0.82    # kg CO₂ per kWh
HISTORY_LEN           = 3600    # keep last 3600 seconds of samples
HOURLY_BINS           = 24      # 24 h of hourly data
LCD_REFRESH_S         = 10.0    # Grove LCD: voltage + battery % update interval

# Sun tracker on dashboard: astronomical position from clock + location (not photodiodes).
# Set for your site, e.g. export SOLAR_LAT=28.61 SOLAR_LON=77.21
def _solar_lat_lon():
    try:
        return (
            float(os.environ.get("SOLAR_LAT", "51.48")),
            float(os.environ.get("SOLAR_LON", "-0.09")),
        )
    except ValueError:
        return 51.48, -0.09


SOLAR_LAT, SOLAR_LON = _solar_lat_lon()
SUN_HORIZON_DEG = float(os.environ.get("SUN_HORIZON_DEG", "0"))  # 0 = center of sun; -0.83 ≈ upper limb


def _sun_elevation_azimuth(dt_local: datetime) -> tuple[float, float]:
    """Approximate solar elevation & azimuth (deg). Azimuth: 0=N, 90=E, 180=S, 270=W. Uses system local zone for naive datetimes."""
    if dt_local.tzinfo is None:
        dt_local = dt_local.astimezone()
    utc = dt_local.astimezone(timezone.utc)
    doy = utc.timetuple().tm_yday
    utc_h = utc.hour + utc.minute / 60.0 + utc.second / 3600.0

    B = 2 * math.pi * max(1, min(365, doy) - 81) / 364.375
    E = 9.87 * math.sin(2 * B) - 7.53 * math.cos(B) - 1.5 * math.sin(B)

    decl = math.radians(23.45 * math.sin(math.radians(360.0 / 365.0 * (284 + doy))))
    lat_r = math.radians(SOLAR_LAT)
    lon = SOLAR_LON

    solar_time_h = (utc_h + lon / 15.0 + E / 60.0) % 24.0
    ha = math.radians(15.0 * (solar_time_h - 12.0))

    sin_el = math.sin(lat_r) * math.sin(decl) + math.cos(lat_r) * math.cos(decl) * math.cos(ha)
    sin_el = max(-1.0, min(1.0, sin_el))
    elev = math.degrees(math.asin(sin_el))

    cos_el = math.cos(math.asin(sin_el))
    if cos_el < 1e-6:
        az = 0.0
    else:
        sin_az = -math.sin(ha) * math.cos(decl) / cos_el
        cos_az = (math.sin(decl) - math.sin(lat_r) * sin_el) / (math.cos(lat_r) * cos_el)
        sin_az = max(-1.0, min(1.0, sin_az))
        cos_az = max(-1.0, min(1.0, cos_az))
        az = math.degrees(math.atan2(sin_az, cos_az)) % 360.0

    return elev, az


def sun_tracker_layout(when: datetime | None = None) -> tuple[int, int, bool, float, float]:
    """Map sun to 0..32767 dot coords, visibility, elevation°, azimuth°."""
    if when is None:
        when = datetime.now()
    elev, az = _sun_elevation_azimuth(when)
    visible = elev > SUN_HORIZON_DEG
    if not visible:
        return 0, 0, False, round(elev, 2), round(az, 2)

    az_r = math.radians(az)
    x_norm = 0.5 - 0.45 * math.sin(az_r)
    y_norm = 0.92 - 0.84 * max(0.0, min(90.0, elev)) / 90.0
    x_norm = max(0.03, min(0.97, x_norm))
    y_norm = max(0.03, min(0.97, y_norm))
    sx = int(x_norm * 32767)
    sy = int(y_norm * 32767)
    return sx, sy, True, round(elev, 2), round(az, 2)

# ─── Flask setup ─────────────────────────────────────────────────────────────
app  = Flask(__name__, static_folder=None)
CORS(app)


def _init_grove_lcd():
    if os.environ.get("DISABLE_GROVE_LCD", "").lower() in ("1", "true", "yes"):
        return None
    try:
        from grove_lcd import GroveRgbLcd

        lcd = GroveRgbLcd()
        lcd.set_rgb(0, 128, 64)
        lcd.set_text("SolarOS\nStarting…")
        print("[INFO] Grove LCD OK (RGB I2C 0x%02x)" % lcd.rgb_addr)
        return lcd
    except Exception as e:
        print("[INFO] Grove LCD not used:", e)
        return None

# ─── Shared state (lock-protected) ───────────────────────────────────────────
lock  = threading.Lock()
state = {
    "voltage":           12.0,
    "current":           0.0,
    "power":             0.0,
    "battery_pct":       80.0,
    "sun_x":             512,
    "sun_y":             512,
    "sun_visible":       True,
    "sun_elevation":     0.0,
    "sun_azimuth":       0.0,
    "total_energy_wh":   0.0,
    "hourly_energy_wh":  [0.0] * HOURLY_BINS,
    "hourly_labels":     [],
    "power_history":     deque(maxlen=HISTORY_LEN),
    "battery_history":   deque(maxlen=HISTORY_LEN),
    "timestamps":        deque(maxlen=HISTORY_LEN),
    "co2_saved_total":   0.0,
    "co2_saved_hour":    0.0,
    "remaining_time_h":  0.0,
    "last_update":       time.time(),
}

# ─── Hardware reader (Arduino via Serial) ────────────────────────────────────
def init_hardware():
    """Initialize serial connection to Arduino."""
    if not HARDWARE_MODE:
        return None
    
    # Try common serial ports for Arduino
    # Linux/Raspberry Pi: /dev/ttyUSB0, /dev/ttyACM0
    # Windows: COM3, COM4, etc.
    # macOS: /dev/cu.usbmodem*, /dev/cu.usbserial*
    
    serial_port = os.environ.get("ARDUINO_PORT", "/dev/ttyUSB0")
    baud_rate = int(os.environ.get("ARDUINO_BAUD", "9600"))
    
    try:
        import serial
        ser = serial.Serial(serial_port, baud_rate, timeout=2)
        time.sleep(2)  # Wait for Arduino to reset after serial connection
        
        # Wait for Arduino ready signal
        for _ in range(10):
            line = ser.readline().decode('utf-8', errors='ignore').strip()
            if line == "ARDUINO_READY":
                print(f"[INFO] Arduino connected on {serial_port} at {baud_rate} baud")
                return ser
            time.sleep(0.5)
        
        print(f"[INFO] Arduino connected on {serial_port} (no ready signal)")
        return ser
        
    except Exception as e:
        print(f"[ERROR] Failed to connect to Arduino on {serial_port}: {e}")
        print("[INFO] Set ARDUINO_PORT env variable if using different port")
        print("[INFO] Common ports: /dev/ttyUSB0, /dev/ttyACM0 (Linux), COM3 (Windows)")
        return None


def read_hardware(ser):
    """Read voltage and current from Arduino via Serial."""
    if ser is None:
        return None, None
    
    try:
        # Read line from Arduino (format: "voltage,current")
        line = ser.readline().decode('utf-8', errors='ignore').strip()
        
        if not line or ',' not in line:
            return None, None
        
        parts = line.split(',')
        if len(parts) != 2:
            return None, None
        
        voltage = float(parts[0])
        current = float(parts[1])
        
        # Sanity checks
        voltage = max(0.0, min(30.0, voltage))  # 0-30V range
        current = max(0.0, min(50.0, current))  # 0-50A range
        
        return voltage, current
        
    except (ValueError, UnicodeDecodeError) as e:
        # Invalid data, return None to skip this reading
        return None, None
    except Exception as e:
        print(f"[ERROR] Serial read error: {e}")
        return None, None

def simulate_data(t):
    """Demo data: random voltage/current in believable ranges (no ADC)."""
    voltage = random.uniform(BATTERY_EMPTY_V, BATTERY_FULL_V) + random.gauss(0, 0.04)
    voltage = max(BATTERY_EMPTY_V, min(BATTERY_FULL_V, voltage))

    current = random.uniform(0.05, 5.0) + random.gauss(0, 0.08)
    current = max(0.0, current)

    return voltage, current

# ─── Background sampling thread ──────────────────────────────────────────────
def sensor_loop():
    serial_conn = init_hardware()
    start_time   = time.time()
    last_hour    = datetime.now().hour
    lcd = _init_grove_lcd()
    last_lcd_ts = time.time() - LCD_REFRESH_S  # allow first refresh immediately

    # Pre-fill hourly labels
    with lock:
        now = datetime.now()
        state["hourly_labels"] = [
            (now - timedelta(hours=HOURLY_BINS - 1 - i)).strftime("%H:00")
            for i in range(HOURLY_BINS)
        ]

    while True:
        t = time.time() - start_time
        now = datetime.now()

        # Read from Arduino or simulate
        if HARDWARE_MODE and serial_conn is not None:
            voltage, current = read_hardware(serial_conn)
            # If read failed, use last known values or skip
            if voltage is None or current is None:
                time.sleep(0.1)
                continue
        else:
            voltage, current = simulate_data(t)
            
        sun_x, sun_y, sun_vis, sun_el, sun_az = sun_tracker_layout(now)

        power        = voltage * current                              # Watts
        battery_pct  = (voltage - BATTERY_EMPTY_V) / (BATTERY_FULL_V - BATTERY_EMPTY_V) * 100
        battery_pct  = max(0.0, min(100.0, battery_pct))

        dt_h         = 1.0 / 3600.0                                  # 1-second sample → hours
        energy_wh    = power * dt_h

        remaining_h  = (battery_pct / 100.0 * BATTERY_CAPACITY_WH / power
                        if power > 0.1 else 999.0)
        remaining_h  = min(remaining_h, 999.0)

        with lock:
            state["voltage"]          = round(voltage,  3)
            state["current"]          = round(current,  3)
            state["power"]            = round(power,    2)
            state["battery_pct"]      = round(battery_pct, 1)
            state["sun_x"]            = sun_x
            state["sun_y"]            = sun_y
            state["sun_visible"]      = sun_vis
            state["sun_elevation"]    = sun_el
            state["sun_azimuth"]      = sun_az
            state["total_energy_wh"] += energy_wh
            state["co2_saved_total"]  = state["total_energy_wh"] / 1000.0 * CO2_FACTOR
            state["remaining_time_h"] = round(remaining_h, 2)
            state["last_update"]      = time.time()

            # Hourly accumulation
            h = now.hour
            if h != last_hour:
                # Rotate bins
                state["hourly_energy_wh"].pop(0)
                state["hourly_energy_wh"].append(0.0)
                state["hourly_labels"].pop(0)
                state["hourly_labels"].append(now.strftime("%H:00"))
                state["co2_saved_hour"] = 0.0
                last_hour = h

            state["hourly_energy_wh"][-1] += energy_wh
            state["co2_saved_hour"] = state["hourly_energy_wh"][-1] / 1000.0 * CO2_FACTOR

            # Rolling history (keep last 120 points for graphs)
            ts = now.strftime("%H:%M:%S")
            state["power_history"].append(round(power, 2))
            state["battery_history"].append(round(battery_pct, 1))
            state["timestamps"].append(ts)

        if lcd is not None and (time.time() - last_lcd_ts) >= LCD_REFRESH_S:
            last_lcd_ts = time.time()
            try:
                line1 = (f"V {voltage:5.2f} V").ljust(16)[:16]
                line2 = (f"Bat {battery_pct:5.1f} %").ljust(16)[:16]
                lcd.set_text_norefresh(line1 + line2)
            except OSError:
                pass

        time.sleep(1)

# ─── API routes ──────────────────────────────────────────────────────────────
@app.route("/")
def index_page():
    return send_from_directory(_BASE_DIR, "index.html")


@app.route("/api/live")
def api_live():
    with lock:
        return jsonify({
            "voltage":          state["voltage"],
            "current":          state["current"],
            "power":            state["power"],
            "battery_pct":      state["battery_pct"],
            "sun_x":            state["sun_x"],
            "sun_y":            state["sun_y"],
            "sun_visible":      state["sun_visible"],
            "sun_elevation":    state["sun_elevation"],
            "sun_azimuth":      state["sun_azimuth"],
            "total_energy_wh":  round(state["total_energy_wh"], 3),
            "total_energy_kwh": round(state["total_energy_wh"] / 1000.0, 5),
            "co2_saved_total":  round(state["co2_saved_total"], 5),
            "co2_saved_hour":   round(state["co2_saved_hour"], 5),
            "remaining_time_h": state["remaining_time_h"],
            "hardware_mode":    HARDWARE_MODE,
            "timestamp":        datetime.now().isoformat(),
        })

@app.route("/api/history")
def api_history():
    with lock:
        pts = list(zip(state["timestamps"], state["power_history"], state["battery_history"]))
        # Downsample to last 120 points for chart performance
        pts = pts[-120:]
        return jsonify({
            "timestamps":      [p[0] for p in pts],
            "power":           [p[1] for p in pts],
            "battery":         [p[2] for p in pts],
        })

@app.route("/api/hourly")
def api_hourly():
    with lock:
        return jsonify({
            "labels":  state["hourly_labels"],
            "energy":  [round(e, 3) for e in state["hourly_energy_wh"]],
        })

@app.route("/api/status")
def api_status():
    return jsonify({"status": "ok", "hardware": HARDWARE_MODE, "uptime": time.time()})


# ─── SSE stream (optional — dashboard uses polling) ──────────────────────────
@app.route("/api/stream")
def api_stream():
    def event_gen():
        while True:
            with lock:
                data = {
                    "voltage":     state["voltage"],
                    "current":     state["current"],
                    "power":       state["power"],
                    "battery_pct": state["battery_pct"],
                }
            yield f"data: {json.dumps(data)}\n\n"
            time.sleep(1)
    return Response(event_gen(), mimetype="text/event-stream")


# ─── Entry point ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print(
        "[INFO] Sun tracker: lat=%.4f lon=%.4f (set SOLAR_LAT / SOLAR_LON to your site)"
        % (SOLAR_LAT, SOLAR_LON)
    )
    t = threading.Thread(target=sensor_loop, daemon=True)
    t.start()
    print("[INFO] Sensor thread started.")
    print("[INFO] Open dashboard: http://<this-pi-ip>:5000/")
    app.run(host="0.0.0.0", port=5000, debug=False, threaded=True)
