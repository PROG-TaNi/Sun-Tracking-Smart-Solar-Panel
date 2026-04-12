# Sensor Calibration Guide

Quick reference for calibrating your voltage and current sensors for accurate readings.

---

## 🎯 Why Calibrate?

Sensors have manufacturing tolerances and component variations. Calibration ensures your readings match actual values measured by a multimeter.

---

## 🔋 Voltage Sensor Calibration

### What You Need
- Digital multimeter
- Your battery (charged to any level)
- Arduino connected and running

### Steps

1. **Measure Actual Voltage**
   ```
   - Set multimeter to DC voltage mode
   - Connect multimeter probes to battery terminals
   - Red probe → Battery positive (+)
   - Black probe → Battery negative (-)
   - Note the reading (e.g., 12.45V)
   ```

2. **Read Arduino Value**
   ```
   - Open Arduino Serial Monitor (9600 baud)
   - Look at the first number (voltage)
   - Example output: "11.80,1.23"
   - Voltage reading: 11.80V
   ```

3. **Calculate Correction Factor**
   ```
   Correction Factor = Actual Voltage / Arduino Reading
   
   Example:
   Actual = 12.45V (multimeter)
   Arduino = 11.80V (serial monitor)
   Correction = 12.45 / 11.80 = 1.055
   ```

4. **Update Arduino Code**
   
   Open `arduino_sensor_reader.ino` and find this line:
   ```cpp
   const float VOLTAGE_RATIO = 5.0;
   ```
   
   Multiply by your correction factor:
   ```cpp
   const float VOLTAGE_RATIO = 5.0 * 1.055;  // = 5.275
   ```
   
   Or directly:
   ```cpp
   const float VOLTAGE_RATIO = 5.275;
   ```

5. **Upload and Verify**
   ```
   - Upload the modified code to Arduino
   - Check Serial Monitor again
   - Arduino reading should now match multimeter
   - If still off, repeat the process
   ```

### Voltage Calibration Table

| Multimeter | Arduino Before | Correction | New Ratio |
|------------|----------------|------------|-----------|
| 12.00V | 11.50V | 1.043 | 5.217 |
| 12.45V | 11.80V | 1.055 | 5.275 |
| 13.00V | 12.80V | 1.016 | 5.078 |
| 12.60V | 13.00V | 0.969 | 4.846 |

---

## ⚡ Current Sensor Calibration (ACS712)

### Part 1: Zero Current Calibration

This ensures the sensor reads 0A when no current is flowing.

1. **Disconnect All Loads**
   ```
   - Turn off or disconnect all devices drawing power
   - No current should be flowing through the sensor
   - Battery can remain connected
   ```

2. **Measure Zero Point**
   
   **Method A: Using Multimeter**
   ```
   - Set multimeter to DC voltage mode (0-5V range)
   - Measure voltage on Arduino A0 pin
   - Should read approximately 2.5V
   - Note the exact value (e.g., 2.48V)
   ```
   
   **Method B: Using Arduino Serial**
   ```
   - Temporarily modify Arduino code to print raw voltage
   - Add this in loop() before calculations:
     Serial.print("Raw A0 voltage: ");
     Serial.println((analogRead(CURRENT_PIN) / 1024.0) * 5.0);
   - Upload and check Serial Monitor
   - Note the voltage (e.g., 2.52V)
   ```

3. **Update Zero Current Value**
   
   In `arduino_sensor_reader.ino`:
   ```cpp
   const float ACS_ZERO_CURRENT = 2.5;  // Change to your measured value
   ```
   
   Example:
   ```cpp
   const float ACS_ZERO_CURRENT = 2.48;  // If you measured 2.48V
   ```

### Part 2: Sensitivity Calibration

Ensure you're using the correct sensitivity for your ACS712 model.

1. **Identify Your Sensor Model**
   ```
   Look at the chip marking:
   - ACS712ELCTR-05B → 5A model
   - ACS712ELCTR-20A → 20A model
   - ACS712ELCTR-30A → 30A model
   ```

2. **Set Correct Sensitivity**
   
   In `arduino_sensor_reader.ino`:
   ```cpp
   // For ACS712-5A (most common for small systems)
   const float ACS_SENSITIVITY = 0.185;  // 185 mV/A
   
   // For ACS712-20A (medium current)
   const float ACS_SENSITIVITY = 0.100;  // 100 mV/A
   
   // For ACS712-30A (high current)
   const float ACS_SENSITIVITY = 0.066;  // 66 mV/A
   ```

### Part 3: Current Reading Verification

Verify accuracy with a known load.

1. **Connect a Known Load**
   ```
   Examples:
   - 12V LED strip: ~1-2A
   - 12V fan: ~0.5A
   - 12V light bulb: Calculate from wattage (W/V = A)
   ```

2. **Calculate Expected Current**
   ```
   If you know the load power:
   Current (A) = Power (W) / Voltage (V)
   
   Example:
   12W LED strip at 12V
   Current = 12W / 12V = 1.0A
   ```

3. **Compare Readings**
   ```
   - Check Arduino Serial Monitor
   - Second number is current (e.g., "12.45,0.95")
   - Should be close to expected value
   - Small differences (±10%) are normal
   ```

4. **Fine-Tune if Needed**
   
   If readings are consistently off:
   ```cpp
   // If Arduino reads 0.85A but actual is 1.0A:
   // Correction = 1.0 / 0.85 = 1.176
   
   const float ACS_SENSITIVITY = 0.185 / 1.176;  // = 0.157
   ```

