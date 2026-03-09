# Eye animations (ported from control_display.ino)

import time
import urandom
from config import REF_EYE_HEIGHT, REF_EYE_WIDTH, REF_CORNER_RADIUS
from eyes import (
    left_eye,
    right_eye,
    corner_radius,
    draw_frame,
    reset_eyes,
)
from display_driver import draw_filled_triangle, COLOR_BLACK


# We need to update the module-level corner_radius in eyes.py
import eyes as eyes_module


def blink(speed=12):
    reset_eyes(update=False)
    for _ in range(3):
        left_eye.height -= speed
        right_eye.height -= speed
        ch = left_eye.height
        mapped = 1 + (ch - 4) * (REF_CORNER_RADIUS - 1) // max(1, REF_EYE_HEIGHT - 4) if ch > 4 else 1
        eyes_module.corner_radius = min(mapped, ch // 2) if ch >= 4 else 1
        left_eye.width += 3
        right_eye.width += 3
        draw_frame()
        time.sleep_ms(1)
    for _ in range(3):
        left_eye.height += speed
        right_eye.height += speed
        ch = left_eye.height
        mapped = 1 + (ch - 4) * (REF_CORNER_RADIUS - 1) // max(1, REF_EYE_HEIGHT - 4) if ch > 4 else 1
        eyes_module.corner_radius = min(mapped, ch // 2) if ch >= 4 else 1
        left_eye.width -= 3
        right_eye.width -= 3
        draw_frame()
        time.sleep_ms(1)
    reset_eyes()


def sleep():
    reset_eyes(update=False)
    left_eye.height = 2
    left_eye.width = REF_EYE_WIDTH
    right_eye.height = 2
    right_eye.width = REF_EYE_WIDTH
    eyes_module.corner_radius = 0
    draw_frame()


def wakeup():
    reset_eyes(update=False)
    for h in range(2, REF_EYE_HEIGHT + 1, 2):
        left_eye.height = h
        right_eye.height = h
        mapped = 1 + (h - 2) * (REF_CORNER_RADIUS - 1) // max(1, REF_EYE_HEIGHT - 2)
        eyes_module.corner_radius = min(mapped, h // 2)
        draw_frame()
    reset_eyes()


def happy_eye():
    reset_eyes(update=True)
    offset = REF_EYE_HEIGHT // 2
    for _ in range(10):
        # Left eye: triangle to form "happy" lower lid
        draw_filled_triangle(
            left_eye.x - left_eye.width // 2 - 1, left_eye.y + offset,
            left_eye.x + left_eye.width // 2 + 1, left_eye.y + 5 + offset,
            left_eye.x - left_eye.width // 2 - 1, left_eye.y + left_eye.height + offset,
            COLOR_BLACK,
        )
        draw_filled_triangle(
            right_eye.x + right_eye.width // 2 + 1, right_eye.y + offset,
            right_eye.x - right_eye.width // 2 - 2, right_eye.y + 5 + offset,
            right_eye.x + right_eye.width // 2 + 1, right_eye.y + right_eye.height + offset,
            COLOR_BLACK,
        )
        offset -= 2
        from display_driver import update_display
        update_display()
        time.sleep_ms(1)
    time.sleep_ms(1000)
    reset_eyes()


def saccade(direction_x, direction_y):
    MOVEMENT_AMPLITUDE_X = 8
    MOVEMENT_AMPLITUDE_Y = 6
    BLINK_AMPLITUDE = 8
    for i in (1, 2):
        left_eye.x += MOVEMENT_AMPLITUDE_X * direction_x
        right_eye.x += MOVEMENT_AMPLITUDE_X * direction_x
        left_eye.y += MOVEMENT_AMPLITUDE_Y * direction_y
        right_eye.y += MOVEMENT_AMPLITUDE_Y * direction_y
        height_change = -BLINK_AMPLITUDE if i == 1 else BLINK_AMPLITUDE
        right_eye.height += height_change
        left_eye.height += height_change
        draw_frame()
        time.sleep_ms(1)


def move_big_eye(direction):
    reset_eyes(update=False)
    OVERSIZE_AMOUNT = 1
    MOVEMENT_AMPLITUDE = 2
    BLINK_AMPLITUDE = 5
    # Move eyes out
    for _ in range(3):
        left_eye.x += MOVEMENT_AMPLITUDE * direction
        right_eye.x += MOVEMENT_AMPLITUDE * direction
        right_eye.height -= BLINK_AMPLITUDE
        left_eye.height -= BLINK_AMPLITUDE
        target = right_eye if direction > 0 else left_eye
        target.height += OVERSIZE_AMOUNT
        target.width += OVERSIZE_AMOUNT
        draw_frame()
        time.sleep_ms(1)
    for _ in range(3):
        left_eye.x += MOVEMENT_AMPLITUDE * direction
        right_eye.x += MOVEMENT_AMPLITUDE * direction
        right_eye.height += BLINK_AMPLITUDE
        left_eye.height += BLINK_AMPLITUDE
        target = right_eye if direction > 0 else left_eye
        target.height += OVERSIZE_AMOUNT
        target.width += OVERSIZE_AMOUNT
        draw_frame()
        time.sleep_ms(1)
    time.sleep_ms(1000)
    # Move eyes back
    for _ in range(3):
        left_eye.x -= MOVEMENT_AMPLITUDE * direction
        right_eye.x -= MOVEMENT_AMPLITUDE * direction
        right_eye.height -= BLINK_AMPLITUDE
        left_eye.height -= BLINK_AMPLITUDE
        target = right_eye if direction > 0 else left_eye
        target.height -= OVERSIZE_AMOUNT
        target.width -= OVERSIZE_AMOUNT
        draw_frame()
        time.sleep_ms(1)
    for _ in range(3):
        left_eye.x -= MOVEMENT_AMPLITUDE * direction
        right_eye.x -= MOVEMENT_AMPLITUDE * direction
        right_eye.height += BLINK_AMPLITUDE
        left_eye.height += BLINK_AMPLITUDE
        target = right_eye if direction > 0 else left_eye
        target.height -= OVERSIZE_AMOUNT
        target.width -= OVERSIZE_AMOUNT
        draw_frame()
        time.sleep_ms(1)
    reset_eyes()


def move_right_big_eye():
    move_big_eye(1)


def move_left_big_eye():
    move_big_eye(-1)


# Animation index -> function (same as Arduino enum)
ANIMATIONS = [
    wakeup,           # 0
    lambda: reset_eyes(True),  # 1 RESET
    move_right_big_eye,  # 2
    move_left_big_eye,   # 3
    lambda: (blink(12), time.sleep_ms(1000)),  # 4 BLINK_LONG
    lambda: blink(12),   # 5 BLINK_SHORT
    happy_eye,        # 6
    sleep,            # 7
    None,             # 8 SACCADE_RANDOM (handled separately)
]
MAX_ANIMATIONS = 9


def launch_animation(index):
    if index == 8:  # SACCADE_RANDOM
        reset_eyes(update=True)
        for _ in range(20):
            dx = [-1, 0, 1][urandom.getrandbits(2) % 3]
            dy = [-1, 0, 1][urandom.getrandbits(2) % 3]
            saccade(dx, dy)
            time.sleep_ms(1)
            saccade(-dx, -dy)
            time.sleep_ms(1)
        return
    if 0 <= index < len(ANIMATIONS) and ANIMATIONS[index] is not None:
        ANIMATIONS[index]()
