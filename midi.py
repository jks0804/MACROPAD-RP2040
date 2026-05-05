# SPDX-FileCopyrightText: 2024 Local MIDI implementation
# SPDX-License-Identifier: MIT

def Midi(note):
    """Converts a MIDI note to a tone dictionary for code.py"""
    if note <= 0:
        return {'tone': 0}
    
    # The Macropad speaker is silent below ~150Hz (MIDI note ~50).
    # If a low drum note is sent, transpose it up 3 octaves (+36 notes) so we can hear it!
    if note < 50:
        note += 36
        
    freq = int(440 * (2 ** ((note - 69) / 12)))
    
    # Don't let the frequency drop below 7Hz to prevent hardware crashes
    if freq < 7:
        freq = 7
        
    return {'tone': freq}
