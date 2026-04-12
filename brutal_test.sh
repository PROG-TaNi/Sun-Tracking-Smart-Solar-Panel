#!/bin/bash

# ═══════════════════════════════════════════════════════════════════════════
# BRUTAL TEST SCRIPT - Solar Battery Monitor
# ═══════════════════════════════════════════════════════════════════════════
# This script will test EVERYTHING and tell you exactly what's wrong

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

PASS=0
FAIL=0

echo "═══════════════════════════════════════════════════════════════════════════"
echo "  🔥 BRUTAL TEST - Solar Battery Monitor System Check 🔥"
echo "═══════════════════════════════════════════════════════════════════════════"
echo ""

# ─── TEST 1: Check if we're on Raspberry Pi ─────────────────────────────────
echo -e "${BLUE}[TEST 1]${NC} Checking if running on Raspberry Pi..."
if [ -f /proc/device-tree/model ]; then
    MODEL=$(cat /proc/device-tree/model)
    echo -e "${GREEN}✅ PASS${NC} - Running on: $MODEL"
    ((PASS++))
else
    echo -e "${YELLOW}⚠️  WARN${NC} - Not a Raspberry Pi (or can't detect model)"
fi
echo ""

# ─── TEST 2: Check Python version ───────────────────────────────────────────
echo -e "${BLUE}[TEST 2]${NC} Checking Python version..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    echo -e "${GREEN}✅ PASS${NC} - $PYTHON_VERSION"
    ((PASS++))
else
    echo -e "${RED}❌ FAIL${NC} - Python3 not found!"
    ((FAIL++))
fi
echo ""

# ─── TEST 3: Check Python packages ──────────────────────────────────────────
echo -e "${BLUE}[TEST 3]${NC} Checking Python packages..."
PACKAGES=("flask" "flask_cors" "serial")
for pkg in "${PACKAGES[@]}"; do
    if python3 -c "import $pkg" 2>/dev/null; then
        echo -e "${GREEN}✅ PASS${NC} - $pkg installed"
        ((PASS++))
    else
        echo -e "${RED}❌ FAIL${NC} - $pkg NOT installed"
        echo "         Run: pip3 install ${pkg//_/-}"
        ((FAIL++))
    fi
done
echo ""

# ─── TEST 4: Check project files ────────────────────────────────────────────
echo -e "${BLUE}[TEST 4]${NC} Checking project files..."
FILES=("app.py" "index.html" "grove_lcd.py")
for file in "${FILES[@]}"; do
    if [ -f "$file" ]; then
        SIZE=$(stat -f%z "$file" 2>/dev/null || stat -c%s "$file" 2>/dev/null)
        echo -e "${GREEN}✅ PASS${NC} - $file exists (${SIZE} bytes)"
        ((PASS++))
    else
        echo -e "${RED}❌ FAIL${NC} - $file NOT found!"
        ((FAIL++))
    fi
done
echo ""

# ─── TEST 5: Check Arduino connection ───────────────────────────────────────
echo -e "${BLUE}[TEST 5]${NC} Checking Arduino connection..."
ARDUINO_PORT=""
if [ -e /dev/ttyACM0 ]; then
    ARDUINO_PORT="/dev/ttyACM0"
    echo -e "${GREEN}✅ PASS${NC} - Arduino found on /dev/ttyACM0"
    ((PASS++))
elif [ -e /dev/ttyUSB0 ]; then
    ARDUINO_PORT="/dev/ttyUSB0"
    echo -e "${GREEN}✅ PASS${NC} - Arduino found on /dev/ttyUSB0"
    ((PASS++))
else
    echo -e "${RED}❌ FAIL${NC} - Arduino NOT found!"
    echo "         Connect Arduino via USB and try again"
    ((FAIL++))
fi
echo ""

# ─── TEST 6: Check serial port permissions ──────────────────────────────────
echo -e "${BLUE}[TEST 6]${NC} Checking serial port permissions..."
if groups | grep -q dialout; then
    echo -e "${GREEN}✅ PASS${NC} - User is in 'dialout' group"
    ((PASS++))
else
    echo -e "${RED}❌ FAIL${NC} - User NOT in 'dialout' group"
    echo "         Run: sudo usermod -a -G dialout \$USER"
    echo "         Then logout and login again"
    ((FAIL++))
fi
echo ""

