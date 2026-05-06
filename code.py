# SPDX-FileCopyrightText: 2021 Phillip Burgess for Adafruit Industries
#
# SPDX-License-Identifier: MIT

"""
A macro/hotkey program for Adafruit MACROPAD. Macro setups are stored in the
/macros folder (configurable below), load up just the ones you're likely to
use. Plug into computer's USB port, use dial to select an application macro
set, press MACROPAD keys to send key sequences and other USB protocols.
"""

# pylint: disable=import-error, unused-import, too-few-public-methods

import os
import time
import displayio
import terminalio
from adafruit_display_shapes.rect import Rect
from adafruit_display_text import label
from adafruit_macropad import MacroPad
from autoscreen import AutoOffScreen
from adafruit_displayio_sh1107_wrapper import SH1107_Wrapper


# CONFIGURABLES ------------------------

MACRO_FOLDER = "/macros"
IMAGES_FOLDER = "/images"
DEFAULT_IMAGE = f"{IMAGES_FOLDER}/default_animation.bmp"
ICON_DURATION = 1  # show icon for 1 second
FRAME_DURATION = 0.05
BRIGHTNESS = 0.1  # Set the Brighness of the RGB LEDs can be varied between 0.0 (OFF) and 1.0 (100%)
SCREEN_TIMEOUT = 5  # Minutes of inactivity before screen sleeps. Set to 0 to disable.
LED_TIMEOUT = 360  # Minutes of inactivity before key LEDs turn off. Set to 0 to disable.

# IMAGE ANIMATION ----------------------

"""
All icons are a multiple of 64 high.
Animations are vertical sprite sheets.
"""

ICON_HEIGHT = 64  # all icons are 64 high

image_file = None
current_image_path = ""


def display_image(icon_file):
    global image_file, current_image_path
    enc_position = macropad.encoder
    image_file_path = f"{IMAGES_FOLDER}/{icon_file}"
    # check image exists
    try:
        os.stat(image_file_path)
    except OSError:
        image_file_path = DEFAULT_IMAGE
    # Always open a fresh handle. Multiple macros can share an icon
    # (e.g. all 5*.py macros share 5.bmp), and reusing a cached handle
    # leaves the file pointer mid-stream so OnDiskBitmap reads garbage.
    if image_file is not None:
        image_file.close()
        image_file = None
    current_image_path = image_file_path
    image_file = open(image_file_path, "rb")
    bitmap = displayio.OnDiskBitmap(image_file)
    # find the animations
    frame_count = 1
    height_count = bitmap.height // ICON_HEIGHT
    if height_count > 1:
        frame_count = height_count
    # make sprite
    sprite = displayio.TileGrid(
        bitmap,
        pixel_shader=getattr(bitmap, "pixel_shader", displayio.ColorConverter()),
        tile_width=bitmap.width,
        tile_height=ICON_HEIGHT,
    )
    # show it
    sprite_group = displayio.Group()
    sprite_group.append(sprite)
    sprite_group.x = (128 - bitmap.width) // 2
    macropad.display.show(sprite_group)
    # animate it
    t0 = time.monotonic()
    loop = True
    while loop and time.monotonic() < t0 + ICON_DURATION:
        for current_frame in range(frame_count):
            sprite_group[0][0] = current_frame
            macropad.display.refresh()
            if macropad.encoder != enc_position:
                loop = False
                break
            time.sleep(FRAME_DURATION)
    if not loop:
        return False
    # back to normal
    return True


# CLASSES AND FUNCTIONS ----------------


class App:
    """Class representing a host-side application, for which we have a set
    of macro sequences. Project code was originally more complex and
    this was helpful, but maybe it's excessive now?"""

    def __init__(self, appdata, index, icon_stem=None):
        self.index = index
        self.name = appdata["name"]
        self.macros = appdata["macros"]
        if icon_stem is None:
            icon_stem = str(index)
        self.icon = appdata.get("icon", f"{icon_stem}.bmp")

    def switch(self):
        """Activate application settings; update OLED labels and LED
        colors."""
        # stop everything
        macropad.keyboard.release_all()
        macropad.consumer_control.release()
        macropad.mouse.release_all()
        macropad.stop_tone()
        # switch the key LEDs
        for i in range(12):
            if i < len(self.macros):  # Key in use, set label + LED color
                macropad.pixels[i] = self.macros[i][0]
            else:  # Key not in use, no label or LED
                macropad.pixels[i] = 0
        _apply_jiggler_indicator(self)
        macropad.pixels.show()
        # show/animate the icon
        result = display_image(self.icon)
        # return if interrupted
        if not result:
            return False
        # show the menu
        for i in range(12):
            if i < len(self.macros):  # Key in use, set label + LED color
                group[i].text = self.macros[i][1]
            else:  # Key not in use, no label or LED
                group[i].text = ""
        group[13].text = self.name  # Application name
        macropad.display.show(group)
        macropad.display.refresh()
        return True


