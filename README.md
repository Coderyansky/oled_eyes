# Refactored: MicroPython on ESP32-S3

Анимированные глаза на дисплее **IPS 1.9" 170×320 (ST7789)** и датчике **DHT11**.

## Подключение

### Дисплей ST7789 (SPI)
| Сигнал | GPIO |
|--------|------|
| GND    | GND  |
| VCC    | 3V3  |
| SCL (SCK) | 12 |
| SDA (MOSI) | 11 |
| RES (RST) | 10 |
| DC     | 9  |
| CS     | 13 |
| BLK (LED) | 14 |

### DHT11
| Сигнал | GPIO |
|--------|------|
| GND    | GND  |
| VCC    | 3V3  |
| DATA   | 16   |

## Запуск

1. Прошейте ESP32-S3 прошивкой MicroPython.
2. Скопируйте содержимое папки `refactored/` на устройство (ампи, rshell, mpremote или Thonny).
3. Запустите `main.py` (например, из REPL: `import main` затем `main.main()`, или переименуйте в `boot.py` для автозапуска).

## Управление по Serial

- Скорость: **115200** бод.
- После старта устройство выводит `READY` и через 3 секунды начинает демо (цикл анимаций).
- Команды: строка `A` + цифра 0–8 запускает анимацию и отключает демо.
  - 0 WAKEUP, 1 RESET, 2 MOVE_RIGHT_BIG, 3 MOVE_LEFT_BIG
  - 4 BLINK_LONG, 5 BLINK_SHORT, 6 HAPPY, 7 SLEEP, 8 SACCADE_RANDOM

С ПК можно использовать старый скрипт `python/example.py`, указав нужный порт (например `--port /dev/cu.usbmodem...` на macOS).

## Настройка

- **config.py** — пины, размер экрана, размеры глаз. Для другой платы измените пины SPI и при необходимости UART.
- Для ESP32-S3 с нативным USB можно переключить Serial на `usb_cdc.console`: в `main.py` после `init_uart()` вызвать `serial_cmd.set_uart(usb_cdc.console)` (и импортировать `usb_cdc`).
# oled_eyes
