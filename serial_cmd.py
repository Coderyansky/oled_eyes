# Serial command parser: "A0".."A8" to trigger animations

import machine
from config import UART_BAUD
from animations import launch_animation, MAX_ANIMATIONS

# UART(0) = first hardware UART (often connected to USB-UART chip on dev boards)
# For ESP32-S3 native USB use: import usb_cdc; serial_cmd.set_uart(usb_cdc.console)
_uart = None


def init_uart():
    global _uart
    # ESP32-S3 native USB: use USB CDC console to avoid conflict with REPL (UART0)
    try:
        import usb_cdc
        _uart = usb_cdc.console
        return _uart
    except ImportError:
        pass
    try:
        _uart = machine.UART(0, baudrate=UART_BAUD)
        return _uart
    except Exception:
        pass
    _uart = None  # run without serial commands (e.g. when REPL uses UART0)
    return _uart


def set_uart(uart):
    """Use a custom UART (e.g. usb_cdc.console for native USB)."""
    global _uart
    _uart = uart


def read_command():
    """
    Non-blocking: read one command from serial if available.
    Command format: 'A' or 'a' followed by digit, e.g. A3.
    Returns animation index (0..8) or None.
    """
    if _uart is None:
        return None
    if _uart.any() == 0:
        return None
    first = _uart.read(1)
    if first is None:
        return None
    c = first[0] if isinstance(first, (bytes, bytearray)) else first
    if c not in (ord('A'), ord('a')):
        return None
    # Read digits
    buf = []
    while _uart.any():
        b = _uart.read(1)
        if b is None:
            break
        d = b[0] if isinstance(b, (bytes, bytearray)) else b
        if 0x30 <= d <= 0x39:  # '0'..'9'
            buf.append(d - 0x30)
        else:
            break
    if not buf:
        return None
    num = 0
    for d in buf:
        num = num * 10 + d
    if num < MAX_ANIMATIONS:
        return num
    return None


def send_ready():
    if _uart is not None:
        try:
            _uart.write("READY\n")
        except Exception:
            pass


def write_line(msg):
    if _uart is not None:
        try:
            _uart.write(msg + "\n")
        except Exception:
            pass