# INITIALIZATION -----------------------

macropad = MacroPad()
macropad.display.auto_refresh = False
macropad.pixels.auto_write = False
firsttime = False
macropad.pixels.brightness = BRIGHTNESS  # Set RGB LEDs brightness from config at top
# Use a mangled copy of the SH1107 python driver to add sleep ability to display.
display_sleeper = SH1107_Wrapper(macropad.display)
# Set up screen-sleep timeout. SCREEN_TIMEOUT == 0 disables the auto-off behavior.
if SCREEN_TIMEOUT > 0:
    autoscreen = AutoOffScreen(60 * SCREEN_TIMEOUT)
    autoscreen.handle_on = display_sleeper.wake
    autoscreen.handle_off = display_sleeper.sleep
else:
    autoscreen = None


def _apply_jiggler_indicator(app_obj):
    # Overwrite the indicator pixel with the jiggler's "on" color when the
    # jiggler is enabled and we are on the app that owns the toggle key.
    # Caller is responsible for pixels.show().
    if not getattr(macropad, "_jiggler_enabled", False):
        return
    if app_obj.name != getattr(macropad, "_jiggler_app_name", None):
        return
    idx = getattr(macropad, "_jiggler_indicator_index", -1)
    if 0 <= idx < 12:
        macropad.pixels[idx] = getattr(macropad, "_jiggler_indicator_color", 0)


def _leds_off():
    for i in range(12):
        macropad.pixels[i] = 0
    _apply_jiggler_indicator(apps[app_index])
    macropad.pixels.show()


def _leds_on():
    for i in range(12):
        if i < len(apps[app_index].macros):
            macropad.pixels[i] = apps[app_index].macros[i][0]
        else:
            macropad.pixels[i] = 0
    _apply_jiggler_indicator(apps[app_index])
    macropad.pixels.show()


# Set up key-LED timeout. LED_TIMEOUT == 0 disables the auto-off behavior.
if LED_TIMEOUT > 0:
    autoleds = AutoOffScreen(60 * LED_TIMEOUT)
    autoleds.handle_on = _leds_on
    autoleds.handle_off = _leds_off
else:
    autoleds = None

# Expose to macros (e.g. macros/9pomodoro.py) a way to restore current-app
# pixel colors after they've temporarily painted over the LEDs (e.g. visual
# timer / celebration animation). _leds_on already does exactly this.
macropad._refresh_app_pixels = _leds_on


def _is_sleeping():
    # Combined-sleep state: both the screen and the LEDs are currently off.
    # A key/encoder-button press in this state is treated as wake-only so
    # the user doesn't accidentally fire a macro on a darkened key.
    return (autoscreen is not None and not autoscreen.on
            and autoleds is not None and not autoleds.on)


def _wake():
    # Reset both inactivity timers and run any pending wake handlers now,
    # so the display/LEDs are restored before any follow-up code (e.g.
    # an app switch) tries to draw to them.
    if autoscreen is not None:
        autoscreen.update_active()
        autoscreen.poll()
    if autoleds is not None:
        autoleds.update_active()
        autoleds.poll()


# Set up displayio group with all the labels
group = displayio.Group()
for key_index in range(12):
    x = key_index % 3
    y = key_index // 3
    group.append(
        label.Label(
            terminalio.FONT,
            text="",
            color=0xFFFFFF,
            anchored_position=(
                (macropad.display.width - 1) * x / 2,
                macropad.display.height - 1 - (3 - y) * 12,
            ),
            anchor_point=(x / 2, 1.0),
        )
    )
