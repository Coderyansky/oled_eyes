# Hardware config for ESP32-S3
# Display: IPS 1.9" 170x320 (ST7789) over SPI
# DHT11 on GPIO 16

# --- Display (ST7789), landscape (horizontal) orientation ---
DISPLAY_WIDTH = 320   # landscape: wide
DISPLAY_HEIGHT = 170

# SPI pins
PIN_LCD_SCLK = 12   # SCL (SCK)
PIN_LCD_MOSI = 11   # SDA (MOSI)
PIN_LCD_RST = 10    # RES (RST)
PIN_LCD_DC = 9      # DC
PIN_LCD_CS = 13     # CS
PIN_LCD_BL = 14     # BLK (backlight)

# --- DHT11 ---
PIN_DHT_DATA = 16

# --- Eye dimensions (for 320x170 landscape) ---
REF_EYE_HEIGHT = 60
REF_EYE_WIDTH = 60
REF_SPACE_BETWEEN_EYE = 15
REF_CORNER_RADIUS = 15

# --- Serial (USB/UART) ---
UART_BAUD = 115200
# Use UART(0) for hardware UART, or usb_cdc for native USB on ESP32-S3
