# Main entry for MicroPython on ESP32-S3
# IPS 1.9" 170x320 (ST7789), animations over serial "A0".."A8"

import machine
import time
from display_driver import init_display
from eyes import draw_frame, reset_eyes
from animations import launch_animation, MAX_ANIMATIONS
from serial_cmd import init_uart, read_command, send_ready

demo_mode = True
current_animation_index = 0


def main():
    global demo_mode, current_animation_index
    init_display()
    init_uart()
    # Start with "sleep" eyes, then signal ready
    from animations import sleep
    sleep()
    send_ready()
    time.sleep_ms(3000)

    while True:
        cmd = read_command()
        if cmd is not None:
            demo_mode = False
            launch_animation(cmd)
            from serial_cmd import write_line
            write_line("Executed animation: %d" % cmd)
            continue

        if demo_mode:
            launch_animation(current_animation_index)
            current_animation_index = (current_animation_index + 1) % MAX_ANIMATIONS

        time.sleep_ms(10)


if __name__ == "__main__":
    main()
