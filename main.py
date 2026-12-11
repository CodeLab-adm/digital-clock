import math
import random
import time

import pygame

WIDTH, HEIGHT = 1100, 620
FPS = 60

# digit geometry
DIGIT_W, DIGIT_H, THICK = 92, 176, 15
SPACING = 20
COLON_W = 30
BASE_Y = 330  # bottom of the digits = the "floor" line
REFLECT_H = 190  # how far the reflection reaches below the floor

BACKGROUND = (2, 4, 10)
LIT_COLOR = (185, 225, 255)
OFF_COLOR = (14, 24, 44)
GLOW_TINT = (50, 115, 240)

# which segments are on for each digit (a = top, g = middle)
SEGMENTS = {
    "0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc",
    "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg",
}


def segment_points(segment, x, y):
    t, gap = THICK, 2
    left, right = x + t / 2, x + DIGIT_W - t / 2
    top, middle, bottom = y + t / 2, y + DIGIT_H / 2, y + DIGIT_H - t / 2

    if segment in "agd":  # horizontal segments
        yc = {"a": top, "g": middle, "d": bottom}[segment]
        x0, x1 = left + gap, right - gap
        return [(x0, yc), (x0 + t / 2, yc - t / 2), (x1 - t / 2, yc - t / 2),
                (x1, yc), (x1 - t / 2, yc + t / 2), (x0 + t / 2, yc + t / 2)]

    xc = left if segment in "fe" else right  # vertical segments
    y0, y1 = (top, middle) if segment in "fb" else (middle, bottom)
    y0, y1 = y0 + gap, y1 - gap
    return [(xc, y0), (xc + t / 2, y0 + t / 2), (xc + t / 2, y1 - t / 2),
            (xc, y1), (xc - t / 2, y1 - t / 2), (xc - t / 2, y0 + t / 2)]


def layout(text):
    widths = [COLON_W if char == ":" else DIGIT_W for char in text]
    x = (WIDTH - (sum(widths) + SPACING * (len(text) - 1))) // 2
    positions = []
    for char, width in zip(text, widths):
        positions.append((char, x))
        x += width + SPACING
    return positions


def draw_clock(surface, text, color, ghost=False):
    y = BASE_Y - DIGIT_H
    for char, x in layout(text):
        if char == ":":
            for dot_y in (y + DIGIT_H * 0.3, y + DIGIT_H * 0.7):
                pygame.draw.rect(surface, color, (x + COLON_W / 2 - THICK / 2, dot_y - THICK / 2, THICK, THICK))
            continue
        for segment in "abcdefg" if ghost else SEGMENTS[char]:
            points = segment_points(segment, x, y)
            pygame.draw.polygon(surface, color, points)
            pygame.draw.aalines(surface, color, True, points)  # smooth edges


def blur(surface, factor):
    width, height = surface.get_size()
    small = pygame.transform.smoothscale(surface, (width // factor, height // factor))
    return pygame.transform.smoothscale(small, (width, height))


def fade_mask(height, strength):
    mask = pygame.Surface((WIDTH, height))
    for row in range(height):
        value = int(255 * strength * (1 - row / height) ** 1.8)
        pygame.draw.line(mask, (value, value, value), (0, row), (WIDTH, row))
    return mask


def build_clock_layer(text):
    """Everything that glows (digits, halo, reflection), drawn once per second."""
    lit = pygame.Surface((WIDTH, HEIGHT))
    draw_clock(lit, text, LIT_COLOR)

    layer = pygame.Surface((WIDTH, HEIGHT))
    for factor, times in ((4, 1), (12, 2)):  # a tight halo and a wide one
        glow = blur(lit, factor)
        glow.fill(GLOW_TINT, special_flags=pygame.BLEND_RGB_MULT)
        for _ in range(times):
            layer.blit(glow, (0, 0), special_flags=pygame.BLEND_RGB_ADD)
    layer.blit(lit, (0, 0), special_flags=pygame.BLEND_RGB_ADD)

    # mirror the bottom of the digits, then fade it out like a glossy floor
    mirror = pygame.transform.flip(layer.subsurface((0, BASE_Y - REFLECT_H, WIDTH, REFLECT_H)).copy(), False, True)
    reflection = blur(mirror, 2)
    reflection.blit(REFLECTION_MASK, (0, 0), special_flags=pygame.BLEND_RGB_MULT)
    pool = blur(mirror, 8)
    pool.fill(GLOW_TINT, special_flags=pygame.BLEND_RGB_MULT)
    pool.blit(POOL_MASK, (0, 0), special_flags=pygame.BLEND_RGB_MULT)

    layer.fill((0, 0, 0), (0, BASE_Y + 6, WIDTH, HEIGHT))  # crisp floor edge
    layer.blit(reflection, (0, BASE_Y + 8), special_flags=pygame.BLEND_RGB_ADD)
    layer.blit(pool, (0, BASE_Y + 8), special_flags=pygame.BLEND_RGB_ADD)
    return layer


def make_smoke_sprite(size):
    sprite = pygame.Surface((size, size), pygame.SRCALPHA)
    for radius in range(size // 2, 0, -2):  # big and faint first, small and strong last
        alpha = int(120 * (1 - radius / (size / 2)) ** 2)
        pygame.draw.circle(sprite, (25, 80, 210, alpha), (size // 2, size // 2), radius)
    return sprite


pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Digital Clock")
clock = pygame.time.Clock()

REFLECTION_MASK = fade_mask(REFLECT_H, 0.3)  # faint, sharp reflection
POOL_MASK = fade_mask(REFLECT_H, 0.95)  # soft blue light on the floor

# static background: dark space + the "unlit" segments, barely visible
background = pygame.Surface((WIDTH, HEIGHT))
background.fill(BACKGROUND)
draw_clock(background, "88:88:88", OFF_COLOR, ghost=True)

sprites = [make_smoke_sprite(size) for size in (200, 280, 340)]
smoke = [{"sprite": random.choice(sprites), "x": random.uniform(0, WIDTH),
          "y": random.uniform(BASE_Y + 30, HEIGHT - 40), "speed": random.uniform(-14, 14),
          "phase": random.uniform(0, 6.28)} for _ in range(34)]

current = ""
layer = None
tick = 0
running = True

while running:
    clock.tick(FPS)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            running = False

    now = time.strftime("%H:%M:%S")
    if now != current:  # rebuild the glowing layer only when the second changes
        current = now
        layer = build_clock_layer(now)

    tick += 1
    screen.blit(background, (0, 0))

    # drifting smoke, slowly fading in and out
    for puff in smoke:
        puff["x"] += puff["speed"] / FPS
        size = puff["sprite"].get_width()
        if puff["x"] < -size:
            puff["x"] = WIDTH + size
        if puff["x"] > WIDTH + size:
            puff["x"] = -size
        puff["sprite"].set_alpha(int(150 + 90 * math.sin(tick * 0.02 + puff["phase"])))
        y = puff["y"] + 12 * math.sin(tick * 0.015 + puff["phase"])
        screen.blit(puff["sprite"], (puff["x"] - size / 2, y - size / 2))

    screen.blit(layer, (0, 0), special_flags=pygame.BLEND_RGB_ADD)
    pygame.display.flip()

pygame.quit()