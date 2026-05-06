# Pomodoro timer for the Adafruit MACROPAD.
#
# Top row: Start/Pause, Reset, Skip phase
# Mid row: Set Work, Set Short break, Set Long break
# Bottom 6 keys: visual countdown ring (drains clockwise from 12 o'clock).
# Encoder button: toggle display sleep (same as other apps).
#
# When a phase completes, the bottom 6 LEDs cycle a rainbow for a few
# seconds so you notice even if the OLED is off / asleep.

import time as _time

# Configurables ----------------------
WORK_MINUTES = 25
SHORT_BREAK_MINUTES = 5
LONG_BREAK_MINUTES = 15
WORKS_BEFORE_LONG_BREAK = 4   # Every Nth completed work session triggers a long break.
ALERT_TONE_HZ = 880           # Frequency of phase-end alert tone.
ALERT_TONE_SECONDS = 0.2      # Duration of phase-end alert tone.
LABEL_REFRESH_SECONDS = 0.25  # How often to redraw the title bar (only on this app).

TIMER_COLOR = 0x008040        # LED color for the visual countdown ring.
CELEBRATION_SECONDS = 3.0     # Duration of the bottom-6 rainbow on phase end.
CELEBRATION_REFRESH = 0.08    # Seconds between rainbow color rotations (~12Hz).

APP_NAME = 'Pomodoro'

_PHASE_DURATIONS = {
    'work': WORK_MINUTES * 60,
    'short': SHORT_BREAK_MINUTES * 60,
    'long': LONG_BREAK_MINUTES * 60,
}

_PHASE_LABELS = {'work': 'WORK', 'short': 'BREAK', 'long': 'LONG BRK'}

# Bottom 6 keys laid out as a clockwise ring starting at 12 o'clock.
# Grid:
#   6  7  8
#   9 10 11
# Clockwise from 12 (key 7): 7, 8, 11, 10, 9, 6.
_RING_DRAIN_ORDER = (7, 8, 11, 10, 9, 6)

_RAINBOW_PALETTE = (
    0xFF0000, 0xFF8000, 0xFFFF00, 0x00FF00,
    0x00FFFF, 0x0080FF, 0x4000FF, 0xFF00FF,
)


def _label_for(macropad):
    if getattr(macropad, '_pomo_celebrating_until', 0) > _time.monotonic():
        phase = getattr(macropad, '_pomo_phase', 'work')
        return "{0} DONE!".format(_PHASE_LABELS.get(phase, phase))
    remaining = max(0, int(getattr(macropad, '_pomo_remaining', 0) + 0.999))
    minutes = remaining // 60
    seconds = remaining % 60
    phase = getattr(macropad, '_pomo_phase', 'work')
    phase_str = _PHASE_LABELS.get(phase, phase)
    suffix = '' if getattr(macropad, '_pomo_running', False) else ' (paused)'
    return "{0} {1:02d}:{2:02d}{3}".format(phase_str, minutes, seconds, suffix)


def _alert(macropad):
    macropad.start_tone(ALERT_TONE_HZ)
    _time.sleep(ALERT_TONE_SECONDS)
    macropad.stop_tone()


def _advance_phase(macropad):
    if macropad._pomo_phase == 'work':
        macropad._pomo_works_done += 1
        if macropad._pomo_works_done % WORKS_BEFORE_LONG_BREAK == 0:
            macropad._pomo_phase = 'long'
        else:
            macropad._pomo_phase = 'short'
    else:
        macropad._pomo_phase = 'work'
    macropad._pomo_remaining = _PHASE_DURATIONS[macropad._pomo_phase]
    macropad._pomo_running = False  # Pause at phase boundary; user presses Start to continue.


def _draw_progress_leds(macropad):
    duration = _PHASE_DURATIONS.get(macropad._pomo_phase, 0)
    if duration <= 0:
        lit_count = 0
    else:
        ratio = max(0.0, min(1.0, macropad._pomo_remaining / duration))
        lit_count = int(round(ratio * 6))
    if lit_count == getattr(macropad, '_pomo_last_lit_count', -2):
        return
    macropad._pomo_last_lit_count = lit_count
    # First (6 - lit_count) entries in drain order are off; the rest are lit.
    off_count = 6 - lit_count
    for i, idx in enumerate(_RING_DRAIN_ORDER):
        macropad.pixels[idx] = 0 if i < off_count else TIMER_COLOR
    macropad.pixels.show()


def _draw_celebration_leds(macropad):
    now = _time.monotonic()
    if now - getattr(macropad, '_pomo_last_celeb_draw', 0) < CELEBRATION_REFRESH:
        return
    macropad._pomo_last_celeb_draw = now
    # Rotate the palette across the bottom 6 keys for a chaotic rainbow.
    offset = int(now / CELEBRATION_REFRESH)
    palette = _RAINBOW_PALETTE
    palette_len = len(palette)
    for i, idx in enumerate((6, 7, 8, 9, 10, 11)):
        macropad.pixels[idx] = palette[(i + offset) % palette_len]
    macropad.pixels.show()


