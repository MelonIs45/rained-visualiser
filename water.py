"""The moving water surface: the room's wave settings, run the way the game runs them."""
import math

import numpy as np

from roomitems import Thing

STEP = 20               # room pixels between two points of the surface
MARGIN = 220            # how far the surface goes on beyond the room
WATERFALL = 18          # number of the waterfall cells in a level file
TICK = 1 / 40           # the game moves the water 40 times a second
SPREAD = 0.45           # how fast a bump runs along the surface
NEAR, FAR = 0.975, 1.075        # how the front and back edge of the surface are scaled towards the vanishing point
EYE = 700, 800 / 3              # the vanishing point, from the camera's top left corner


class Settings:
    """What the room's settings say about its water."""

    def __init__(self, room=None):
        get = room.get if room else lambda name: 0.0
        effects = {e.name: e.amounts[0] for e, _ in room.effects()} if room else {}
        self.height = 1 + 39 * get("WaveAmplitude")
        self.speed = (2 * get("WaveSpeed") - 1) / 30            # waves per step, 0 in the middle of the slider
        self.length = 50 + 700 * get("WaveLength")
        self.second_ratio = 2 - 2 * get("SecondWaveLength")     # waves of the second kind for each of the first
        self.second_height = get("SecondWaveAmplitude")
        self.thickness = effects.get("WaterViscosity", 0.0)
        self.depth = effects.get("WaterDepth")                  # how far the front stays dry, or None
        self.falls = []         # waterfalls placed as objects: game coordinates, width in tiles, flow
        for text in room.items("PlacedObjects") if room else []:
            if text.startswith("FluxWaterfall><"):
                thing = Thing(text)
                self.falls.append((thing.x, thing.y, int(thing.value(0)), min(1.0, max(0.0, thing.value(1)))))


def _wave(turns):
    """Sideways and upward movement for a number of turns, clockwise from up."""
    return np.sin(turns * 2 * np.pi), np.cos(turns * 2 * np.pi)


def find_falls(level, settings):
    """The room's waterfalls: left, top, width, bottom in room pixels, and how much water (0 to 1)."""
    left, top, right, bottom = level.border
    w, h = level.size
    low = (h - bottom) * 20 + 200.0         # without water they fall out of the room
    if level.water >= 0:
        low = (h - level.water - bottom) * 20 - 10 + 1.5 * (settings.height - 1) * 40 / 39
    cells = [(int(x), int(y)) for x, y in np.argwhere(level.objects[:, :, 0] >> WATERFALL & 1)
             if left <= x < w - right and top <= y < h - bottom]
    falls = []
    while cells:
        x, y = next(((x, y) for x, y in cells if (x - 1, y) not in cells and (x, y - 1) not in cells), cells[-1])
        full, width = (x, y + 1) in cells, 0        # two cells on top of each other make a full one
        while (x + width, y) in cells and ((x + width, y + 1) in cells) == full:
            cells.remove((x + width, y))
            if full:
                cells.remove((x + width, y + 1))
            width += 1
        falls.append((x, y, width, 1.0 if full else 0.5))
    for x, y, width, flow in settings.falls:
        falls.append((math.floor((x + 10) / 20) + left, h - bottom - 1 - math.floor((y - 10) / 20), width, flow))
    return [(x * 20, y * 20 - 5.0, width * 20, low, flow) for x, y, width, flow in falls
            if width > 0 and flow > 0 and y * 20 - 5 < low]


