# SPDX-FileCopyrightText: 2021 Emma Humphries for Adafruit Industries
#
# SPDX-License-Identifier: MIT

# MACROPAD Hotkeys example: Universal Numpad

from adafruit_hid.keycode import Keycode  # REQUIRED if using Keycode.* values

app = {                # REQUIRED dict, must be named 'app'
    'name' : 'GamePad',  # Application name
    'macros' : [       # List of button macros...
        # COLOR    LABEL    KEY SEQUENCE
        # 1st row ----------
        (0x202000, 'Item 1', ['1']),
        (0x202000, 'Item 2', ['2']),
        (0x202000, 'Item 3', ['3']),
        # 2nd row ----------
        (0x000020, 'Q', [Keycode.Q]),
        (0x202020, 'UP', [Keycode.W]),
        (0x000020, 'E', [Keycode.E]),
        # 3rd row ----------
        (0x202020, 'LEFT', [Keycode.A]),
        (0x202020, 'DOWN', [Keycode.S]),
        (0x202020, 'RIGHT', [Keycode.D]),
        # 4th row ----------
        (0x200000, 'Reload', [Keycode.R]),
        (0x002000, 'Action', [Keycode.F]),
        (0x000020, 'JUMP', [Keycode.SPACE]),
        # Encoder button ---
        (0x000000, '', [Keycode.ENTER])
    ]
}
