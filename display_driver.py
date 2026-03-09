# Display wrapper: ST7789 170x320 + framebuf with fill_round_rect and fill_triangle

import machine
import framebuf
from config import (
    DISPLAY_WIDTH,
    DISPLAY_HEIGHT,
    PIN_LCD_SCLK,
    PIN_LCD_MOSI,
    PIN_LCD_RST,
    PIN_LCD_DC,
    PIN_LCD_CS,
    PIN_LCD_BL,
)

# RGB565 colors
COLOR_BLACK = 0x0000
COLOR_WHITE = 0xFFFF

# Global display, framebuf and buffer (set by init_display())
_display = None
_fb = None
_buf = None


def _make_display():
    spi = machine.SPI(
        1,
        baudrate=40_000_000,
        polarity=0,
        phase=0,
        sck=machine.Pin(PIN_LCD_SCLK),
        mosi=machine.Pin(PIN_LCD_MOSI),
    )
    dc = machine.Pin(PIN_LCD_DC, machine.Pin.OUT)
    cs = machine.Pin(PIN_LCD_CS, machine.Pin.OUT)
    rst = machine.Pin(PIN_LCD_RST, machine.Pin.OUT)
    bl = machine.Pin(PIN_LCD_BL, machine.Pin.OUT)
    from st7789 import ST7789
    disp = ST7789(spi, DISPLAY_WIDTH, DISPLAY_HEIGHT, dc, cs=cs, rst=rst, bl=bl, rotation=1)
    disp.init()
    return disp


def _fill_quarter_circle(fb, cx, cy, r, color, quadrant):
    """Quadrant: 0=top-left, 1=top-right, 2=bottom-right, 3=bottom-left."""
    for dy in range(r):
        for dx in range(r):
            if dx * dx + dy * dy <= r * r:
                if quadrant == 0:
                    px, py = cx - 1 - dx, cy - 1 - dy
                elif quadrant == 1:
                    px, py = cx + dx, cy - 1 - dy
                elif quadrant == 2:
                    px, py = cx + dx, cy + dy
                else:
                    px, py = cx - 1 - dx, cy + dy
                if 0 <= px < DISPLAY_WIDTH and 0 <= py < DISPLAY_HEIGHT:
                    fb.pixel(px, py, color)


def fill_round_rect(fb, x, y, w, h, r, color):
    r = max(0, min(r, w // 2 - 1, h // 2 - 1))
    # Center rects
    fb.fill_rect(x + r, y, w - 2 * r, h, color)
    fb.fill_rect(x, y + r, r, h - 2 * r, color)
    fb.fill_rect(x + w - r, y + r, r, h - 2 * r, color)
    # Corners
    _fill_quarter_circle(fb, x + r, y + r, r, color, 0)
    _fill_quarter_circle(fb, x + w - r, y + r, r, color, 1)
    _fill_quarter_circle(fb, x + w - r, y + h - r, r, color, 2)
    _fill_quarter_circle(fb, x + r, y + h - r, r, color, 3)


def fill_triangle(fb, x0, y0, x1, y1, x2, y2, color):
    """Scanline fill for triangle."""
    xs = [x0, x1, x2]
    ys = [y0, y1, y2]
    # Sort by y
    if ys[0] > ys[1]:
        xs[0], xs[1] = xs[1], xs[0]
        ys[0], ys[1] = ys[1], ys[0]
    if ys[0] > ys[2]:
        xs[0], xs[2] = xs[2], xs[0]
        ys[0], ys[2] = ys[2], ys[0]
    if ys[1] > ys[2]:
        xs[1], xs[2] = xs[2], xs[1]
        ys[1], ys[2] = ys[2], ys[1]
    y_min, y_mid, y_max = ys[0], ys[1], ys[2]
    x_min, x_mid, x_max = xs[0], xs[1], xs[2]
    for y in range(y_min, y_max + 1):
        if y <= y_mid:
            if y_mid != y_min:
                t = (y - y_min) / (y_mid - y_min)
                x_a = x_min + t * (x_mid - x_min)
            else:
                x_a = x_min
            if y_max != y_min:
                t = (y - y_min) / (y_max - y_min)
                x_b = x_min + t * (x_max - x_min)
            else:
                x_b = x_min
        else:
            if y_max != y_mid:
                t = (y - y_mid) / (y_max - y_mid)
                x_a = x_mid + t * (x_max - x_mid)
            else:
                x_a = x_mid
            if y_max != y_min:
                t = (y - y_min) / (y_max - y_min)
                x_b = x_min + t * (x_max - x_min)
            else:
                x_b = x_min
        ix_a, ix_b = int(round(x_a)), int(round(x_b))
        if ix_a > ix_b:
            ix_a, ix_b = ix_b, ix_a
        for x in range(ix_a, ix_b + 1):
            if 0 <= x < DISPLAY_WIDTH and 0 <= y < DISPLAY_HEIGHT:
                fb.pixel(x, y, color)


def init_display():
    global _display, _fb, _buf
    _display = _make_display()
    _buf = bytearray(DISPLAY_WIDTH * DISPLAY_HEIGHT * 2)
    _fb = framebuf.FrameBuffer(_buf, DISPLAY_WIDTH, DISPLAY_HEIGHT, framebuf.RGB565)
    return _fb


def get_fb():
    return _fb


def clear_display(color=COLOR_BLACK):
    _fb.fill(color)


def update_display():
    _display.write_buffer(_buf)


def draw_filled_round_rect(x, y, w, h, r, color):
    fill_round_rect(_fb, x, y, w, h, r, color)


def draw_filled_triangle(x0, y0, x1, y1, x2, y2, color):
    fill_triangle(_fb, x0, y0, x1, y1, x2, y2, color)