### Current Sensor Troubleshooting

**Problem: Current always reads zero**
- Check sensor is in series with load
- Verify load is actually on and drawing current
- Check sensor polarity (current flows IN → OUT)
- Measure voltage on A0 pin (should change with load)

**Problem: Negative current readings**
- Sensor is backwards (swap IN and OUT connections)
- Or adjust zero point:
  ```cpp
  const float ACS_ZERO_CURRENT = 2.5;  // Increase this value
  ```

**Problem: Readings are very noisy**
- Add 0.1µF capacitor between A0 and GND
- Increase averaging:
  ```cpp
  const int NUM_SAMPLES = 20;  // Increase from 10
  ```
- Keep sensor wires short and away from power cables

---

## 🔬 Advanced Calibration

### Multi-Point Voltage Calibration

For best accuracy across the full voltage range:

1. **Test at Multiple Voltages**
   ```
   Measure at different battery charge levels:
   - Fully charged (e.g., 12.6V)
   - Mid-level (e.g., 12.2V)
   - Low (e.g., 11.5V)
   ```

2. **Calculate Average Correction**
   ```
   Test 1: 12.60V actual / 12.00V Arduino = 1.050
   Test 2: 12.20V actual / 11.65V Arduino = 1.047
   Test 3: 11.50V actual / 10.95V Arduino = 1.050
   
   Average correction = (1.050 + 1.047 + 1.050) / 3 = 1.049
   ```

3. **Apply Average Correction**
   ```cpp
   const float VOLTAGE_RATIO = 5.0 * 1.049;  // = 5.245
   ```

### Multi-Point Current Calibration

Test with different load levels:

1. **Test with Multiple Loads**
   ```
   Load 1: 1A (expected) → 0.95A (Arduino)
   Load 2: 2A (expected) → 1.88A (Arduino)
   Load 3: 3A (expected) → 2.85A (Arduino)
   ```

2. **Calculate Correction**
   ```
   Test 1: 1.0 / 0.95 = 1.053
   Test 2: 2.0 / 1.88 = 1.064
   Test 3: 3.0 / 2.85 = 1.053
   
   Average = 1.057
   ```

3. **Apply Correction**
   ```cpp
   const float ACS_SENSITIVITY = 0.185 / 1.057;  // = 0.175
   ```

---

## 📊 Calibration Worksheet

Use this template to record your calibration values:

```
VOLTAGE SENSOR CALIBRATION
==========================
Date: _______________
Multimeter Model: _______________

Test 1:
  Multimeter reading: _______ V
  Arduino reading:    _______ V
  Correction factor:  _______

Test 2:
  Multimeter reading: _______ V
  Arduino reading:    _______ V
  Correction factor:  _______

Test 3:
  Multimeter reading: _______ V
  Arduino reading:    _______ V
  Correction factor:  _______

Average correction: _______
New VOLTAGE_RATIO: _______


CURRENT SENSOR CALIBRATION
===========================
Date: _______________
ACS712 Model: ACS712-____A

Zero Current Test:
  Raw A0 voltage: _______ V
  New ACS_ZERO_CURRENT: _______

Sensitivity: _______ (based on model)

Load Test 1:
  Expected current: _______ A
  Arduino reading:  _______ A
  Correction:       _______

Load Test 2:
  Expected current: _______ A
  Arduino reading:  _______ A
  Correction:       _______

Average correction: _______
New ACS_SENSITIVITY: _______
```

---

## ✅ Calibration Checklist

Before you start:
- [ ] Multimeter with fresh battery
- [ ] Arduino connected and running
- [ ] Serial Monitor open (9600 baud)
- [ ] Battery at stable voltage
- [ ] Safe working area

Voltage calibration:
- [ ] Measured actual voltage with multimeter
- [ ] Recorded Arduino reading
- [ ] Calculated correction factor
- [ ] Updated VOLTAGE_RATIO in code
- [ ] Uploaded and verified

Current calibration:
- [ ] Identified ACS712 model
- [ ] Set correct sensitivity value
- [ ] Measured zero current voltage
- [ ] Updated ACS_ZERO_CURRENT
- [ ] Tested with known load
- [ ] Verified readings are accurate

Final verification:
- [ ] Voltage matches multimeter (±0.1V)
- [ ] Current matches expected (±10%)
- [ ] No negative readings
- [ ] Readings are stable (not jumping)
- [ ] Documented calibration values

---

## 🎓 Tips for Accurate Calibration

1. **Use a Quality Multimeter**
   - Auto-ranging digital multimeter recommended
   - Check multimeter battery
   - Verify multimeter accuracy with known voltage source

2. **Stable Conditions**
   - Let system warm up for 5 minutes
   - Avoid calibrating in extreme temperatures
   - Keep battery voltage stable during tests

3. **Multiple Measurements**
   - Take 3-5 readings and average them
   - Wait 10 seconds between readings
   - Discard outliers

4. **Document Everything**
   - Record all measurements
   - Note date and conditions
   - Keep calibration history
   - Re-calibrate every 6 months

5. **Safety First**
   - Work with low voltages when possible
   - Double-check polarity
   - Use insulated tools
   - Disconnect power when making changes

---

## 🔄 When to Re-Calibrate

Re-calibrate your sensors if:
- Readings seem inaccurate
- After 6 months of use
- After temperature extremes
- After physical shock or drop
- When replacing sensors
- When changing battery type

---

**Calibration complete! Your system should now provide accurate readings. 🎯**
