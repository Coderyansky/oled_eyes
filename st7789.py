# Minimal ST7789 driver for 170x320 (IPS 1.9") over SPI
# Uses framebuf-compatible buffer; call write_buffer() to push to display.
# Chip has 240x320 RAM; 170x320 panel uses offset (240-170)/2 = 35.

import machine
import time

# ST7789 commands
_SWRESET = 0x01
_SLPOUT = 0x11
_NORON = 0x13
_INVON = 0x21
_DISPOFF = 0x28
_DISPON = 0x29
_CASET = 0x2A
_RASET = 0x2B
_RAMWR = 0x2C
_COLMOD = 0x3A
_MADCTL = 0x36

# MADCTL bits
MADCTL_MY = 0x80
MADCTL_MX = 0x40
MADCTL_MV = 0x20
MADCTL_BGR = 0x08

# Offset for 170x320 panel (centered in 240x320 RAM)
_CGRAM_OFFSET = 35


class ST7789:
    def __init__(self, spi, width, height, dc, cs=None, rst=None, bl=None, rotation=0):
        self._spi = spi
        self._dc = dc
        self._cs = cs
        self._rst = rst
        self._bl = bl
        self._width = width
        self._height = height
        self._rotation = rotation % 4
        # Offsets so visible area matches framebuffer (rotation 0: col; rotation 1: row)
        self._colstart = _CGRAM_OFFSET if self._rotation == 0 else 0
        self._rowstart = 0 if self._rotation == 0 else _CGRAM_OFFSET
        self._dc(0)
        if self._cs is not None:
            self._cs(1)
        if self._rst is not None:
            self._rst(1)
        if self._bl is not None:
            self._bl(1)

    def _write(self, data, is_data=True):
        self._dc(1 if is_data else 0)
        if self._cs is not None:
            self._cs(0)
        if isinstance(data, (bytes, bytearray)):
            self._spi.write(data)
        else:
            self._spi.write(bytes([data]))
        if self._cs is not None:
            self._cs(1)

    def _command(self, cmd, data=None):
        self._write(cmd, is_data=False)
        if data is not None:
            self._write(data, is_data=True)

    def reset(self):
        if self._rst is None:
            return
        self._rst(0)
        time.sleep_ms(20)
        self._rst(1)
        time.sleep_ms(120)

    def init(self):
        self.reset()
        self._command(0x01)  # SWRESET
        time.sleep_ms(150)
        self._command(0x11)  # SLPOUT
        time.sleep_ms(120)
        self._command(0x3A, bytes([0x55]))  # COLMOD 16-bit
        time.sleep_ms(10)
        # MADCTL for 170x320 (rotation 0: 170 wide, 320 tall)
        madctl = MADCTL_BGR
        if self._rotation == 0:
            pass
        elif self._rotation == 1:
            madctl |= MADCTL_MV | MADCTL_MY
        elif self._rotation == 2:
            madctl |= MADCTL_MX | MADCTL_MY
        else:
            madctl |= MADCTL_MV | MADCTL_MX
        self._command(0x36, bytes([madctl]))
        self._command(0x21)  # INVON
        time.sleep_ms(10)
        self._command(0x29)  # DISPON
        time.sleep_ms(20)
        if self._bl is not None:
            self._bl(1)

    def set_window(self, x, y, w, h):
        x1 = x + self._colstart
        y1 = y + self._rowstart
        x2 = x1 + w - 1
        y2 = y1 + h - 1
        self._command(0x2A, bytes([
            (x1 >> 8) & 0xFF, x1 & 0xFF,
            (x2 >> 8) & 0xFF, x2 & 0xFF
        ]))
        self._command(0x2B, bytes([
            (y1 >> 8) & 0xFF, y1 & 0xFF,
            (y2 >> 8) & 0xFF, y2 & 0xFF
        ]))

    def write_buffer(self, buffer):
        """Send full framebuffer to display. Buffer is RGB565 (2 bytes per pixel)."""
        self.set_window(0, 0, self._width, self._height)
        self._write(0x2C, is_data=False)
        self._write(buffer, is_data=True)

    @property
    def width(self):
        return self._width

    @property
    def height(self):
        return self._height
