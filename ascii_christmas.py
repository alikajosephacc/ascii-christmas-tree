#!/usr/bin/env python3
"""
3D Rotating ASCII Christmas Tree in the Terminal
Inspired by Minh Nguyen (@dwcminh.ascii)
Featuring 3D conical geometry, 170 glimmering yellow fairy lights,
3D star, presents, depth-shaded snow, and live HUD.

Zero dependencies: runs on pure Python 3 standard library!
Usage: python3 ascii_christmas.py
"""

import sys
import time
import math
import random
import shutil

# ANSI Color Codes
RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"

# Yellows & Golds (Glimmering Lights & Star)
GOLD = "\033[38;5;220m"
BRIGHT_YELLOW = "\033[38;5;226m"
WARM_AMBER = "\033[38;5;214m"
DEEP_ORANGE = "\033[38;5;208m"

# Greens (Needles & Branches)
GREEN_BRIGHT = "\033[38;5;120m"
GREEN_MED = "\033[38;5;40m"
GREEN_DARK = "\033[38;5;28m"

# Accents (Presents & Ornaments)
RED = "\033[38;5;196m"
CYAN = "\033[38;5;51m"
MAGENTA = "\033[38;5;207m"
WHITE = "\033[38;5;255m"
SNOW_DIM = "\033[38;5;245m"
BROWN = "\033[38;5;130m"
GRAY = "\033[38;5;240m"

def hide_cursor():
    sys.stdout.write("\033[?25l")
    sys.stdout.flush()

def show_cursor():
    sys.stdout.write("\033[?25h")
    sys.stdout.flush()

def clear_screen():
    sys.stdout.write("\033[2J\033[H")
    sys.stdout.flush()

# ----------------------------------------------------
# 3D Geometry Generation
# ----------------------------------------------------
TREE_HEIGHT = 22.0
BASE_RADIUS = 10.0

def tree_radius(y):
    if y < 0:
        return 1.6
    norm = y / TREE_HEIGHT
    if norm > 1.0:
        return 0.0
    # Tiered pine flairs
    tier = 1.0 + 0.16 * math.sin(norm * math.pi * 6.5)
    return (1.0 - norm) * BASE_RADIUS * tier

# 1. Foliage 3D points
FOLIAGE_CHARS = ['%', '&', 'x', 'o', 'v', '*', '~', 'X', '@', '#', 'w']
foliage_points = []
for _ in range(1200):
    y = random.uniform(0, TREE_HEIGHT)
    max_r = tree_radius(y)
    r = max_r * math.sqrt(random.uniform(0.35, 1.02))
    theta = random.uniform(0, math.pi * 2)
    foliage_points.append({
        'x': r * math.cos(theta),
        'y': y,
        'z': r * math.sin(theta),
        'char': random.choice(FOLIAGE_CHARS),
        'is_trunk': False
    })

# Trunk
for _ in range(90):
    y = random.uniform(-2.5, 0)
    r = 1.4 * math.sqrt(random.uniform(0, 1))
    theta = random.uniform(0, math.pi * 2)
    foliage_points.append({
        'x': r * math.cos(theta),
        'y': y,
        'z': r * math.sin(theta),
        'char': '#',
        'is_trunk': True
    })

# 2. Exactly 170 Glimmering Yellow Fairy Lights
LIGHTS_COUNT = 170
light_points = []
LIGHT_GLYPHS = ['✦', '★', '✧', 'o', '*', '•', '#']

for i in range(LIGHTS_COUNT):
    norm = i / LIGHTS_COUNT
    y = norm * (TREE_HEIGHT - 0.5)
    angle = norm * math.pi * 2 * 5.8
    r = tree_radius(y) * 1.06
    light_points.append({
        'x': r * math.cos(angle),
        'y': y,
        'z': r * math.sin(angle),
        'char': LIGHT_GLYPHS[i % len(LIGHT_GLYPHS)],
        'phase': i * 0.4,
        'speed': 2.8 + (i % 4) * 0.5
    })

