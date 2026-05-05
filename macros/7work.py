# MACROPAD Hotkeys: Work related

# NOTES
# PST.EML- this only works if the name has no special chars


from adafruit_hid.keycode import Keycode  # REQUIRED if using Keycode.* values
from adafruit_hid.consumer_control_code import ConsumerControlCode

# Varables
gscode = "Jupitermoon876@"
pacode = "Dxl6R7!Gl#!I"

app = {  # REQUIRED dict, must be named 'app'
    "name": "WORK",  # Application name
    "macros": [  # List of button macros...
        # COLOR    LABEL    KEY SEQUENCE
        # 1st row ----------
        (0x202000, "FedEX |", ["Hello, \n Here is your FedEx Tracking for this request. \n\n", Keycode.COMMAND, 'v', -Keycode.COMMAND, "\n\n Best," ]),
        (
            0x000000,
            "       ",
            [
                Keycode.CONTROL,
                Keycode.V,
                -Keycode.V,
                Keycode.LEFT_ARROW,
                -Keycode.LEFT_ARROW,
                -Keycode.CONTROL,
                Keycode.BACKSPACE,
                -Keycode.BACKSPACE,
                ".",
                Keycode.CONTROL,
                Keycode.RIGHT_ARROW,
                -Keycode.RIGHT_ARROW,
                -Keycode.CONTROL,
                "@bldr.com",
            ],
        ),
        (
            0x000000,
            "|     ",
            [
                Keycode.SHIFT,
                Keycode.TAB,
                -Keycode.SHIFT,
                -Keycode.TAB,
                Keycode.SHIFT,
                Keycode.TAB,
                -Keycode.TAB,
                -Keycode.SHIFT,
                "3",
                Keycode.TAB,
                -Keycode.TAB,
                Keycode.CONTROL,
                ";",
                -Keycode.CONTROL,
                Keycode.TAB,
                -Keycode.TAB,
                Keycode.TAB,
                -Keycode.TAB,
                "suspended/term'd",
                Keycode.SHIFT,
                Keycode.ENTER,
            ],
        ),
        # 2nd row ----------
        (0x00B4B4, "Mute  |", [Keycode.CONTROL, Keycode.SHIFT, Keycode.M]),
        (0x202000, " AdminPW", [pacode ,"\n"]),
        (0x000000, "|     ", [Keycode.TAB,
                              -Keycode.TAB, 
                              Keycode.TAB, 
                              -Keycode.TAB, "0", 
                              Keycode.TAB, 
                              -Keycode.TAB, 
                              Keycode.BACKSPACE, 
                              -Keycode.BACKSPACE, 
                              Keycode.TAB, 
                              -Keycode.TAB, 
                              Keycode.TAB, 
                              -Keycode.TAB, 
                              Keycode.BACKSPACE,
                              -Keycode.BACKSPACE,
                              Keycode.SHIFT, 
                              Keycode.TAB]),
        # 3rd row ----------
        (0x00B4B4, "Answer|", [Keycode.CONTROL, Keycode.SHIFT, Keycode.A]),
        (0x202000, "PWD", [gscode, "\n"]),
        (
            0x4E1A23,
            "|F:PRV",
            [Keycode.COMMAND, Keycode.LEFT_ARROW],
        ),
        # 4th row ----------
        (0x00B4B4, "End   |", [Keycode.CONTROL, Keycode.SHIFT, Keycode.H]),
        (0x002000, ">/||", [[ConsumerControlCode.PLAY_PAUSE]]),
        (0x002000, "T  >>|", [[ConsumerControlCode.SCAN_NEXT_TRACK]]),
        # Encoder button ---
        (0x000000, "", [{'display': 'toggle'}]),
    ],
}
# Write your code here :-)
# MintGreen 0x04541B
# Green 0x002000
# Color Code
# Yellow 0x202000
# light Blue 0x00b4b4
# Pink 0x4e1a23
