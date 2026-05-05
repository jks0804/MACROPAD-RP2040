from adafruit_hid.keycode import Keycode # REQUIRED if using Keycode.* values

app = {                    # REQUIRED dict, must be named 'app'
    'name' : 'Teams', # Application name
    'macros' : [           # List of button macros...
        # COLOR    LABEL    KEY SEQUENCE
        # 1st row ----------
        (0x000000, '', []),
        (0x00B4B4, 'Mute', [Keycode.CONTROL, Keycode.SHIFT, Keycode.M]),
        (0x000000, '', [Keycode.T]),
        # 2nd row ----------
        (0x00B4B4, 'Answer', [Keycode.CONTROL, Keycode.SHIFT, Keycode.A]),
        (0x800080, '', [Keycode.K]),
        (0x00B4B4, 'End', [Keycode.CONTROL, Keycode.SHIFT, Keycode.H]),
        # 3rd row ----------
        (0x000000, '', [Keycode.ONE]),
        (0x00B4B4, 'Video', [Keycode.CONTROL, Keycode.SHIFT, Keycode.O]),
        (0x000000, '', []),
        # 4th row ----------
        (0x000000, '', []),
        (0x000000, '', []),
        (0x000000, '', []),
        # Encoder button ---
        (0x000000, '', [Keycode.BACKSPACE])
    ]
}