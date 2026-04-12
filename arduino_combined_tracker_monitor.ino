/*
 * Combined Solar Tracker + Battery Monitor
 * =========================================
 * Original: Solar tracking with servo using LDR sensors on A0, A1
 * Added: Battery voltage and current monitoring on A2, A3
 * 
 * Hardware:
 * - Solar Tracker: LDR sensors on A0, A1, Servo on pin 10, Calibration switch on pin 2
 * - Battery Monitor: Current sensor on A2, Voltage sensor on A3
 * - Serial output: Sends voltage,current data to Raspberry Pi
 */

#include <EEPROM.h>
#include <Servo.h>

// ─── Solar Tracker Variables (Original Code) ─────────────────────────────────
Servo myservo;
int sensor1 = A1;              // LDR sensor 1
int sensor2 = A0;              // LDR sensor 2
int calswitch = 2;             // Calibration switch
int val1;
int val2;
int pos = 0;
int error;
int state;

// ─── Battery Monitor Variables (New Addition) ────────────────────────────────
const int CURRENT_PIN = A2;           // Hall effect sensor (ACS712)
const int VOLTAGE_PIN = A3;           // Voltage sensor module

// Current sensor calibration (ACS712)
// ACS712-5A:  sensitivity = 0.185 V/A, zero current = 2.5V
// ACS712-20A: sensitivity = 0.100 V/A, zero current = 2.5V
// ACS712-30A: sensitivity = 0.066 V/A, zero current = 2.5V
const float ACS_SENSITIVITY = 0.185;  // Change based on your sensor model
const float ACS_ZERO_CURRENT = 2.5;   // Voltage at zero current

// Voltage sensor calibration
const float VOLTAGE_RATIO = 5.0;      // Voltage divider ratio (adjust after calibration)

// ADC reference voltage (Arduino UNO uses 5V)
const float ADC_REF_VOLTAGE = 5.0;
const int ADC_RESOLUTION = 1024;      // 10-bit ADC

// Sampling configuration
const unsigned long MONITOR_INTERVAL = 1000;  // Send battery data every 1000ms (1 second)
const int NUM_SAMPLES = 10;                   // Average 10 readings per transmission

unsigned long lastMonitorTime = 0;

// ─── Setup ───────────────────────────────────────────────────────────────────
void setup() {
  // Original solar tracker setup
  pinMode(sensor1, INPUT);
  pinMode(sensor2, INPUT);
  pinMode(calswitch, INPUT);
  myservo.attach(10);
  
  // Battery monitor setup
  Serial.begin(9600);                 // Serial communication with Raspberry Pi
  analogReference(DEFAULT);           // 5V reference
  
  // Send startup message
  Serial.println("ARDUINO_READY");
  delay(100);
}

// ─── Main Loop ───────────────────────────────────────────────────────────────
void loop() {
  // ═══ ORIGINAL SOLAR TRACKER CODE (UNCHANGED) ═══════════════════════════════
  if (digitalRead(calswitch) == 0) {
    // Calibration mode
    myservo.detach();
    val1 = analogRead(sensor1);
    val2 = analogRead(sensor2);
    
    if (val1 > val2) {
      error = val1 - val2;
      state = 0;
    } else {
      error = val2 - val1;
      state = 1;
    }
    
    EEPROM.write(0, error);
    EEPROM.write(1, state);
    delay(1000);
  } else {
    // Tracking mode
    myservo.attach(10);
    val1 = analogRead(sensor1);
    val2 = analogRead(sensor2);
    state = EEPROM.read(1);
    error = EEPROM.read(0);
    
    if (state == 0) {
      val1 = val1 - error;
    } else {
      val2 = val2 - error;
    }
    
    if (val1 - val2 > 4) {
      myservo.write(pos);
      pos = pos - 1;
      delay(10);
    } else if (val2 - val1 > 4) {
      myservo.write(pos);
      pos = pos + 1;
      delay(10);
    } else {
      myservo.write(pos);
    }
    
    if (pos > 90) {
      pos = 90;
    } else if (pos < 0) {
      pos = 0;
    }
  }
  
  // ═══ NEW BATTERY MONITOR CODE ═════════════════════════════════════════════
  // Send battery data at specified interval (non-blocking)
  unsigned long currentTime = millis();
  if (currentTime - lastMonitorTime >= MONITOR_INTERVAL) {
    lastMonitorTime = currentTime;
    
    // Read voltage and current
    float voltage = readVoltage();
    float current = readCurrent();
    
    // Send data in CSV format: VOLTAGE,CURRENT
    Serial.print(voltage, 3);         // 3 decimal places
    Serial.print(",");
    Serial.println(current, 3);       // 3 decimal places
  }
}

// ─── Read Voltage ────────────────────────────────────────────────────────────
float readVoltage() {
  long sum = 0;
  
  // Take multiple samples and average
  for (int i = 0; i < NUM_SAMPLES; i++) {
    sum += analogRead(VOLTAGE_PIN);
    delay(2);                         // Small delay between readings
  }
  
  float avgReading = sum / (float)NUM_SAMPLES;
  
  // Convert ADC reading to voltage
  float sensorVoltage = (avgReading / ADC_RESOLUTION) * ADC_REF_VOLTAGE;
  
  // Apply voltage divider ratio to get actual battery voltage
  float batteryVoltage = sensorVoltage * VOLTAGE_RATIO;
  
  // Ensure non-negative
  if (batteryVoltage < 0) batteryVoltage = 0;
  
  return batteryVoltage;
}

// ─── Read Current ────────────────────────────────────────────────────────────
float readCurrent() {
  long sum = 0;
  
  // Take multiple samples and average
  for (int i = 0; i < NUM_SAMPLES; i++) {
    sum += analogRead(CURRENT_PIN);
    delay(2);                         // Small delay between readings
  }
  
  float avgReading = sum / (float)NUM_SAMPLES;
  
  // Convert ADC reading to voltage
  float sensorVoltage = (avgReading / ADC_RESOLUTION) * ADC_REF_VOLTAGE;
  
  // Calculate current using ACS712 formula
  // Current = (Vout - Vzero) / Sensitivity
  float current = (sensorVoltage - ACS_ZERO_CURRENT) / ACS_SENSITIVITY;
  
  // Ensure non-negative (we only measure charging current)
  if (current < 0) current = 0;
  
  return current;
}
