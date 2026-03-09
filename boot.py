# Boot script for ESP32: delay so mpremote can connect before main() takes the serial
import time
time.sleep(5)
import run
