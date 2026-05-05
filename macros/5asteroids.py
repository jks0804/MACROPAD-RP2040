"""Asteroids mini-game for the MACROPAD.

Press [PLAY] (centre key) to start. In-game:
  Encoder    - turn the ship
  [THRUST]   - thrust forward (bottom-left key)
  [FIRE]     - shoot (bottom-right key)
  any other key quits to the menu.
"""

import math
import random
import time

import displayio
import terminalio
from adafruit_display_text import label


W = 128
H = 64

PLAY_KEY = 4
THRUST_KEY = 9
FIRE_KEY = 11

THRUST_ACCEL = 0.3
FRICTION = 0.98
MAX_SPEED = 3.0
TURN_PER_CLICK = math.pi / 12  # 15 degrees per encoder detent
BULLET_SPEED = 3.0
BULLET_LIFE = 1.5
FIRE_COOLDOWN = 0.25
FRAME_TIME = 0.05  # 20 FPS target


def _spawn_asteroid(asteroids):
    """Add an asteroid at a random screen edge with a small random velocity."""
    if random.random() < 0.5:
        ax = random.choice([0, W - 1])
        ay = random.randint(0, H - 1)
    else:
        ax = random.randint(0, W - 1)
        ay = random.choice([0, H - 1])
    vx = random.uniform(-0.6, 0.6)
    vy = random.uniform(-0.6, 0.6)
    if abs(vx) < 0.1 and abs(vy) < 0.1:
        vx = 0.5
    size = random.choice([2, 3])
    asteroids.append([ax, ay, vx, vy, size])


def _draw_disc(bitmap, cx, cy, r):
    """Filled disc of radius r at (cx, cy), wrapping on screen edges."""
    cx = int(cx)
    cy = int(cy)
    r2 = r * r
    for dx in range(-r, r + 1):
        for dy in range(-r, r + 1):
            if dx * dx + dy * dy <= r2:
                bitmap[(cx + dx) % W, (cy + dy) % H] = 1


def _draw_ship(bitmap, x, y, angle):
    """Draw a small directional ship: body + nose + two wings."""
    # body
    bitmap[int(x) % W, int(y) % H] = 1
    # nose (forward) and mid-segment so the ship has some length
    for d in (1.5, 3):
        bitmap[int(x + math.cos(angle) * d) % W,
               int(y + math.sin(angle) * d) % H] = 1
    # wings — 130 degrees off the nose on each side
    for off in (2.27, -2.27):
        bitmap[int(x + math.cos(angle + off) * 2.5) % W,
               int(y + math.sin(angle + off) * 2.5) % H] = 1


def _flash_red(macropad):
    """Game-over LED flash."""
    for f in range(6):
        c = 0xFF0000 if f % 2 == 0 else 0x000000
        for i in range(12):
            macropad.pixels[i] = c
        macropad.pixels.show()
        time.sleep(0.25)


def _restore(macropad, group):
    for i, m in enumerate(app["macros"][:12]):
        macropad.pixels[i] = m[0]
    macropad.pixels.show()
    macropad.display.show(group)
    macropad.display.refresh()