# 3. 3D Star on Top
star_points = []
star_y = TREE_HEIGHT + 1.2
for a in range(0, 360, 36):
    rad = math.radians(a)
    for r in [0.0, 0.7, 1.4]:
        star_points.append({
            'x': r * math.cos(rad),
            'y': star_y + r * math.sin(rad) * 0.85,
            'z': 0.0,
            'char': '★' if r < 0.8 else '*'
        })

# 4. Gift boxes at Base
gift_points = []
def add_gift(cx, cy, cz, sx, sy, sz, color, rib_color):
    step = 0.8
    x_steps = int(sx / step) + 1
    y_steps = int(sy / step) + 1
    z_steps = int(sz / step) + 1
    for xi in range(x_steps):
        x = cx - sx/2 + xi * step
        for yi in range(y_steps):
            y = cy + yi * step
            for zi in range(z_steps):
                z = cz - sz/2 + zi * step
                is_edge = (xi == 0 or xi == x_steps - 1 or yi == y_steps - 1 or zi == 0 or zi == z_steps - 1)
                if not is_edge:
                    continue
                is_ribbon = abs(xi - x_steps // 2) <= 0 or abs(zi - z_steps // 2) <= 0
                gift_points.append({
                    'x': x, 'y': y, 'z': z,
                    'char': '+' if is_ribbon else '#',
                    'color': rib_color if is_ribbon else color
                })

add_gift(-6.5, -3.2, 2.5, 3.2, 2.8, 3.2, CYAN, GOLD)
add_gift(0.0, -3.2, 5.5, 4.2, 3.0, 3.8, RED, GREEN_BRIGHT)
add_gift(6.5, -3.2, 3.0, 3.4, 3.2, 3.2, MAGENTA, WHITE)

# 5. 3D Snow Particles
snow_particles = []
for _ in range(70):
    snow_particles.append({
        'x': random.uniform(-25, 25),
        'y': random.uniform(-5, 30),
        'z': random.uniform(-25, 25),
        'char': random.choice(['❄', '*', '·', '•']),
        'vy': random.uniform(0.3, 0.6)
    })

def main():
    hide_cursor()
    clear_screen()

    rotation_angle = math.radians(285.96)
    start_time = time.time()
    last_frame = time.time()

    try:
        while True:
            now = time.time()
            dt = now - last_frame
            last_frame = now
            t = now - start_time

            rotation_angle += 0.45 * dt

            # Terminal size check
            term_size = shutil.get_terminal_size((80, 32))
            cols = max(60, min(term_size.columns, 90))
            rows = max(28, min(term_size.lines, 40))

            # Z-buffer and Char/Color buffer
            z_buf = [[99999.0 for _ in range(cols)] for _ in range(rows)]
            char_buf = [[" " for _ in range(cols)] for _ in range(rows)]

            # Camera parameters
            cam_dist = 36.0
            focal = 32.0
            cx = cols // 2
            cy = int(rows * 0.70)

            def project(x, y, z):
                cos_r = math.cos(rotation_angle)
                sin_r = math.sin(rotation_angle)
                xr = x * cos_r - z * sin_r
                zr = x * sin_r + z * cos_r
                z_cam = zr + cam_dist
                if z_cam <= 0.1:
                    return None
                scale = focal / z_cam
                sc_x = int(cx + xr * scale * 1.8)
                sc_y = int(cy - y * scale * 1.0)
                return sc_x, sc_y, z_cam, zr

            # 1. Snow
            for sp in snow_particles:
                sp['y'] -= sp['vy']
                if sp['y'] < -4.0:
                    sp['y'] = 28.0
                    sp['x'] = random.uniform(-25, 25)
                res = project(sp['x'], sp['y'], sp['z'])
                if res:
                    sc_x, sc_y, z_cam, _ = res
                    if 0 <= sc_x < cols and 0 <= sc_y < rows:
                        if z_cam < z_buf[sc_y][sc_x]:
                            z_buf[sc_y][sc_x] = z_cam
                            col = f"{WHITE}{sp['char']}{RESET}" if z_cam < 35 else f"{SNOW_DIM}{sp['char']}{RESET}"
                            char_buf[sc_y][sc_x] = col

            # 2. Foliage
            for fp in foliage_points:
                res = project(fp['x'], fp['y'], fp['z'])
                if res:
                    sc_x, sc_y, z_cam, zr = res
                    if 0 <= sc_x < cols and 0 <= sc_y < rows:
                        if z_cam < z_buf[sc_y][sc_x]:
                            z_buf[sc_y][sc_x] = z_cam
                            if fp['is_trunk']:
                                col = f"{BROWN}{fp['char']}{RESET}"
                            else:
                                if zr < -3.0:
                                    col = f"{BOLD}{GREEN_BRIGHT}{fp['char']}{RESET}"
                                elif zr < 2.0:
                                    col = f"{GREEN_MED}{fp['char']}{RESET}"
                                else:
                                    col = f"{GREEN_DARK}{fp['char']}{RESET}"
                            char_buf[sc_y][sc_x] = col

            # 3. 170 Glimmering Yellow Lights
            for lp in light_points:
                res = project(lp['x'], lp['y'], lp['z'])
                if res:
                    sc_x, sc_y, z_cam, zr = res
                    if 0 <= sc_x < cols and 0 <= sc_y < rows:
                        if z_cam - 0.2 < z_buf[sc_y][sc_x]:
                            z_buf[sc_y][sc_x] = z_cam - 0.2
                            pulse = math.sin(t * lp['speed'] + lp['phase'])
                            if pulse > 0.4:
                                y_col = f"{BOLD}{BRIGHT_YELLOW}{lp['char']}{RESET}"
                            elif pulse > -0.2:
                                y_col = f"{GOLD}{lp['char']}{RESET}"
                            else:
                                y_col = f"{WARM_AMBER}{lp['char']}{RESET}"
                            char_buf[sc_y][sc_x] = y_col

            # 4. Star
            star_pulse = math.sin(t * 6)
            for sp in star_points:
                res = project(sp['x'], sp['y'], sp['z'])
                if res:
                    sc_x, sc_y, z_cam, _ = res
                    if 0 <= sc_x < cols and 0 <= sc_y < rows:
                        if z_cam - 0.3 < z_buf[sc_y][sc_x]:
                            z_buf[sc_y][sc_x] = z_cam - 0.3
                            scol = BRIGHT_YELLOW if star_pulse > 0 else GOLD
                            char_buf[sc_y][sc_x] = f"{BOLD}{scol}{sp['char']}{RESET}"

            # 5. Presents
            for gp in gift_points:
                res = project(gp['x'], gp['y'], gp['z'])
                if res:
                    sc_x, sc_y, z_cam, _ = res
                    if 0 <= sc_x < cols and 0 <= sc_y < rows:
                        if z_cam < z_buf[sc_y][sc_x]:
                            z_buf[sc_y][sc_x] = z_cam
                            char_buf[sc_y][sc_x] = f"{gp['color']}{gp['char']}{RESET}"

            # 6. HUD Header (Top row)
            deg = math.degrees(rotation_angle) % 360
            hud_str = f" @dwcminh.ascii | rotation: {deg:.1f}° | lights: 170 | 30 fps "
            for idx, ch in enumerate(hud_str):
                if idx < cols:
                    char_buf[0][idx] = f"{BOLD}{GOLD}{ch}{RESET}"

            # 7. Bottom Merry Christmas Message
            MESSAGE = "M E R R Y   C H R I S T M A S"
            start_x = max(0, (cols - len(MESSAGE)) // 2)
            banner_y = rows - 2
            tints = [RED, GOLD, GREEN_MED]
            for i, ch in enumerate(MESSAGE):
                if ch != ' ' and start_x + i < cols:
                    tint = tints[(i // 2 + int(t * 2.0)) % 3]
                    char_buf[banner_y][start_x + i] = f"{BOLD}{tint}{ch}{RESET}"

            # Render to terminal
            out = "\033[H" + "\n".join("".join(row) for row in char_buf)
            sys.stdout.write(out)
            sys.stdout.flush()

            time.sleep(0.033) # ~30 FPS

    except KeyboardInterrupt:
        pass
    finally:
        clear_screen()
        show_cursor()
        print(f"\n{BOLD}{GOLD}🎄 Happy Holidays! 🎄{RESET}\n")

if __name__ == "__main__":
    main()
