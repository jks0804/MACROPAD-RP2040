# SPDX-FileCopyrightText: 2021 Emma Humphries for Adafruit Industries
#
# SPDX-License-Identifier: MIT

# MACROPAD Hotkeys: Git commands (terminal must be focused)

from adafruit_hid.keycode import Keycode # REQUIRED if using Keycode.* values

app = {                       # REQUIRED dict, must be named 'app'
    'name' : 'Git',
    'macros' : [              # List of button macros...
        # COLOR    LABEL    KEY SEQUENCE
        # 1st row ----------
        (0x002040, 'status', 'git status '),
        (0x004000, 'add .',  'git add . '),
        (0x002040, 'diff',   'git diff '),
        # 2nd row ----------
        (0x402000, 'pull',   'git pull '),
        (0x402000, 'push',   'git push '),
        (0x402000, 'fetch',  'git fetch '),
        # 3rd row ----------
        (0x002040, 'log',    'git log --oneline -20 '),
        (0x002040, 'branch', 'git branch '),
        (0x400020, 'stash',  'git stash '),
        # 4th row ----------
        (0x004000, 'commit', 'git commit -m "'),
        (0x400020, 'checkout', 'git checkout '),
        (0x404000, 'sync',   'git pull && git push '),
        # Encoder button ---
        (0x000000, '', 'clear ')
    ]
}
