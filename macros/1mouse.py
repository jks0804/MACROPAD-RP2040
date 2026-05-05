# SPDX-FileCopyrightText: 2021 Phillip Burgess for Adafruit Industries
#
# SPDX-License-Identifier: MIT

# MACROPAD Hotkeys example: Mouse control

# The syntax for Mouse macros is highly peculiar, in order to maintain
# backward compatibility with the original keycode-only macro files.
# The third item for each macro is a list in brackets, and each value within
# is normally an integer (Keycode), float (delay) or string (typed literally).
# Consumer Control codes were added as list-within-list, and then mouse
# further complicates this by adding dicts-within-list. Each mouse-related
# dict can have any mix of keys 'buttons' w/integer mask of button values
# (positive to press, negative to release), 'x' w/horizontal motion,
# 'y' w/vertical and 'wheel' with scrollwheel motion.

# To reference Mouse constants, import Mouse like so...
from adafruit_hid.mouse import Mouse
import time as _time
# You can still import Keycode and/or ConsumerControl as well if a macro file
# mixes types! See other macro files for typical Keycode examples.

# Mouse jiggler tunables --------------
JIGGLE_INTERVAL = 27.0  # Seconds between jiggles when enabled.
JIGGLE_DISTANCE = 1     # Pixels of motion per jiggle (alternates direction).
JIGGLE_KEY_INDEX = 7      # Key slot the toggle lives on (3rd row, middle).
JIGGLE_KEY_ON_COLOR = 0xFFFFFF  # LED color shown while the jiggler is running.


def _toggle_jiggle(macropad, group):
    enabled = not getattr(macropad, "_jiggler_enabled", False)
    macropad._jiggler_enabled = enabled
    macropad._jiggler_interval = JIGGLE_INTERVAL
    macropad._jiggler_distance = JIGGLE_DISTANCE
    macropad._jiggler_dir = 1
    macropad._jiggler_next = _time.monotonic() + JIGGLE_INTERVAL if enabled else 0
    # Tell code.py which key + color to use as a "jiggler running" indicator
    # and which app it belongs to (so the override only shows on this app).
    macropad._jiggler_indicator_index = JIGGLE_KEY_INDEX
    macropad._jiggler_indicator_color = JIGGLE_KEY_ON_COLOR
    macropad._jiggler_app_name = app['name']


app = {               # REQUIRED dict, must be named 'app'
    'name' : 'Mouse', # Application name
    'macros' : [      # List of button macros...
        # COLOR    LABEL    KEY SEQUENCE
        # 1st row ----------
        (0x200000, 'L', [{'buttons':Mouse.LEFT_BUTTON}]),
        (0x202000, 'M', [{'buttons':Mouse.MIDDLE_BUTTON}]),
        (0x002000, 'R', [{'buttons':Mouse.RIGHT_BUTTON}]),
        # 2nd row ----------
        (0x000000, '', []),
        (0x202020, 'Up', [{'y':-10}]),
        (0x000000, '', []),
        # 3rd row ----------
        (0x202020, 'Left', [{'x':-10}]),
        (0x002020, 'Jigler', [_toggle_jiggle]),
        (0x202020, 'Right', [{'x':10}]),
        # 4th row ----------
        (0x000000, '', []),
        (0x202020, 'Down', [{'y':10}]),
        (0x000000, '', []),
        # Encoder button ---
        (0x000000, "", [{'display': 'toggle'}]),
    ]
}