def _end_celebration(macropad):
    macropad._pomo_celebrating_until = 0
    macropad._pomo_last_lit_count = -2  # Force progress redraw.
    _advance_phase(macropad)
    refresh = getattr(macropad, '_refresh_app_pixels', None)
    if refresh is not None:
        refresh()


def _tick(macropad, group, current_app_name):
    """Called by code.py each main loop iteration once state is initialized."""
    now = _time.monotonic()
    if getattr(macropad, '_pomo_running', False):
        elapsed = now - macropad._pomo_last_tick
        macropad._pomo_last_tick = now
        macropad._pomo_remaining -= elapsed
        if macropad._pomo_remaining <= 0:
            macropad._pomo_remaining = 0
            macropad._pomo_running = False
            macropad._pomo_celebrating_until = now + CELEBRATION_SECONDS
            _alert(macropad)

    celebrating_until = getattr(macropad, '_pomo_celebrating_until', 0)
    is_celebrating = celebrating_until > 0 and now < celebrating_until
    if celebrating_until > 0 and not is_celebrating:
        _end_celebration(macropad)

    # Title bar updates only while on the Pomodoro app (other apps own it).
    if current_app_name == APP_NAME:
        if now - getattr(macropad, '_pomo_last_label_update', 0) >= LABEL_REFRESH_SECONDS:
            new_label = _label_for(macropad)
            if group[13].text != new_label:
                group[13].text = new_label
                macropad.display.refresh()
            macropad._pomo_last_label_update = now

    # Bottom-6 LEDs:
    # - Celebration: rainbow on every app (visible even when display asleep).
    # - Otherwise on Pomodoro app: visual countdown ring.
    # - Otherwise: leave the current app's pixels alone.
    if is_celebrating:
        _draw_celebration_leds(macropad)
    elif current_app_name == APP_NAME:
        _draw_progress_leds(macropad)
    else:
        # Force a redraw next time we land on the Pomodoro app.
        macropad._pomo_last_lit_count = -2


def _ensure_state(macropad):
    if not hasattr(macropad, '_pomo_phase'):
        macropad._pomo_phase = 'work'
        macropad._pomo_remaining = _PHASE_DURATIONS['work']
        macropad._pomo_running = False
        macropad._pomo_last_tick = 0.0
        macropad._pomo_works_done = 0
        macropad._pomo_last_label_update = 0.0
        macropad._pomo_last_lit_count = -2
        macropad._pomo_last_celeb_draw = 0.0
        macropad._pomo_celebrating_until = 0
    macropad._pomo_tick = _tick


def _start_pause(macropad, group):
    _ensure_state(macropad)
    if macropad._pomo_running:
        macropad._pomo_running = False
    else:
        if macropad._pomo_remaining <= 0:
            macropad._pomo_remaining = _PHASE_DURATIONS[macropad._pomo_phase]
        macropad._pomo_last_tick = _time.monotonic()
        macropad._pomo_running = True


def _reset(macropad, group):
    _ensure_state(macropad)
    macropad._pomo_running = False
    macropad._pomo_remaining = _PHASE_DURATIONS[macropad._pomo_phase]


def _skip(macropad, group):
    _ensure_state(macropad)
    _advance_phase(macropad)


def _set_phase_work(macropad, group):
    _ensure_state(macropad)
    macropad._pomo_running = False
    macropad._pomo_phase = 'work'
    macropad._pomo_remaining = _PHASE_DURATIONS['work']


def _set_phase_short(macropad, group):
    _ensure_state(macropad)
    macropad._pomo_running = False
    macropad._pomo_phase = 'short'
    macropad._pomo_remaining = _PHASE_DURATIONS['short']


def _set_phase_long(macropad, group):
    _ensure_state(macropad)
    macropad._pomo_running = False
    macropad._pomo_phase = 'long'
    macropad._pomo_remaining = _PHASE_DURATIONS['long']


app = {
    'name': APP_NAME,
    'macros': [
        # COLOR    LABEL    KEY SEQUENCE
        # 1st row: controls
        (0x004000, 'Start', [_start_pause]),
        (0x404000, 'Reset', [_reset]),
        (0x002040, 'Skip',  [_skip]),
        # 2nd row: phase select
        (0x400000, 'Work',  [_set_phase_work]),
        (0x004040, 'Short', [_set_phase_short]),
        (0x202020, 'Long',  [_set_phase_long]),
        # 3rd row: visual countdown ring (top half of the bottom-6 ring)
        (0x000000, '', []),
        (0x000000, '', []),
        (0x000000, '', []),
        # 4th row: visual countdown ring (bottom half of the bottom-6 ring)
        (0x000000, '', []),
        (0x000000, '', []),
        (0x000000, '', []),
        # Encoder button
        (0x000000, '', [{'display': 'toggle'}]),
    ],
}