def play(macropad, group):
    bitmap = displayio.Bitmap(W, H, 2)
    palette = displayio.Palette(2)
    palette[0] = 0x000000
    palette[1] = 0xFFFFFF
    sprite = displayio.TileGrid(bitmap, pixel_shader=palette)
    score_label = label.Label(
        terminalio.FONT, text="0", color=0xFFFFFF,
        anchored_position=(W - 2, 1),
        anchor_point=(1.0, 0.0),
    )
    game_group = displayio.Group()
    game_group.append(sprite)
    game_group.append(score_label)
    macropad.display.show(game_group)

    # State
    ship_x = W / 2
    ship_y = H / 2
    ship_vx = 0.0
    ship_vy = 0.0
    ship_angle = -math.pi / 2  # facing up
    bullets = []     # [x, y, vx, vy, expires_at]
    asteroids = []   # [x, y, vx, vy, radius]
    score = 0
    last_encoder = macropad.encoder
    thrust_held = False
    last_fire = 0.0

    for _ in range(3):
        _spawn_asteroid(asteroids)

    quit_game = False
    game_over = False

    while not (game_over or quit_game):
        frame_start = time.monotonic()

        # Encoder
        cur = macropad.encoder
        if cur != last_encoder:
            ship_angle += (cur - last_encoder) * TURN_PER_CLICK
            last_encoder = cur

        # Keys
        while True:
            ev = macropad.keys.events.get()
            if ev is None:
                break
            if ev.key_number == THRUST_KEY:
                thrust_held = ev.pressed
            elif ev.key_number == FIRE_KEY:
                if ev.pressed and (frame_start - last_fire) >= FIRE_COOLDOWN:
                    bullets.append([
                        ship_x + math.cos(ship_angle) * 4,
                        ship_y + math.sin(ship_angle) * 4,
                        math.cos(ship_angle) * BULLET_SPEED,
                        math.sin(ship_angle) * BULLET_SPEED,
                        frame_start + BULLET_LIFE,
                    ])
                    last_fire = frame_start
            elif ev.pressed:
                quit_game = True

        if quit_game:
            break

        # Ship physics
        if thrust_held:
            ship_vx += math.cos(ship_angle) * THRUST_ACCEL
            ship_vy += math.sin(ship_angle) * THRUST_ACCEL
        ship_vx *= FRICTION
        ship_vy *= FRICTION
        sp2 = ship_vx * ship_vx + ship_vy * ship_vy
        if sp2 > MAX_SPEED * MAX_SPEED:
            f = MAX_SPEED / math.sqrt(sp2)
            ship_vx *= f
            ship_vy *= f
        ship_x = (ship_x + ship_vx) % W
        ship_y = (ship_y + ship_vy) % H

        # Bullets: move + expire
        live_bullets = []
        for b in bullets:
            if b[4] <= frame_start:
                continue
            b[0] = (b[0] + b[2]) % W
            b[1] = (b[1] + b[3]) % H
            live_bullets.append(b)
        bullets = live_bullets

        # Asteroids: move
        for a in asteroids:
            a[0] = (a[0] + a[2]) % W
            a[1] = (a[1] + a[3]) % H

        # Bullet ↔ asteroid collisions
        survivors = []
        for a in asteroids:
            ax, ay, _, _, asz = a
            hit_idx = -1
            hit_r2 = (asz + 1) * (asz + 1)
            for bi, b in enumerate(bullets):
                dx = b[0] - ax
                dy = b[1] - ay
                if dx * dx + dy * dy <= hit_r2:
                    hit_idx = bi
                    break
            if hit_idx >= 0:
                bullets.pop(hit_idx)
                score += 10
            else:
                survivors.append(a)
        asteroids = survivors

        # Wave cleared → spawn next wave (slightly bigger)
        if not asteroids:
            for _ in range(4):
                _spawn_asteroid(asteroids)

        # Ship ↔ asteroid collision
        for a in asteroids:
            dx = a[0] - ship_x
            dy = a[1] - ship_y
            if dx * dx + dy * dy <= (a[4] + 1) * (a[4] + 1):
                game_over = True
                break

        # Render
        bitmap.fill(0)
        _draw_ship(bitmap, ship_x, ship_y, ship_angle)
        for a in asteroids:
            _draw_disc(bitmap, a[0], a[1], int(a[4]))
        for b in bullets:
            bitmap[int(b[0]) % W, int(b[1]) % H] = 1
        score_label.text = str(score)
        macropad.display.refresh()

        # Frame pacing
        elapsed = time.monotonic() - frame_start
        if elapsed < FRAME_TIME:
            time.sleep(FRAME_TIME - elapsed)

    if game_over:
        _flash_red(macropad)
        # Game-over screen
        over_group = displayio.Group()
        over_group.append(label.Label(
            terminalio.FONT, text="GAME OVER", color=0xFFFFFF,
            anchored_position=(W // 2, H // 2 - 8),
            anchor_point=(0.5, 0.5),
        ))
        over_group.append(label.Label(
            terminalio.FONT, text=f"Score: {score}", color=0xFFFFFF,
            anchored_position=(W // 2, H // 2 + 6),
            anchor_point=(0.5, 0.5),
        ))
        macropad.display.show(over_group)
        macropad.display.refresh()
        # Wait for any press, max 5s
        deadline = time.monotonic() + 5.0
        while time.monotonic() < deadline:
            ev = macropad.keys.events.get()
            if ev is not None and ev.pressed:
                break
            time.sleep(0.05)

    _restore(macropad, group)


app = {
    "name": "Asteroids",
    "macros": [
        # Row 1
        (0x000000, "",       []),
        (0x000000, "",       []),
        (0x000000, "",       []),
        # Row 2: PLAY in the middle
        (0x000000, "",       []),
        (0x002000, "PLAY",   [play]),
        (0x000000, "",       []),
        # Row 3
        (0x000000, "",       []),
        (0x000000, "",       []),
        (0x000000, "",       []),
        # Row 4: THRUST [9], blank, FIRE [11].
        # The macros are empty because input is read directly inside play();
        # the labels and colors are just visual cues on the menu screen.
        (0x002020, "THRST",  []),
        (0x000000, "",       []),
        (0x200000, "FIRE",   []),
        # Encoder button
        (0x000000, "",       []),
    ],
}
