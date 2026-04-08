"""
Grove – LCD RGB Backlight (I2C), DexterInd / Seeed-compatible protocol.
Share the Pi I2C bus with ADS1115: SDA → Pin 3, SCL → Pin 5 (+ 3.3 V, GND).

LCD is usually 0x3E. RGB chip: V4.x → 0x62, V5.x → 0x30. Auto-detects unless
GROVE_RGB_ADDR is set (e.g. export GROVE_RGB_ADDR=0x30).
"""

from __future__ import annotations

import os
import time

LCD_ADDR = 0x3E


def _open_bus():
    try:
        import smbus  # type: ignore

        return smbus.SMBus(1)
    except ImportError:
        pass
    try:
        import smbus2

        return smbus2.SMBus(1)
    except ImportError as e:
        raise ImportError(
            "Install an I2C SMBus module in this environment, e.g. "
            "`pip install smbus2` (venv) or `sudo apt install python3-smbus` (system Python)."
        ) from e


def _rgb_addr_from_env() -> int | None:
    raw = os.environ.get("GROVE_RGB_ADDR", "").strip()
    if not raw:
        return None
    return int(raw, 16) if raw.lower().startswith("0x") else int(raw, 0)


class GroveRgbLcd:
    def __init__(self) -> None:
        self.bus = _open_bus()
        explicit = _rgb_addr_from_env()
        self.rgb_addr = explicit if explicit is not None else self._detect_rgb_addr()

    def _set_rgb_at(self, addr: int, r: int, g: int, b: int) -> None:
        self.bus.write_byte_data(addr, 0, 0)
        self.bus.write_byte_data(addr, 1, 0)
        self.bus.write_byte_data(addr, 0x08, 0xAA)
        self.bus.write_byte_data(addr, 4, r & 0xFF)
        self.bus.write_byte_data(addr, 3, g & 0xFF)
        self.bus.write_byte_data(addr, 2, b & 0xFF)

    def _detect_rgb_addr(self) -> int:
        for addr in (0x62, 0x30):
            try:
                self._set_rgb_at(addr, 0, 96, 48)
                return addr
            except OSError:
                continue
        return 0x62

    def set_rgb(self, r: int, g: int, b: int) -> None:
        self._set_rgb_at(self.rgb_addr, r, g, b)

    def _text_command(self, cmd: int) -> None:
        self.bus.write_byte_data(LCD_ADDR, 0x80, cmd)

    def set_text(self, text: str) -> None:
        self._text_command(0x01)
        time.sleep(0.05)
        self._text_command(0x08 | 0x04)
        self._text_command(0x28)
        time.sleep(0.05)
        count, row = 0, 0
        for c in text:
            if c == "\n" or count == 16:
                count, row = 0, row + 1
                if row == 2:
                    break
                self._text_command(0xC0)
                if c == "\n":
                    continue
            count += 1
            self.bus.write_byte_data(LCD_ADDR, 0x40, ord(c))

    def set_text_norefresh(self, text: str) -> None:
        self._text_command(0x02)
        time.sleep(0.05)
        self._text_command(0x08 | 0x04)
        self._text_command(0x28)
        time.sleep(0.05)
        while len(text) < 32:
            text += " "
        count, row = 0, 0
        for c in text:
            if c == "\n" or count == 16:
                count, row = 0, row + 1
                if row == 2:
                    break
                self._text_command(0xC0)
                if c == "\n":
                    continue
            count += 1
            self.bus.write_byte_data(LCD_ADDR, 0x40, ord(c))