group.append(Rect(0, 0, macropad.display.width, 12, fill=0xFFFFFF))
group.append(
    label.Label(
        terminalio.FONT,
        text="",
        color=0x000000,
        anchored_position=(macropad.display.width // 2, -2),
        anchor_point=(0.5, 0.0),
    )
)
macropad.display.show(group)

# Load all the macro key setups from .py files in MACRO_FOLDER
apps = []
app_index = 0
files = os.listdir(MACRO_FOLDER)
files.sort()
for filename in files:
    if filename.endswith(".py") and not filename.startswith("._"):
        try:
            module = __import__(MACRO_FOLDER + "/" + filename[:-3])
            # Icon name comes from the leading digits of the filename, so
            # 5HD2-def.py, 5HD2-off.py, 5gamecontroller.py, etc. all share
            # 5.bmp. Falls back to sequential index if no leading digits.
            digit_prefix = ""
            for ch in filename:
                if "0" <= ch <= "9":
                    digit_prefix += ch
                else:
                    break
            icon_stem = digit_prefix if digit_prefix else str(app_index)
            apps.append(App(module.app, app_index, icon_stem))
            app_index += 1
        except (
            SyntaxError,
            ImportError,
            AttributeError,
            KeyError,
            NameError,
            IndexError,
            TypeError,
        ) as err:
            print("ERROR in", filename)
            import traceback

            traceback.print_exception(err, err, err.__traceback__)
if not apps:
    group[13].text = "NO MACRO FILES FOUND"
    macropad.display.refresh()
    while True:
        pass
last_position = None
last_encoder_switch = macropad.encoder_switch_debounced.pressed
app_index = 0
apps[app_index].switch()

hide_image_time = 0

# Tracks key_number -> list of motion dicts to keep applying while a key is
# held down. Lets mouse-direction macros move continuously instead of only
# firing once per press event.
held_motions = {}
MOTION_TICK = 0.02  # seconds between repeats while a motion key is held

# MAIN LOOP ----------------------------
while True:
    if autoscreen is not None:
        autoscreen.poll()
    if autoleds is not None:
        autoleds.poll()
    # Mouse jiggler tick. Macros (e.g. macros/1mouse.py) enable this by
    # setting attributes on `macropad`; we stay inert until they do.
    if getattr(macropad, "_jiggler_enabled", False):
        now = time.monotonic()
        if now >= macropad._jiggler_next:
            d = macropad._jiggler_dir
            macropad.mouse.move(macropad._jiggler_distance * d, 0, 0)
            macropad._jiggler_dir = -d
            macropad._jiggler_next = now + macropad._jiggler_interval
        # Treat the device as continuously active while jiggling, so the
        # screen/LED auto-off timers don't fire. Manual {'display': ...}
        # macros bypass these timers and still work as expected.
        if autoscreen is not None:
            autoscreen.update_active()
        if autoleds is not None:
            autoleds.update_active()
    # Pomodoro tick (registered on macropad by macros/9pomodoro.py once the
    # user first presses one of its keys). Stays inert until then.
    pomo_tick = getattr(macropad, "_pomo_tick", None)
    if pomo_tick is not None:
        pomo_tick(macropad, group, apps[app_index].name)
    # Repeat motion for any held mouse-direction keys.
    if held_motions:
        for motion_list in held_motions.values():
            for motion in motion_list:
                macropad.mouse.move(
                    motion["x"] if "x" in motion else 0,
                    motion["y"] if "y" in motion else 0,
                    motion["wheel"] if "wheel" in motion else 0,
                )
        time.sleep(MOTION_TICK)
    # Read encoder position. If it's changed, switch apps.
    position = macropad.encoder
    if position != last_position:
        # Encoder rotation is a local navigation action (no USB commands
        # sent to the host), so we wake but still let it switch apps.
        _wake()
        # Also force the display awake so cycling apps is visible even if
        # it was manually slept via a {'display': 'off'|'toggle'} macro
        # (those bypass autoscreen, so _wake alone doesn't restore it).
        if not display_sleeper.is_awake:
            display_sleeper.wake()
        whichframe = 0
        app_index = position % len(apps)
        # Cancel any held motion across app switches so the cursor doesn't
        # keep gliding after navigating away from the mouse macro.
        held_motions.clear()
        result = apps[app_index].switch()
        last_position = position
        # if the animation was interrupted by rotating the encoder
        # don't display the menu, ignore the keys, just restart the loop
        if not result:
            continue
    # Handle encoder button. If state has changed, and if there's a
    # corresponding macro, set up variables to act on this just like
    # the keypad keys, as if it were a 13th key/macro.
    macropad.encoder_switch_debounced.update()
    encoder_switch = macropad.encoder_switch_debounced.pressed
    if encoder_switch != last_encoder_switch:
        sleeping = _is_sleeping()
        _wake()
        last_encoder_switch = encoder_switch
        if sleeping and encoder_switch:
            continue  # press-to-wake: don't fire 13th macro on a dark pad
        if len(apps[app_index].macros) < 13:
            continue  # No 13th macro, just resume main loop
        key_number = 12  # else process below as 13th macro
        pressed = encoder_switch
    else:
        event = macropad.keys.events.get()
        if not event or event.key_number >= len(apps[app_index].macros):
            continue  # No key events, or no corresponding macro, resume loop
        sleeping = _is_sleeping()
        _wake()
        if sleeping and event.pressed:
            continue  # press-to-wake: don't fire macro on a dark pad
        key_number = event.key_number
        pressed = event.pressed
    # If code reaches here, a key or the encoder button WAS pressed/released
    # and there IS a corresponding macro available for it...other situations
    # are avoided by 'continue' statements above which resume the loop.

    sequence = apps[app_index].macros[key_number][2]
    if pressed:
        # 'sequence' is an arbitrary-length list, each item is one of:
        # Positive integer (e.g. Keycode.KEYPAD_MINUS): key pressed
        # Negative integer: (absolute value) key released
        # Float (e.g. 0.25): delay in seconds
        # String (e.g. "Foo"): corresponding keys pressed & released
        # List []: one or more Consumer Control codes (can also do float delay)
        # Dict {}: mouse buttons/motion (might extend in future)
        # Toggle Display: {'display': 'toggle|on|off'}
        if key_number < 12:  # No pixel for encoder button
            macropad.pixels[key_number] = 0xFFFFFF
            macropad.pixels.show()
        # If this macro contains any mouse-motion dicts, register them so
        # the motion keeps applying every loop tick while the key is held.
        motions = [
            it for it in sequence
            if isinstance(it, dict) and ("x" in it or "y" in it or "wheel" in it)
        ]
        if motions:
            held_motions[key_number] = motions
        for item in sequence:
            if callable(item):
                item(macropad, group)
            elif isinstance(item, int):
                if item >= 0:
                    macropad.keyboard.press(item)
                else:
                    macropad.keyboard.release(-item)
            elif isinstance(item, float):
                time.sleep(item)
            elif isinstance(item, str):
                macropad.keyboard_layout.write(item)
            elif isinstance(item, list):
                for code in item:
                    if isinstance(code, int):
                        macropad.consumer_control.release()
                        macropad.consumer_control.press(code)
                    if isinstance(code, float):
                        time.sleep(code)
            elif isinstance(item, dict):
                if "buttons" in item:
                    if item["buttons"] >= 0:
                        macropad.mouse.press(item["buttons"])
                    else:
                        macropad.mouse.release(-item["buttons"])
                macropad.mouse.move(
                    item["x"] if "x" in item else 0,
                    item["y"] if "y" in item else 0,
                    item["wheel"] if "wheel" in item else 0,
                )
                if "tone" in item:
                    if item["tone"] > 0:
                        macropad.stop_tone()
                        macropad.start_tone(item["tone"])
                    else:
                        macropad.stop_tone()
                elif "play" in item:
                    macropad.play_file(item["play"])
                elif "display" in item:
                    if item["display"] == "toggle":
                        if display_sleeper.is_awake:
                            display_sleeper.sleep()
                        else:
                            display_sleeper.wake()
                    elif item["display"] == "on":
                        if not display_sleeper.is_awake:
                            display_sleeper.wake()
                    elif item["display"] == "off":
                        if display_sleeper.is_awake:
                            display_sleeper.sleep()
    else:
        # Release any still-pressed keys, consumer codes, mouse buttons
        # Keys and mouse buttons are individually released this way (rather
        # than release_all()) because pad supports multi-key rollover, e.g.
        # could have a meta key or right-mouse held down by one macro and
        # press/release keys/buttons with others. Navigate popups, etc.
        held_motions.pop(key_number, None)
        for item in sequence:
            if isinstance(item, int):
                if item >= 0:
                    macropad.keyboard.release(item)
            elif isinstance(item, dict):
                if "buttons" in item:
                    if item["buttons"] >= 0:
                        macropad.mouse.release(item["buttons"])
                elif "tone" in item:
                    macropad.stop_tone()
        macropad.consumer_control.release()
        if key_number < 12:  # No pixel for encoder button
            macropad.pixels[key_number] = apps[app_index].macros[key_number][0]
            _apply_jiggler_indicator(apps[app_index])
            macropad.pixels.show()