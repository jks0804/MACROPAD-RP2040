from adafruit_hid.keycode import Keycode  # REQUIRED if using Keycode.* values

app = {                # REQUIRED dict, must be named 'app'
    'name' : 'Sea Of Stars',  # Application name
    'macros' : [       # List of button macros...
        # COLOR    LABEL    KEY SEQUENCE
        # 1st row ----------
        (0x200000, 'Cancel ', [Keycode.LEFT_CONTROL]),
        (0x000020, 'Menu', [Keycode.TAB]),
        (0x202000, 'Enter', [Keycode.ENTER]),
        # 2nd row ----------
        (0x000020, 'Q', [Keycode.Q]),
        (0x202020, 'UP', [Keycode.W]),
        (0x000020, 'E', [Keycode.E]),
        # 3rd row ----------
        (0x202020, 'LEFT', [Keycode.A]),
        (0x202020, 'DOWN', [Keycode.S]),
        (0x202020, 'RIGHT', [Keycode.D]),
        # 4th row ----------
        (0x202000, 'BOOST', [Keycode.LEFT_SHIFT]),
        (0x002000, 'Camp', [Keycode.F]),
        (0x000020, 'Interact', [Keycode.SPACE]),
        # Encoder button ---
        (0x000000, '', [Keycode.ESCAPE])
    ]
}