# ─── TEST 7: Test Arduino data transmission ─────────────────────────────────
if [ -n "$ARDUINO_PORT" ]; then
    echo -e "${BLUE}[TEST 7]${NC} Testing Arduino data transmission..."
    echo "         Reading 3 lines from Arduino (may take 3 seconds)..."
    
    DATA=$(timeout 5 head -n 3 "$ARDUINO_PORT" 2>/dev/null)
    
    if [ -n "$DATA" ]; then
        echo -e "${GREEN}✅ PASS${NC} - Arduino is sending data:"
        echo "$DATA" | while IFS= read -r line; do
            echo "         $line"
        done
        ((PASS++))
        
        # Check if data format is correct
        if echo "$DATA" | grep -q "^[0-9]*\.[0-9]*,[0-9]*\.[0-9]*$"; then
            echo -e "${GREEN}✅ PASS${NC} - Data format is correct (voltage,current)"
            ((PASS++))
        else
            echo -e "${YELLOW}⚠️  WARN${NC} - Data format may be incorrect"
            echo "         Expected: voltage,current (e.g., 12.450,2.340)"
        fi
    else
        echo -e "${RED}❌ FAIL${NC} - Cannot read data from Arduino"
        echo "         Check: 1) Arduino code uploaded"
        echo "                2) Correct baud rate (9600)"
        echo "                3) USB cable is data cable (not charge-only)"
        ((FAIL++))
    fi
else
    echo -e "${BLUE}[TEST 7]${NC} Skipping Arduino data test (no Arduino found)"
fi
echo ""

# ─── TEST 8: Check I2C for Grove LCD (optional) ─────────────────────────────
echo -e "${BLUE}[TEST 8]${NC} Checking I2C for Grove LCD (optional)..."
if command -v i2cdetect &> /dev/null; then
    if i2cdetect -y 1 2>/dev/null | grep -q "3e\|62\|30"; then
        echo -e "${GREEN}✅ PASS${NC} - I2C devices detected (Grove LCD may be connected)"
        ((PASS++))
    else
        echo -e "${YELLOW}⚠️  SKIP${NC} - No I2C devices found (Grove LCD not connected)"
    fi
else
    echo -e "${YELLOW}⚠️  SKIP${NC} - i2c-tools not installed (optional)"
fi
echo ""

# ─── TEST 9: Check network connectivity ─────────────────────────────────────
echo -e "${BLUE}[TEST 9]${NC} Checking network connectivity..."
IP=$(hostname -I | awk '{print $1}')
if [ -n "$IP" ]; then
    echo -e "${GREEN}✅ PASS${NC} - Network connected"
    echo "         IP Address: $IP"
    echo "         Dashboard will be at: http://$IP:5000"
    ((PASS++))
else
    echo -e "${YELLOW}⚠️  WARN${NC} - No network connection detected"
    echo "         Dashboard will only work locally"
fi
echo ""

# ─── TEST 10: Test Flask app startup ────────────────────────────────────────
echo -e "${BLUE}[TEST 10]${NC} Testing Flask app startup..."
if [ -f "app.py" ]; then
    # Try to import and check for syntax errors
    if python3 -c "import app" 2>/dev/null; then
        echo -e "${GREEN}✅ PASS${NC} - app.py has no syntax errors"
        ((PASS++))
    else
        echo -e "${RED}❌ FAIL${NC} - app.py has syntax errors"
        python3 -c "import app" 2>&1 | head -n 5
        ((FAIL++))
    fi
else
    echo -e "${RED}❌ FAIL${NC} - app.py not found"
    ((FAIL++))
fi
echo ""

# ─── FINAL RESULTS ───────────────────────────────────────────────────────────
echo "═══════════════════════════════════════════════════════════════════════════"
echo "  📊 TEST RESULTS"
echo "═══════════════════════════════════════════════════════════════════════════"
echo ""
echo -e "${GREEN}✅ PASSED: $PASS${NC}"
echo -e "${RED}❌ FAILED: $FAIL${NC}"
echo ""

# ─── VERDICT ─────────────────────────────────────────────────────────────────
if [ $FAIL -eq 0 ]; then
    echo "═══════════════════════════════════════════════════════════════════════════"
    echo -e "${GREEN}  🎉 ALL TESTS PASSED! System is ready to run! 🎉${NC}"
    echo "═══════════════════════════════════════════════════════════════════════════"
    echo ""
    echo "To start the dashboard, run:"
    echo ""
    if [ -n "$ARDUINO_PORT" ]; then
        echo -e "${BLUE}HARDWARE_MODE=1 ARDUINO_PORT=$ARDUINO_PORT python3 app.py${NC}"
    else
        echo -e "${BLUE}python3 app.py${NC}"
    fi
    echo ""
    exit 0
else
    echo "═══════════════════════════════════════════════════════════════════════════"
    echo -e "${RED}  ⚠️  SOME TESTS FAILED - Fix the issues above ⚠️${NC}"
    echo "═══════════════════════════════════════════════════════════════════════════"
    echo ""
    echo "Common fixes:"
    echo "1. Install packages: pip3 install flask flask-cors pyserial smbus2"
    echo "2. Connect Arduino via USB"
    echo "3. Add user to dialout: sudo usermod -a -G dialout \$USER"
    echo "4. Upload Arduino code (arduino_combined_tracker_monitor.ino)"
    echo ""
    exit 1
fi
