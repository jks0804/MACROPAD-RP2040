"""Diagnostics + OLED burn-in mitigation for the Adafruit MACROPAD."""

import gc
import os
import time

import displayio
import microcontroller
import supervisor
import terminalio
from adafruit_display_shapes.rect import Rect
from adafruit_display_text import label


def _wait_for_press(macropad, max_seconds):
    """Block up to max_seconds, return early on the next key PRESS.
    Release events are ignored so the release of the key that opened the
    screen doesn't dismiss it immediately."""
    deadline = time.monotonic() + max_seconds
    while time.monotonic() < deadline:
        ev = macropad.keys.events.get()
        if ev is not None and ev.pressed:
            return
        time.sleep(0.05)


def _restore(macropad, group):
    macropad.display.show(group)
    macropad.display.refresh()


def show_stats(macropad, group):
    """Display RAM / CPU / disk / OS info. Press any key to dismiss."""
    gc.collect()
    free = gc.mem_free()
    alloc = gc.mem_alloc()
    try:
        temp_str = f"{microcontroller.cpu.temperature:.0f}C"
    except (AttributeError, OSError):
        temp_str = "?"
    try:
        freq_mhz = microcontroller.cpu.frequency // 1_000_000
    except AttributeError:
        freq_mhz = "?"
    try:
        st = os.statvfs("/")
        disk_total = (st[0] * st[2]) // 1024
        disk_free = (st[0] * st[3]) // 1024
        disk_str = f"{disk_free}K/{disk_total}K"
    except OSError:
        disk_str = "?"
    uname = os.uname()

    lines = [
        f"RAM:  {free // 1024}K free",
        f"      {alloc // 1024}K used",
        f"CPU:  {temp_str} @{freq_mhz}MHz",
        f"FS:   {disk_str}",
        f"VER:  {uname.release[:18]}",
    ]

    g = displayio.Group()
    g.append(Rect(0, 0, macropad.display.width, 12, fill=0xFFFFFF))
    g.append(label.Label(
        terminalio.FONT, text="DIAGNOSTICS", color=0x000000,
        anchored_position=(macropad.display.width // 2, -2),
        anchor_point=(0.5, 0.0),
    ))
    for i, line in enumerate(lines):
        g.append(label.Label(
            terminalio.FONT, text=line, color=0xFFFFFF,
            anchored_position=(2, 13 + i * 10),
            anchor_point=(0, 0),
        ))
    macropad.display.show(g)
    macropad.display.refresh()
    _wait_for_press(macropad, 60)
    _restore(macropad, group)


def burn_wash(macropad, group):
    """Full-screen white wash. Up to 10 minutes; any press aborts."""
    g = displayio.Group()
    g.append(Rect(0, 0, macropad.display.width, macropad.display.height,
                  fill=0xFFFFFF))
    macropad.display.show(g)
    macropad.display.refresh()
    _wait_for_press(macropad, 600)
    _restore(macropad, group)


def burn_invert(macropad, group):
    """Alternate full-white / full-black at 1 Hz to exercise every pixel."""
    white = displayio.Group()
    white.append(Rect(0, 0, macropad.display.width, macropad.display.height,
                      fill=0xFFFFFF))
    black = displayio.Group()
    black.append(Rect(0, 0, macropad.display.width, macropad.display.height,
                      fill=0x000000))
    deadline = time.monotonic() + 600
    show_white = True
    while time.monotonic() < deadline:
        ev = macropad.keys.events.get()
        if ev is not None and ev.pressed:
            break
        macropad.display.show(white if show_white else black)
        macropad.display.refresh()
        show_white = not show_white
        time.sleep(1.0)
    _restore(macropad, group)


def led_test(macropad, group):
    """Cycle all 12 RGB LEDs through R / G / B / W to verify each works."""
    for color in (0xFF0000, 0x00FF00, 0x0000FF, 0xFFFFFF):
        for i in range(12):
            macropad.pixels[i] = color
        macropad.pixels.show()
        # 1 second per color, abortable
        for _ in range(20):
            ev = macropad.keys.events.get()
            if ev is not None and ev.pressed:
                break
            time.sleep(0.05)
        else:
            continue
        break
    # Restore base colors from this app's macro definitions
    for i, m in enumerate(app["macros"][:12]):
        macropad.pixels[i] = m[0]
    macropad.pixels.show()


def soft_reload(macropad, group):
    """Re-run code.py."""
    supervisor.reload()


def to_bootloader(macropad, group):
    """Reset into the UF2 bootloader for firmware updates."""
    microcontroller.on_next_reset(microcontroller.RunMode.BOOTLOADER)
    microcontroller.reset()


app = {
    "name": "Diagnostics",
    "macros": [
        # Row 1: stats + burn-in mitigation
        (0x002020, "Stats",  [show_stats]),
        (0x202000, "Wash",   [burn_wash]),
        (0x202000, "Invert", [burn_invert]),
        # Row 2: hardware test
        (0x002020, "LEDs",   [led_test]),
        (0x000000, "",       []),
        (0x000000, "",       []),
        # Row 3
        (0x000000, "",       []),
        (0x000000, "",       []),
        (0x000000, "",       []),
        # Row 4: reload / bootloader
        (0x002000, "Reload", [soft_reload]),
        (0x000000, "",       []),
        (0x200000, "BOOT",   [to_bootloader]),
        # Encoder button
        (0x000000, "",       []),
    ],
}
