/*
 * Solar Battery Monitor - Arduino UNO Sensor Reader
 * =================================================
 * Reads real voltage and current sensors, sends data to Raspberry Pi via Serial
 * 
 * Hardware:
 * - Arduino UNO
 * - Hall Effect Current Sensor (e.g., ACS712 5A/20A/30A)
 * - Voltage Sensor Module (e.g., 0-25V voltage divider module)
 * - Battery to monitor
 * 
 * Connections:
 * - Current Sensor OUT → Arduino A0
 * - Voltage Sensor OUT → Arduino A1
 * - Sensors VCC → Arduino 5V
 * - Sensors GND → Arduino GND
 * - Arduino USB → Raspberry Pi USB port
 */

// ─── Configuration ───────────────────────────────────────────────────────────
const int CURRENT_PIN = A0;           // Hall effect sensor analog pin
const int VOLTAGE_PIN = A1;           // Voltage sensor analog pin

// Current sensor calibration (ACS712)
// ACS712-5A:  sensitivity = 0.185 V/A, zero current = 2.5V
// ACS712-20A: sensitivity = 0.100 V/A, zero current = 2.5V
// ACS712-30A: sensitivity = 0.066 V/A, zero current = 2.5V
const float ACS_SENSITIVITY = 0.185;  // Change based on your sensor model
const float ACS_ZERO_CURRENT = 2.5;   // Voltage at zero current

// Voltage sensor calibration
// Most modules use a 5:1 divider (can measure up to 25V)
// Adjust this ratio based on your specific module
const float VOLTAGE_RATIO = 5.0;      // Multiply ADC voltage by this

// ADC reference voltage (Arduino UNO uses 5V)
const float ADC_REF_VOLTAGE = 5.0;
const int ADC_RESOLUTION = 1024;      // 10-bit ADC

// Sampling configuration
const int SAMPLE_RATE = 1000;         // Send data every 1000ms (1 second)
const int NUM_SAMPLES = 10;           // Average 10 readings per transmission

// ─── Global Variables ────────────────────────────────────────────────────────
unsigned long lastSendTime = 0;

// ─── Setup ───────────────────────────────────────────────────────────────────
void setup() {
  Serial.begin(9600);                 // Match this baud rate in Raspberry Pi
  
  // Set analog reference to default (5V on UNO)
  analogReference(DEFAULT);
  
  // Wait for serial connection
  while (!Serial) {
    ; // Wait for serial port to connect
  }
  
  // Send startup message
  Serial.println("ARDUINO_READY");
  delay(100);
}

// ─── Main Loop ───────────────────────────────────────────────────────────────
void loop() {
  unsigned long currentTime = millis();
  
  // Send data at specified interval
  if (currentTime - lastSendTime >= SAMPLE_RATE) {
    lastSendTime = currentTime;
    
    // Read and average multiple samples for stability
    float voltage = readVoltage();
    float current = readCurrent();
    
    // Send data in CSV format: VOLTAGE,CURRENT
    // Format: V,A (e.g., "12.45,2.34")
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