class Waves:
    """The surface of one room."""

    def __init__(self, level):
        self.level = level
        left, top, right, bottom = level.border
        w, h = level.size
        self.y = float((h - level.water - bottom) * 20 - 10)    # the still surface, in room pixels from the top
        count = int((2 * MARGIN + (w - left - right) * 20) / STEP) + 1
        self.at = left * 20 - MARGIN + STEP * np.arange(count)
        self.height, self.last = np.zeros(count), np.zeros(count)
        self.turn = self.glitter = 0.0
        self.splash = np.zeros((2, count))          # how far waterfalls push the points about right now
        self.random = np.random.default_rng(1)
        tx, ty = self.at // 20, int(self.y // 20)
        inside = (tx >= 0) & (tx < w)
        self.solid = np.zeros(count, bool)
        if 0 <= ty < h:
            self.solid[inside] = level.geo[tx[inside], ty, 0] == 1
        self.fresh = True

    def step(self, s, falls=()):
        """Move on by one of the game's steps."""
        h, r2, free = self.height, SPREAD ** 2, 1 - s.thickness
        new = np.empty_like(h)
        new[1:-1] = r2 * (h[:-2] + h[2:]) + 2 * (1 - r2) * h[1:-1] - self.last[1:-1]
        new[1:-1][self.solid[1:-1]] *= 0.95 if self.level.water_in_front else 0.75
        for end, beside in ((0, 1), (-1, -2)):
            new[end] = (2 * h[end] + (SPREAD - 1) * self.last[end] + 2 * r2 * (h[beside] - h[end])) / (1 + SPREAD)
        new += self.random.uniform(-s.height, s.height, len(h)) * 0.005 * free
        new *= 0.99 * (0.9 + 0.1 * free)
        level = new - h.sum() / (len(h) * 1.5)
        level[1:-1] += ((new[:-2] + new[2:]) / 2 - level[1:-1]) * 0.01
        self.last, self.height = h, np.clip(level, -40, 40)
        self.turn = (self.turn - s.speed * free ** 2) % 1000
        self.glitter = (self.glitter - 1 / 60) % 1
        self.splash[:] = 0
        for left, _, width, _, flow in falls:
            a = max(0, int((left - self.at[0]) // STEP))
            b = min(len(h) - 1, int((left + width - self.at[0]) // STEP) + 1)
            n = b - a + 1
            hit = self.random.random(n) < flow
            push = 1.9 * free * self.random.uniform(-1, 0.5, n) * (0.6 + 0.4 * flow)
            push[[0, -1]] *= -1
            self.height[a:b + 1] += push * hit
            self.splash[:, a:b + 1] += _wave(self.random.random(n)) * hit * 5 * free ** 5

    def settle(self, s):
        """Let the small ripples of a new surface build up first."""
        if self.fresh:
            self.fresh = False
            for _ in range(200):
                self.step(s)

    def _smooth(self):
        """The bumps, averaged with the neighbours that stick out."""
        h = self.height
        total, count = h * 3, np.full(len(h), 3.0)
        for k in (-1, 1):
            i = np.arange(3, len(h)) if k < 0 else np.arange(0, len(h) - 2)
            i = i[np.abs(h[i] - h[i + k]) > np.abs(h[i] - h[i + 2 * k])]
            total[i] += h[i + k]
            count[i] += 1
        return total / count

    def edges(self, s, camera, width, colours):
        """The surface for each room pixel from 0 to width, seen from a camera.

        colours: the palette's [front, back, shine, fog amount].
        Returns the height of its front and back edge, and the colours of both.
        """
        from kernels import along       # not at the top, because loading the compiled code takes a while
        first = -np.arange(len(self.at)) * STEP / s.length
        second = s.height * s.second_height * (1 - s.thickness) ** 3
        sides = []
        for side, shift in ((-1, 0), (1, STEP / 2)):
            x, y = _wave(first + side * self.turn)
            x2, y2 = _wave((first - side * self.turn) * s.second_ratio)
            sides.append((self.at + shift + x * s.height + x2 * second, y * s.height + y2 * second))
        (fx, fy), (bx, by) = sides
        fx, fy = fx + self.splash[0], fy + self._smooth() + self.splash[1]

        # the front edge shines where it leans towards the light
        shine = (0.5 + 0.5 * np.sin((-self.glitter + (fx - fy + self.y) / 800) * 2 * np.pi)) ** 7
        dx, dy = np.gradient(fx), np.gradient(fy)
        lean = (dx * math.sin(math.radians(60)) + dy * math.cos(math.radians(60))) / np.maximum(1e-6, np.hypot(dx, dy))
        low, high = 0.9 - shine * 0.1, 0.98 - shine * 0.05
        front = shine ** 0.1 * np.clip((lean - low) / (high - low), 0, 1)
        near, far, bright, fog = colours
        out = []
        for x, y, scale, colour, light in ((fx, fy, NEAR, near, front), (bx, by, FAR, far, shine * (1 - fog))):
            eye_x, eye_y = camera[0] + EYE[0], camera[1] + EYE[1]
            x = eye_x + (x - eye_x) / scale
            # a surface far outside the camera's picture would get an endless slope, so stop at the picture's edge
            away = np.clip(self.y - eye_y, -EYE[1], 800 - EYE[1])
            y = self.y - y + away * (1 / scale - 1)
            y, light = along(width, x, y, light)
            out.append((y, colour + (bright - colour) * light[:, None]))
        (front_y, front_colour), (back_y, back_colour) = out
        return front_y, back_y, front_colour, back_colour
