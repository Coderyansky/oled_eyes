# Eye state and drawing

from config import (
    DISPLAY_WIDTH,
    DISPLAY_HEIGHT,
    REF_EYE_HEIGHT,
    REF_EYE_WIDTH,
    REF_SPACE_BETWEEN_EYE,
    REF_CORNER_RADIUS,
)
from display_driver import (
    clear_display,
    update_display,
    draw_filled_round_rect,
    draw_filled_triangle,
    COLOR_WHITE,
    COLOR_BLACK,
)


class EyeState:
    def __init__(self):
        self.height = REF_EYE_HEIGHT
        self.width = REF_EYE_WIDTH
        self.x = 0
        self.y = 0


left_eye = EyeState()
right_eye = EyeState()
corner_radius = REF_CORNER_RADIUS


def calculate_safe_radius(r, w, h):
    if w < 2 * (r + 1):
        r = (w // 2) - 1
    if h < 2 * (r + 1):
        r = (h // 2) - 1
    return max(0, r)


def draw_eyes():
    global corner_radius
    r_left = calculate_safe_radius(corner_radius, left_eye.width, left_eye.height)
    x_left = left_eye.x - left_eye.width // 2
    y_left = left_eye.y - left_eye.height // 2
    draw_filled_round_rect(x_left, y_left, left_eye.width, left_eye.height, r_left, COLOR_WHITE)

    r_right = calculate_safe_radius(corner_radius, right_eye.width, right_eye.height)
    x_right = right_eye.x - right_eye.width // 2
    y_right = right_eye.y - right_eye.height // 2
    draw_filled_round_rect(x_right, y_right, right_eye.width, right_eye.height, r_right, COLOR_WHITE)


def draw_frame():
    clear_display(COLOR_BLACK)
    draw_eyes()
    update_display()


def reset_eyes(update=True):
    global corner_radius
    corner_radius = REF_CORNER_RADIUS
    left_eye.height = REF_EYE_HEIGHT
    left_eye.width = REF_EYE_WIDTH
    right_eye.height = REF_EYE_HEIGHT
    right_eye.width = REF_EYE_WIDTH

    left_eye.x = DISPLAY_WIDTH // 2 - REF_EYE_WIDTH // 2 - REF_SPACE_BETWEEN_EYE // 2
    left_eye.y = DISPLAY_HEIGHT // 2
    right_eye.x = DISPLAY_WIDTH // 2 + REF_EYE_WIDTH // 2 + REF_SPACE_BETWEEN_EYE // 2
    right_eye.y = DISPLAY_HEIGHT // 2

    if update:
        draw_frame()
