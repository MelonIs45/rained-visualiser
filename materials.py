"""Draws materials that are made of random pieces, such as dirt and trash, the way Rained's renderer does.

The functions at the top are compiled by numba. They fill rows of jobs for kernels.stretch, one for each piece of picture.
"""
import numpy as np
from numba import njit

import kernels as K
from propdraw import Random, direction, square_to, turned

WIDTH = K.QUAD
CHUNK, ROOM = 60000, 3000       # jobs to draw at a time, and the most that one cell can need

# half a turn's worth of what the renderer uses to turn a picture, for whole degrees from -60
_WAYS = [direction(a) for a in range(-60, 401)]
_OUTS = [square_to(-d, d) for d in _WAYS]
TURN = np.array([(d.real, d.imag, o.real, o.imag) for d, o in zip(_WAYS, _OUTS)])
AROUND4 = np.array([(-1, 0), (0, -1), (1, 0), (0, 1)])
AROUND8 = np.array([(-1, 0), (-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1)])
# picture column for which of the left, top, right and bottom neighbours (8, 4, 2, 1) go on
COLUMNS = np.array([40, 30, 26, 16, 28, 2, 22, 8, 24, 18, 4, 14, 20, 10, 12, 6])
JOINTS = np.array([1, 5, 8, 12, 7, 3, 11, 16, 6, 9, 4, 13, 10, 14, 15, 2])
BY_SHAPE = np.array([0, 0, 34, 32, 36, 38, 42, 0, 0, 44])
JOINT_BY_SHAPE = np.array([0, 0, 20, 19, 17, 18, 21, 16, 16, 22])
SAND_SIZE, SAND_TOP = np.array([40, 28, 24, 16, 10]), np.array([0, 40, 68, 92, 108])


# ---- random numbers and looking around -------------------------------------------------------------------------------

@njit(cache=True, nogil=True, inline="always")
def _derive(n):
    m = 0xffffffff
    n &= m
    s = n - (1 << 32) if n >> 31 else n
    v = ((((n << 13) & m) ^ n) - (s >> 21)) & m
    v = ((((v * v * 0x3d73 + 0xc0ae5) * v + 0xd208dd0d) & 0x7fffffff) + v) & m
    s = v - (1 << 32) if v >> 31 else v
    return ((((v * 0x2000) & m) ^ v) - (s >> 21)) & m


@njit(cache=True, nogil=True)
def rand(s, top):
    """A whole number from 1 to top. s: the seed, in an array of one. The same numbers as propdraw.Random."""
    n = s[0]
    if n == 0:
        n = 1
    n = (n >> 1) ^ (0xA3000000 if n & 1 else 0)
    s[0] = n
    return (_derive(n * 0x47) & 0x7fffffff) % max(1, top) + 1


@njit(cache=True, nogil=True, inline="always")
def _at(geo, x, y, l):
    return geo[x, y, l] if 0 <= x < geo.shape[0] and 0 <= y < geo.shape[1] else 1


@njit(cache=True, nogil=True)
def _seed(s, geo, seed, x, y, l):
    s[0] = (seed + l + 1 + x + 1 + (y + 1) * geo.shape[0]) & 0xffffffff


@njit(cache=True, nogil=True)
def _to_air(geo, x, y, l, around, most):
    """How many cells it is to one that isn't solid, or `most` if that is further."""
    for far in range(1, 6):
        for k in range(around.shape[0]):
            if _at(geo, x + around[k, 0] * far, y + around[k, 1] * far, l) != 1:
                return far
    return most


@njit(cache=True, nogil=True)
def paint_order(order, kind, seed, left, top, turn):
    """Which cells a render of one camera paints first: the ones with the lowest numbers.

    kind: 0 = part of a tile, which has no turn of its own, 1 = pipe entrance, 2 = anything else. turn: number of the camera.
    """
    s = np.zeros(1, np.int64)
    s[0] = seed & 0xffffffff
    W, H = kind.shape[:2]
    for l in (2, 1, 0):
        for x in range(max(0, left), min(W, left + 100)):
            for y in range(max(0, top), min(H, top + 60)):
                if kind[x, y, l]:
                    number = rand(s, 1000 if kind[x, y, l] == 1 else 999)
                    if order[x, y, l] < 0:
                        order[x, y, l] = ((turn * 1001 + number) << 32) | (x << 16) | y


@njit(cache=True, nogil=True)
def write_signs(out, sheet, seed):
    """Fill a picture with rows of random little signs."""
    s = np.zeros(1, np.int64)
    s[0] = seed & 0xffffffff
    out[:] = 2
    language = 2
    for row in range(101):
        for col in range(136):
            u, v = rand(s, 14 if language == 2 else 20), language
            if rand(s, 50) == 1:
                language = 2
            elif rand(s, 80) == 1:
                language = 1
            if rand(s, 7) == 1:
                v = 3
                if rand(s, 3) == 1:
                    u = 1
                else:
                    u = rand(s, rand(s, 7))
                    if rand(s, 5) == 1:
                        language = 2
                    elif rand(s, 10) == 1:
                        language = 1
            for code, a, b in ((1, -1, -1), (1, -1, 0), (1, 0, -1), (3, 1, 1), (3, 1, 0), (3, 0, 1), (2, 0, 0)):
                for i in range(6):
                    for j in range(6):
                        x, y = col * 8 + 1 + a + i, row * 8 + 1 + b + j
                        if x < out.shape[1] and y < out.shape[0] and sheet[(v - 1) * 6 + j, (u - 1) * 6 + i]:
                            out[y, x] = code


# ---- jobs ------------------------------------------------------------------------------------------------------------

@njit(cache=True, nogil=True, inline="always")
def _add(out, n, img, u, v, w, h, ax, ay, bx, by, cx, cy, dx, dy, la, lb, colour):
    o = out[n]
    o[0], o[1], o[2], o[3], o[4] = img, u, v, w, h
    o[5], o[6], o[7], o[8], o[9], o[10], o[11], o[12] = ax, ay, bx, by, cx, cy, dx, dy
    o[13], o[14], o[15], o[16] = la, lb, colour, 0
    return n + 1


@njit(cache=True, nogil=True, inline="always")
def _box(out, n, img, u, v, w, h, x0, y0, x1, y1, la, lb, colour):
    return _add(out, n, img, u, v, w, h, x0, y0, x1, y0, x1, y1, x0, y1, la, lb, colour)


@njit(cache=True, nogil=True, inline="always")
def _turned(out, n, img, u, v, w, h, x, y, half, degrees, layer, colour):
    dx, dy, ox, oy = TURN[degrees + 60] * half
    return _add(out, n, img, u, v, w, h, x + dx + ox, y + dy + oy, x + dx - ox, y + dy - oy,
                x - dx - ox, y - dy - oy, x - dx + ox, y - dy + oy, layer, layer + 1, colour)


# ---- pipes and trash -------------------------------------------------------------------------------------------------

@njit(cache=True, nogil=True)
def _column(geo, same, s, x, y, l):
    g = geo[x, y, l]
    if g != 1:
        return BY_SHAPE[g]
    bits = 0
    for k in range(4):
        a, b = x + AROUND4[k, 0], y + AROUND4[k, 1]
        other = rand(s, 2) == 1
        bits = bits * 2 + (1 if other and _at(geo, a, b, l) == 1 else same[a + 1, b + 1])
    return COLUMNS[bits]


@njit(cache=True, nogil=True)
def _pipe(out, n, geo, same, seed, s, x, y, l, sheet, trash):
    _seed(s, geo, seed, x, y, l)
    col = _column(geo, same, s, x, y, l)
    X, Y, dp = x * 20, y * 20, l * 10
    for first in (dp + 2, dp + 7):
        row = rand(s, 4) * 2
        if col:
            n = _box(out, n, sheet, (col - 1) * 20 - 9, (row - 1) * 20 - 9, 40, 40, X - 10, Y - 10, X + 30, Y + 30,
                     first, first + 2, 0)
    if trash >= 0 and geo[x, y, l] != 9:
        for _ in range(3):
            layer, piece = dp + rand(s, 9), rand(s, 48)
            a, b = rand(s, 21), rand(s, 21)
            turn = rand(s, 360)
            n = _turned(out, n, trash, 50 * (piece - 1) + 1, 1, 50, 50, X - 1 + a, Y - 1 + b, 25, turn, layer, rand(s, 3))
    return n


@njit(cache=True, nogil=True)
def pipes(out, cells, start, geo, same, seed, l, img):
    """img: the sheet, trash pieces or -1, a frame for solid cells or -1."""
    s, n, i = np.zeros(1, np.int64), 0, start
    while i < len(cells) and n < CHUNK - ROOM:
        x, y = cells[i]
        if img[2] >= 0 and geo[x, y, l] == 1:
            n = _box(out, n, img[2], 0, 0, 20, 20, x * 20, y * 20, x * 20 + 20, y * 20 + 20, l * 10 + 5, l * 10 + 6, 0)
        n = _pipe(out, n, geo, same, seed, s, x, y, l, img[0], img[1])
        i += 1
    return i, n


@njit(cache=True, nogil=True)
def junk(out, props, found, cells, start, geo, same, seed, l, img, choices):
    """Large trash. img: the sheet for slopes, trash sheet, trash pieces, junk, one pixel. same: like slopes, like trash.

    props gets: sublayer, which prop, x, y, turn, seed. found: how many there are.
    """
    s, n, i = np.zeros(1, np.int64), 0, start
    while i < len(cells) and n < CHUNK - ROOM:
        x, y = cells[i]
        i += 1
        if 2 <= geo[x, y, l] <= 6:
            n = _pipe(out, n, geo, same[0], seed, s, x, y, l, img[0], -1)
        far = _to_air(geo, x, y, l, AROUND4, 5)
        if far < 5:
            n = _pipe(out, n, geo, same[1], seed, s, x, y, l, img[1], img[2])
        _seed(s, geo, seed, x, y, l)
        X, Y, dp = x * 20 + 10, y * 20 + 10, l * 10
        if far < 3:
            q = 1
            while q <= far + rand(s, 2) - 1:        # a render picks a new number every time around
                q += 1
                layer = rand(s, rand(s, 10)) - 1
                layer = min(29, dp + layer + rand(s, 3))
                a, b = rand(s, 21), rand(s, 21)
                if choices and found[0] < len(props):
                    which, turn = rand(s, choices), rand(s, 360)
                    p = props[found[0]]
                    p[0], p[1], p[2], p[3], p[4], p[5] = layer, which - 1, X - 11 + a, Y - 11 + b, turn, rand(s, 1000)
                    found[0] += 1
        if far > 2:
            if rand(s, 5) <= far:
                n = _box(out, n, img[4], 0, 0, 1, 1, X - 10, Y - 10, X + 10, Y + 10, dp, dp + 1, 1)
                piece = rand(s, 14)
                n = _turned(out, n, img[3], (piece - 1) * 60, 1, 60, 60, X, Y, 30, rand(s, 360), 30 + l, 0)
            for _ in range(far):
                layer, a, b = dp + rand(s, 10) - 1, rand(s, 21), rand(s, 21)
                piece = rand(s, 14)
                n = _turned(out, n, img[3], (piece - 1) * 60, 1, 60, 60, X - 11 + a, Y - 11 + b, 30, rand(s, 360), layer, 0)
    return i, n


# ---- rocks, ridges and dirt ------------------------------------------------------------------------------------------

@njit(cache=True, nogil=True)
def _rock(out, n, geo, same, seed, s, x, y, l, sheet, first):
    _seed(s, geo, seed, x, y, l)
    col = _column(geo, same, s, x, y, l)
    X, Y, dp = x * 20, y * 20, l * 10
    for a, b in ((first, 5), (5, 10)):
        row = rand(s, 16) * 2
        if col:
            n = _box(out, n, sheet, (col - 1) * 20 - 9, (row - 1) * 20 - 9, 40, 40, X - 10, Y - 10, X + 30, Y + 30,
                     dp + a, dp + b, 0)
    return n


@njit(cache=True, nogil=True)
def rocks(out, cells, start, geo, same, seed, l, img):
    s, n, i = np.zeros(1, np.int64), 0, start
    while i < len(cells) and n < CHUNK - ROOM:
        n = _rock(out, n, geo, same, seed, s, cells[i][0], cells[i][1], l, img[0], 0)
        i += 1
    return i, n


@njit(cache=True, nogil=True)
def rough(out, cells, start, geo, same, seed, l, img):
    """img: sheet of small rocks, big rocks, one pixel."""
    s, n, i = np.zeros(1, np.int64), 0, start
    fatter = np.array([1, 1.05, 1.1])
    while i < len(cells) and n < CHUNK - ROOM:
        x, y = cells[i]
        i += 1
        far = _to_air(geo, x, y, l, AROUND4, 5)
        if geo[x, y, l] != 1 or far < 5:
            n = _rock(out, n, geo, same, seed, s, x, y, l, img[0], 1)
        if geo[x, y, l] != 1 or far < 3:
            continue
        _seed(s, geo, seed, x, y, l)
        X, Y, dp = x * 20 + 10, y * 20 + 10, l * 10
        if rand(s, 5) <= far:
            n = _box(out, n, img[2], 0, 0, 1, 1, X - 10, Y - 10, X + 10, Y + 10, dp, dp + 1, 1)
            piece, half = rand(s, 6), 60 * fatter[rand(s, 3) - 1]
            n = _turned(out, n, img[1], (piece - 1) * 120, 1, 120, 120, X, Y, half, rand(s, 360), 30 + l, 0)
        for q in range(far + 1):
            layer = dp + rand(s, 10) - 1 if q else dp
            a, b = rand(s, 21), rand(s, 21)
            piece, half = rand(s, 6), 60 * fatter[rand(s, 3) - 1]
            n = _turned(out, n, img[1], (piece - 1) * 120, 1, 120, 120, X - 11 + a, Y - 11 + b, half, rand(s, 360), layer, 0)
    return i, n


@njit(cache=True, nogil=True)
def ridges(out, cells, start, geo, same, seed, l, img):
    s, n, i = np.zeros(1, np.int64), 0, start
    while i < len(cells) and n < CHUNK - ROOM:
        x, y = cells[i]
        i += 1
        if geo[x, y, l] != 1:
            continue
        _seed(s, geo, seed, x, y, l)
        X, Y, dp = x * 20 + 10, y * 20 + 10, l * 10
        far = _to_air(geo, x, y, l, AROUND4, 5)
        if far == 1:
            n = _box(out, n, img[0], 0, 0, 22, 22, X - 10, Y - 10, X + 10, Y + 10, dp + 2, dp + 3, 0)
        if rand(s, 5) <= far:
            piece = rand(s, 30)
            n = _turned(out, n, img[1], (piece - 1) * 52, 1, 52, 52, X, Y, 30, rand(s, 15), 30 + l, 0)
        for _ in range(far):
            layer, a, b = dp + rand(s, 2 if far == 1 else 10) - 1, rand(s, 21), rand(s, 21)
            piece = rand(s, 30)
            n = _turned(out, n, img[1], (piece - 1) * 52, 1, 52, 52, X - 11 + a, Y - 11 + b, 30, rand(s, 15), layer, 0)
    return i, n


@njit(cache=True, nogil=True)
def sand(out, cells, start, geo, same, seed, l, img):
    s, n, i = np.zeros(1, np.int64), 0, start
    while i < len(cells) and n < CHUNK - ROOM:
        x, y = cells[i]
        i += 1
        g = geo[x, y, l]
        _seed(s, geo, seed, x, y, l)
        X, Y, dp = x * 20 + 10, y * 20 + 10, l * 10
        if g == 1:
            far = _to_air(geo, x, y, l, AROUND4, 5)
            fat = 1 if far == 5 else 2
            size, top = SAND_SIZE[fat - 1], SAND_TOP[fat - 1] + 1
            for _ in range(fat + 4):
                if rand(s, 5) <= far:
                    piece = rand(s, 4)
                    turn = rand(s, 45)
                    n = _turned(out, n, img[0], size * (piece - 1), top, size, size, X, Y, size // 2, turn - rand(s, 45), 30 + l, 0)
                for _ in range(far):
                    layer, a, b = dp + rand(s, 10) - 1, rand(s, fat * 6 - 1), rand(s, fat * 6 - 1)
                    piece = rand(s, 4)
                    turn = rand(s, 45)
                    n = _turned(out, n, img[0], size * (piece - 1), top, size, size, X - fat * 3 + a, Y - fat * 3 + b,
                                size // 2, turn - rand(s, 45), layer, 0)
        elif g == 6:
            for _ in range(7):
                for layer in range(dp + 5, dp + 10):
                    a = rand(s, 8)
                    a -= rand(s, 8)
                    b, c = rand(s, 3), rand(s, 3)
                    piece, k = rand(s, 4), 5 - rand(s, 2)
                    size, turn = SAND_SIZE[k], rand(s, 10)
                    n = _turned(out, n, img[0], size * (piece - 1), SAND_TOP[k] + 1, size, size, X - 2 + a + b, Y - 12 + c,
                                size // 2, turn - rand(s, 10), layer, 0)
        else:
            ox, oy = (-4 if g in (2, 4) else 4), (4 if g < 4 else -4)
            for layer in range(dp, dp + 10):
                a, b = rand(s, 3), rand(s, 3)
                turn = rand(s, 10)
                n = _turned(out, n, img[0], 30 * (g - 2), 119, 30, 30, X - 2 + a + ox, Y - 2 + b + oy, 15,
                            turn - rand(s, 10), layer, 0)
    return i, n


@njit(cache=True, nogil=True)
def _clot(out, n, geo, s, x, y, l, layer, piece, far, img, aw, ah):
    """A lump of dirt with a light and a dark side."""
    more = rand(s, far + 1) - 1
    pic, w, h = img[piece - 1], aw[piece - 1], ah[piece - 1]
    for d in range(3):
        n = _turned(out, n, pic, 0, 0, w, h, x, y, 5 + more + 2 * d, rand(s, 360), min(29, max(0, layer - 1 + d)), 2)
    # the cells up and to the left, and down and to the right
    before = _at(geo, int(np.floor((x - 10) / 20)), int(np.floor((y - 10) / 20)), l) == 1
    after = _at(geo, int(np.floor((x + 10) / 20)), int(np.floor((y + 10) / 20)), l) == 1
    for way, colour, edge in ((-1, 3, not before and after), (1, 1, not after and before)):
        a, b = rand(s, 6), rand(s, 3)
        if (a > far and b == 1) or edge or l == 1:
            for d in range(3):
                off = way * (4 + 2 * d)
                n = _turned(out, n, pic, 0, 0, w, h, x + off, y + off, 2 + more * 0.5 + 2 * d, rand(s, 360),
                            min(29, max(0, layer - 1 + d)), colour)
    return n


@njit(cache=True, nogil=True)
def dirt(out, cells, start, geo, same, seed, l, img, aw, ah):
    """img: four lumps, the sheet for slopes, one pixel. aw, ah: their sizes."""
    s, n, i = np.zeros(1, np.int64), 0, start
    while i < len(cells) and n < CHUNK - ROOM:
        x, y = cells[i]
        i += 1
        if geo[x, y, l] != 1:
            n = _pipe(out, n, geo, same, seed, s, x, y, l, img[4], -1)
            continue
        _seed(s, geo, seed, x, y, l)
        X, Y, dp = x * 20 + 10, y * 20 + 10, l * 10
        hidden = l > 0 and geo[x, y, l - 1] == 1
        far = 6 if hidden else _to_air(geo, x, y, l, AROUND8, 6) - 2 + rand(s, 3)
        if far >= 5:
            n = _box(out, n, img[5], 0, 0, 1, 1, X - 14, Y - 14, X + 14, Y + 14, dp, dp + 1, 2)
            piece = rand(s, 4)
            n = _turned(out, n, img[piece - 1], 0, 0, aw[piece - 1], ah[piece - 1], X, Y, 18, rand(s, 360), dp, 2)
            continue
        for _ in range(int((far + 3) * 7.5) if l == 0 else far * 10):
            layer, a, b = dp + rand(s, 10) - 1, rand(s, 21), rand(s, 21)
            n = _clot(out, n, geo, s, X - 11 + a, Y - 11 + b, l, layer, rand(s, 4), far, img, aw, ah)
        if l == 2:
            continue
        for reach in range(1, 4):
            for k in range(8):
                dx, dy = AROUND8[k]
                a, b = x + dx * reach, y + dy * reach
                if _at(geo, a, b, l + 1) != 1 or _at(geo, a, b, l) == 1:
                    continue
                for _ in range(10):
                    deep = 6 + rand(s, 4) if l == 0 else 2 + rand(s, 8)
                    a, b = rand(s, 21), rand(s, 21)
                    away = reach * reach * deep * rand(s, 85) * 0.01
                    n = _clot(out, n, geo, s, X - 11 + a + dx * away, Y - 11 + b + dy * away, l, dp + deep, rand(s, 4),
                              far, img, aw, ah)
    return i, n


# ---- pipes that join up ----------------------------------------------------------------------------------------------

@njit(cache=True, nogil=True)
def _joined(s, W, x, y, layer):
    """Does a pipe go on to the right of this cell, and does one go on below it? As two bits."""
    s[0] = (x + 1 + (y + 1) * W + (layer // 2) * ((x + 1) // 3) - (y + 1) // 2) & 0xffffffff
    if rand(s, 2) == 1:
        a = rand(s, 2) - 1
        return a * 2 + rand(s, 2) - 1
    return 2 if rand(s, 2) == 1 else 1


@njit(cache=True, nogil=True)
def _sides(geo, solid, s, x, y, l, layer, deep):
    """Which of the left, top, right and bottom neighbours (8, 4, 2, 1) a pipe goes on to."""
    W = geo.shape[0]
    here = _joined(s, W, x, y, layer)
    bits = 0
    for k in range(4):
        a, b = x + AROUND4[k, 0], y + AROUND4[k, 1]
        on = _joined(s, W, a, b, layer) if k < 2 else here
        on = on >> 1 if k % 2 == 0 else on & 1
        g = _at(geo, a, b, l)
        inside = 0 <= a < W and 0 <= b < geo.shape[1]
        if (inside and not solid[a, b, l]) or deep[k] > layer:
            on = 0
        if 1 < g < 9:
            on = 1
        bits = bits * 2 + on
    return JOINTS[bits]


@njit(cache=True, nogil=True)
def _first_layer(geo, x, y, l):
    above, far = max(0, l - 1), 8
    for d in range(1, 8):
        for k in range(8):
            a, b = x + AROUND8[k, 0] * d, y + AROUND8[k, 1] * d
            if _at(geo, a, b, l) != 1 and _at(geo, a, b, above) != 1:
                far = d
                break
        if far < 8:
            break
    push = 6 - far - (l == 0) - 3 * (l == 2)
    return l * 10 + min(9 - 5 * (l == 0), max(-4 * (l > 0) - 5 * (l == 2), push))


@njit(cache=True, nogil=True)
def dense(out, cells, start, geo, same, solid, seed, l, img, shallow, many):
    s, t, n, i, deep = np.zeros(1, np.int64), np.zeros(1, np.int64), 0, start, np.zeros(4, np.int64)
    while i < len(cells) and n < CHUNK - ROOM:
        x, y = cells[i]
        i += 1
        first = l * 10 if shallow else _first_layer(geo, x, y, l)
        X, Y, g = x * 20 - 10, y * 20 - 10, geo[x, y, l]
        if g > 1:
            n = _box(out, n, img[0], (JOINT_BY_SHAPE[g] - 1) * 40, 1, 40, 40, X, Y, X + 40, Y + 40, first, l * 10 + 10, 0)
            continue
        _seed(s, geo, seed, x, y, l)
        if not shallow:
            for k in range(4):
                deep[k] = _first_layer(geo, x + AROUND4[k, 0], y + AROUND4[k, 1], l)
        for layer in range(first, l * 10 + 10):
            col = _sides(geo, solid, t, x, y, l, layer, deep)
            row = rand(s, 5) if many else 1
            n = _box(out, n, img[0], (col - 1) * 40, 1 + (row - 1) * 40, 40, 40, X, Y, X + 40, Y + 40, layer, layer + 1, 0)
    return i, n


@njit(cache=True, nogil=True)
def random_pipes(out, cells, start, geo, same, solid, seed, l, img):
    s, t, n, i, deep = np.zeros(1, np.int64), np.zeros(1, np.int64), 0, start, np.zeros(4, np.int64)
    while i < len(cells) and n < CHUNK - ROOM:
        x, y = cells[i]
        i += 1
        _seed(s, geo, seed, x, y, l)
        X, Y, g, dp = x * 20, y * 20, geo[x, y, l], l * 10
        if g == 6:
            col = 21 if rand(s, 2) == 1 else 25
        elif g > 1:
            col = JOINT_BY_SHAPE[g]
        else:
            col = _sides(geo, solid, t, x, y, l, dp, deep)
            if col == 3 or col == 4:
                col += 20 * (rand(s, 2) - 1)
            elif col == 1:
                k = rand(s, 3)
                col = 1 if k == 1 else 24 + k
        for d in range(10):
            row = d if d < 3 or g == 6 else 3 if d < 7 else d - 3
            n = _box(out, n, img[0], (col - 1) * 20, row * 20, 20, 20, X, Y, X + 20, Y + 20, dp + d, dp + d + 1, 0)
    return i, n


# ---- which materials are drawn how -----------------------------------------------------------------------------------

ORDER = """Standard, Concrete, RainStone, Bricks, BigMetal, Tiny Signs, Scaffolding, Dense Pipes, SuperStructure,
SuperStructure2, Tiled Stone, Chaotic Stone, Small Pipes, Trash, Invisible, LargeTrash, 3DBricks, Random Machines, Dirt,
Ceramic Tile, Temple Stone, Circuits, Ridge, Steel, 4Mosaic, Color A Ceramic, Color B Ceramic, Random Pipes, Rocks,
Rough Rock, Random Metal, Cliff, Non-Slip Metal, Stained Glass, Sandy Dirt, MegaTrash, Shallow Dense Pipes, Sheet Metal,
Chaotic Stone 2, Asphalt, Shallow Circuits, Random Machines 2, Small Machines, Random Metals, ElectricMetal, Grate,
CageGrate, BulkMetal, MassiveBulkMetal, Dune Sand, Chaotic Greeble""".replace("\n", " ").split(", ")

# how many cells away something can change how a cell looks, and how many cells it can stick out
SPREAD = {"Small Pipes": (1, 1), "Trash": (1, 3), "LargeTrash": (5, 6), "MegaTrash": (5, 16), "Rocks": (1, 1),
          "Rough Rock": (5, 6), "Ridge": (5, 3), "Sandy Dirt": (5, 3), "Dirt": (7, 6), "Dense Pipes": (8, 1),
          "Circuits": (8, 1), "Shallow Dense Pipes": (1, 1), "Shallow Circuits": (1, 1), "Random Pipes": (1, 0)}
CERAMIC = {"Ceramic Tile": 0, "Color A Ceramic": 4, "Color B Ceramic": 5}

# materials made of tiles: the category with tiles for slopes and floors, and which one is for each shape
_ODD = {2: 0, 3: 1, 4: 3, 5: 2, 6: 4}
_ALL = {1: 0, 2: 1, 3: 2, 4: 4, 5: 3, 6: 5}
TILED = {"Chaotic Stone": ("LB Missing Stone", _ODD), "Tiled Stone": ("LB Missing Stone", _ODD),
         "Chaotic Stone 2": ("LB Missing Stone", _ODD), "Random Machines": ("LB Missing Machine", _ODD),
         "Random Machines 2": ("LB Missing Machine", _ODD), "Small Machines": ("LB Missing Machine", _ODD),
         "Random Metal": ("LB Missing Metal", _ODD), "Random Metals": ("LB Missing Metal", _ODD),
         "4Mosaic": ("LB 4Mosaic", _ALL), "3DBricks": ("LB Missing 3DBricks", _ALL),
         "Temple Stone": ("Temple Stone", {2: 5, 3: 4, 4: 6, 5: 7}), "Dune Sand": (None, {}), "Chaotic Greeble": (None, {})}

_MACHINES = ("Machinery", "Machinery2", "Small machine")
_NOT_SMALL = """Ventilation Box Empty, Ventilation Box, Big Fan, Giant Screw, Compressor Segment, Compressor R, Compressor L,
Hub Machine, Pole Holder, Sky Box, Conveyor Belt Wheel, Piston Top, Piston Segment Empty, Piston Head, Piston Segment Filled,
Piston Bottom, Piston Segment Horizontal A, Piston Segment Horizontal B, machine box C_E, machine box C_W,
machine box C_Sym, Machine Box D, machine box B, Big Drill, Elevator Track, Conveyor Belt Covered, Conveyor Belt L,
Conveyor Belt R, Conveyor Belt Segment, Dyson Fan""".replace("\n", " ").split(", ")
_NEVER = ["Feather Box - W", "Feather Box - E", "Piston Arm", "Vertical Conveyor Belt A"]
_NOT_TINY = """Metal Holes, valve, Tank Holder, Drill Rim, Door Holder R, Door Holder L, Drill B, machine box A,
Machine Box E L, Machine Box E R, Drill Shell A, Drill Shell B, Drill Shell Top, Drill Shell Bottom, Pipe Box R,
Pipe Box L""".replace("\n", " ").split(", ")
# the categories to pick tiles from, and which tiles to leave out or the only ones to use
PICKS = {"Random Machines": (_MACHINES + ("LB Machinery", "Custom Random Machines"),
                             _NEVER + ["Piston Head No Cage", "Conveyor Belt Holder Only", "Conveyor Belt Wheel Only", "Drill Valve"], None),
         "Random Machines 2": (_MACHINES, _NEVER + _NOT_SMALL, None),
         "Small Machines": (_MACHINES, _NEVER + _NOT_SMALL + _NOT_TINY, None),
         "Random Metals": (("Metal", "Metal construction", "Plate"), [],
                           ["Small Metal", "Metal Floor", "Square Metal", "Big Metal", "Big Metal Marked", "C Beam Horizontal AA",
                            "C Beam Horizontal AB", "C Beam Vertical AA", "C Beam Vertical BA", "Plate 2"])}
RANDOM_METAL = ["Small Metal", "Metal Floor", "Square Metal", "Big Metal", "Big Metal Marked", "Four Holes", "Cross Beam Intersection"]
STONES = ["Small Stone", "Square Stone", "Tall Stone", "Wide Stone", "Big Stone", "Big Stone Marked"]
TEMPLE_BIG = [(-1, 0), (0, -1), (0, 0), (0, 1), (1, -1), (1, 0), (1, 1), (2, 0)]
TEMPLE_MEDIUM = [(-1, 0), (-1, 1), (0, 0), (0, 1), (1, 0), (1, 1)]


# ---- placing tiles for a material ------------------------------------------------------------------------------------

@njit(cache=True, nogil=True)
def numbers(s, count, top):
    out = np.empty(count, np.int64)
    for i in range(count):
        out[i] = rand(s, top)
    return out


@njit(cache=True, nogil=True)
def fit(s, top, how, sizes, specs, starts, address, chance, geo, block, used, x, y):
    """Try tiles in a random order until one fits with its corner at this cell, and mark its cells as used.

    how: 0 = normal, 1 = some of the stones are skipped by chance, 2 = only the cells a tile needs count.
    address: the place in the tile list, which decides when two tiles draw the same number. Returns -1 if none fits.
    """
    n = len(sizes)
    keys = np.empty(n, np.int64)
    for i in range(n):
        keys[i] = (rand(s, top) << 40) | (address[i] << 16) | i
    keys.sort()
    W, H = geo.shape
    for key in keys:
        i = key & 0xffff
        w, h, at, ok = sizes[i, 0], sizes[i, 1], starts[i], True
        for k in range(w * h):
            a, b, spec = x + k // h, y + k % h, specs[at + k]
            if how == 2 and spec <= 0:
                continue
            if a >= W or b >= H or not block[a, b]:
                ok = False
            elif how == 2:
                ok = geo[a, b] == spec or geo[a, b] == 1 or geo[a, b] == 7
            elif spec > -1:
                ok = not used[a, b] and geo[a, b] == spec
            if not ok:
                break
        if how == 1:
            one, two, three = rand(s, 2) != 1, rand(s, 4) != 1, rand(s, 2) != 1
            if (chance[i] == 1 and one) or (chance[i] == 2 and two) or (chance[i] == 3 and three):
                ok = False
        if ok:
            for k in range(w * h):
                if specs[at + k] > (0 if how == 2 else -1):
                    used[x + k // h, y + k % h] = True
                    if how == 2:
                        block[x + k // h, y + k % h] = False
            return i
    return -1


LETTERS = " _-,;:!?.'\"()[]{}@*/\\&#%`^+<=>|~$0123456789abcdefghijklmnopqrstuvwxyz"


class Choice:
    """Tiles to pick from at random."""

    def __init__(self, found, by_size=True):
        """found: (the tile, its category, its place there), in the order that the renderer goes through them."""
        if by_size:
            found = sorted(found, key=lambda f: f[0]["sz"])
        self.tiles = [f[0] for f in found]
        self.sizes = np.array([t["sz"] for t in self.tiles], np.int64).reshape(-1, 2)
        specs = [(list(t.get("specs") or []) + [-1] * (w * h))[:w * h] for t in self.tiles for w, h in [t["sz"]]]
        self.starts = np.cumsum([0] + [len(s) for s in specs])[:-1].astype(np.int64)
        self.specs = np.array([v for s in specs for v in s], np.int64)
        if by_size:
            self.address = np.array([f[1] << 12 | f[2] for f in found], np.int64)
        else:       # by name, the way .NET sorts text
            self.address = np.empty(len(found), np.int64)
            order = sorted(range(len(found)), key=lambda i: [LETTERS.find(c) for c in self.tiles[i]["nm"].lower() + '"'])
            self.address[order] = range(len(found))
        self.chance = np.array([rarity(t) or 3 * (t["nm"] == "Big Stone Marked") for t in self.tiles], np.int64)


def rarity(t):
    tags = t.get("tags") or []
    return 1 if "chaoticStone2 : rare" in tags else 2 if "chaoticStone2 : very rare" in tags else 0


def choices(assets, name):
    """The tiles that a material picks from. For Chaotic Stone 2, also the small stones."""
    if name in assets.choices:
        return assets.choices[name]
    cats, extra = assets.categories, None
    every = [(t, q, i) for q, (_, tiles) in enumerate(cats) for i, t in enumerate(tiles)]
    if name in PICKS:
        use, never, only = PICKS[name]
        found = [(t, q, i) for c in use for q, (cat, tiles) in enumerate(cats) if cat == c for i, t in enumerate(tiles)
                 if max(t["sz"]) <= 8 and not isinstance(t.get("specs2"), list) and t["nm"] not in never
                 and (only is None or t["nm"] in only)]
        found = Choice(found)
    elif name == "Random Metal":
        found = Choice([f for f in every if "randomMetal" in (f[0].get("tags") or []) or f[0]["nm"] in RANDOM_METAL])
    elif name == "Chaotic Stone 2":
        stones = [f for f in every if rarity(f[0]) or "chaoticStone2" in (f[0].get("tags") or []) or f[0]["nm"] in STONES]
        found = Choice([f for f in stones if min(f[0]["sz"]) > 1])
        extra = [f[0] for f in stones if min(f[0]["sz"]) <= 1]
    elif name == "Dune Sand":
        found = [f[0] for f in every if f[0].get("tp") == "voxelStructSandType" and tuple(f[0]["sz"]) == (1, 1)]
    else:
        found = Choice([f for f in every if "notChaos" not in (f[0].get("tags") or [])
                        and any(s > 0 for s in f[0].get("specs") or [])], by_size=False)
    assets.choices[name] = found, extra
    return assets.choices[name]


def place(assets, lv, l, name, draw):
    """The tiles that a material turns into on one layer: (x, y, tile, state of the random numbers), in order.

    draw: gets (random, x, y, tile), and has to use up as many random numbers as drawing the tile does.
    """
    (W, H), seed, geo = lv.size, lv.seed, lv.geo[..., l]
    mine = (lv.material[..., l] == lv.name_ids.get(name, -9)) & (geo > 0)
    random, state = Random(seed + l + 1), np.zeros(1, np.int64)
    cats, out = assets.by_category, []
    cells = np.argwhere(mine)
    state[0] = random.seed
    first = numbers(state, len(cells), W + H)
    random.seed = int(state[0])
    cells = [(x, y) for x, y in cells[np.lexsort((cells[:, 1], cells[:, 0], first))].tolist()]

    def put(x, y, t):
        out.append((x, y, t, random.seed))
        draw(random, x, y, t)

    def root(x, y, t):
        return x + (t["sz"][0] + 1) // 2 - 1, y + (t["sz"][1] + 1) // 2 - 1

    def reseed(x, y):
        random.seed = (seed + l + 1 + x + 1 + (y + 1) * W) & 0xffffffff

    def pick(options, top, how, x, y):
        state[0] = random.seed
        i = fit(state, top, how, options.sizes, options.specs, options.starts, options.address, options.chance, geo, block,
                used, x, y)
        random.seed = int(state[0])
        return options.tiles[i] if i >= 0 else None

    category, shapes = TILED[name]
    if category:
        odd = cats.get(category, [])
        for x, y in reversed(cells):
            i = shapes.get(int(geo[x, y]))
            if i is not None and i < len(odd):
                put(x, y, odd[i])
        if name in ("4Mosaic", "3DBricks"):
            return out
    all_cells = cells
    left = [c for c in cells if geo[c] == 1 or geo[c] == 6 and name == "Temple Stone"] if name != "Chaotic Greeble" else cells
    block, used = np.zeros((W, H), bool), np.zeros((W, H), bool)
    for c in left:
        block[c] = True

    if name in ("Chaotic Stone", "Tiled Stone"):
        small, big = cats["Stone"][0], cats["Stone"][1]
        gone, there = set(), set(left)
        for x, y in left:
            if (x, y) in gone or name == "Tiled Stone" and (y % 2 or not (x + 1 + (y % 4 == 0)) % 2):
                continue
            others = [(x + 1, y), (x, y + 1), (x + 1, y + 1)]
            if all(c in there and c not in gone for c in others):
                put(x, y, big)
                gone.update(others, [(x, y)])
        left = [c for c in left if c not in gone]
        while left:
            if name == "Chaotic Stone":
                random.seed = (seed + len(left)) & 0xffffffff
            put(*left.pop(random(len(left)) - 1), small)
    elif name in PICKS or name == "Random Metal":
        options = choices(assets, name)[0]
        for x, y in left:
            if not used[x, y]:
                reseed(x, y)
                t = pick(options, 1000, 0, x, y)
                if t:
                    put(*root(x, y, t), t)
    elif name == "Chaotic Stone 2":
        options, small = choices(assets, name)
        i = 0
        while i < len(left):
            x, y = left[i]
            reseed(x, y)
            t = None if used[x, y] else pick(options, 500, 1, x, y)
            if t:
                put(*root(x, y, t), t)
                left = [c for c in left if not used[c]]
            i += 1
        while left and small:
            i, t = random(len(left)) - 1, small[random(len(small)) - 1]
            again = (random(8) != 1 and rarity(t) == 1, random(16) != 1 and rarity(t) == 2)
            if any(again):
                t = small[random(len(small)) - 1]
            put(*left.pop(i), t)
    elif name == "Dune Sand":
        options, random.seed = choices(assets, name)[0], seed + l + 1
        for x, y in reversed(left):
            if options:
                put(x, y, options[random(len(options)) - 1])
    elif name == "Temple Stone":
        _temple(cats, all_cells, left, mine & (geo == 1), random, put)
    else:
        options, random.seed = choices(assets, name)[0], seed + l + 1
        for _ in range(len(left)):
            if not left:
                break
            x, y = left[random(len(left)) - 1]
            t = pick(options, 10000, 2, x, y)
            if t:
                put(*root(x, y, t), t)
                left = [c for c in left if block[c]]
    return out


def _temple(cats, cells, left, mine, random, put):
    tiles = cats.get("Temple Stone", [])
    if len(tiles) < 9:
        return
    W, H = mine.shape
    corners = [set() for _ in range(4)]
    left = list(left)

    def solid(x, y):
        return mine[min(W - 1, max(0, x)), min(H - 1, max(0, y))]

    def drop(c):
        if c in left:
            left.remove(c)

    for x, y in cells:
        a, b = (x + 1) % 6, (y + 1) % 4
        if (b == 0 and a == 0 or b == 2 and a == 3) and all(solid(x + i, y + j) for i, j in TEMPLE_BIG):
            put(x, y, tiles[1])
            for group, (i, j) in zip(corners, ((-1, -1), (2, -1), (2, 1), (-1, 1))):
                group.add((x + i, y + j))
            for i, j in TEMPLE_BIG:
                drop((x + i, y + j))
    for c in corners[0] & corners[2] | corners[1] & corners[3]:
        drop(c)
    taken = set().union(*corners)
    while left:
        x, y = c = left[random(len(left)) - 1]
        group = next((i for i in range(4) if c in corners[i]), None)
        around = [(x + i, y + j) for i, j in TEMPLE_MEDIUM]
        if group is not None:
            put(x, y, tiles[(6, 7, 4, 5)[group]])
        elif all(solid(*a) and a not in taken and a in left for a in around):
            put(x, y, tiles[8])
            for a in around:
                drop(a)
        else:
            for a, at in (((x - 1, y), x - 1), ((x + 1, y), x)):
                if solid(*a) and a in left and a not in taken:
                    put(at, y, tiles[2])
                    drop(a)
                    break
            else:
                put(x, y, tiles[3])
        drop(c)


# ---- drawing whole layers of a material ------------------------------------------------------------------------------

class MaterialDrawer:
    """Draws the materials that need a lot of pieces."""

    def __init__(self, assets):
        self.assets, self.out = assets, None

    def draw(self, px, lv, l, name, cells, same, trash_same, clip):
        """Returns the props that large trash has: (sublayer, name, corners, seed)."""
        image, names = self.assets.image, []
        geo, seed, more = lv.geo, lv.seed, []
        solid = (geo == 1) & ((lv.objects & (1 << 11)) == 0)
        if name in ("Small Pipes", "Trash"):
            img = [image("pipeTiles2"), -1, image("frameWork")] if name[0] == "S" else [image("trashTiles3"), image("assortedTrash"), -1]
            fn = pipes
        elif name in ("LargeTrash", "MegaTrash"):
            img = [image(n) for n in ("largeTrashTiles", "trashTiles3", "assortedTrash", "bigJunk", "pxl")]
            names, fn = self.assets.trash_props(name == "MegaTrash"), junk
            props, found = np.zeros((len(cells) * 4, 6)), np.zeros(1, np.int64)
            same, more = np.stack([same, trash_same]), [len(names)]
        elif name == "Rocks":
            img, fn = [image("rockTiles")], rocks
        elif name == "Rough Rock":
            img, fn = [image("rockTiles"), image("roughRock"), image("pxl")], rough
        elif name == "Ridge":
            img, fn = [image("ridgeBase"), image("ridgeRocks")], ridges
        elif name == "Sandy Dirt":
            img, fn = [image("Sandy DirtSTile")], sand
        elif name == "Dirt":
            img, fn = [image("rubbleGraf%d" % i) for i in range(1, 5)] + [image("dirtTiles"), image("pxl")], dirt
            more = [np.array([self.assets.w[i] for i in img]), np.array([self.assets.h[i] for i in img])]
        else:
            circuits = "Circuits" in name
            img = [image("random PipesImage2" if name == "Random Pipes" else "circuitsImage" if circuits else "dense PipesImage")]
            fn, more = (random_pipes, []) if name == "Random Pipes" else (dense, [name.startswith("Shallow"), circuits])
        if self.out is None:
            self.out = np.empty((CHUNK, WIDTH))
        start, img = 0, np.array(img, np.int64)
        while start < len(cells):
            if fn is junk:
                start, n = fn(self.out, props, found, cells, start, geo, same, seed, l, img, *more)
            elif fn is dense or fn is random_pipes:
                start, n = fn(self.out, cells, start, geo, same, solid, seed, l, img, *more)
            else:
                start, n = fn(self.out, cells, start, geo, same, seed, l, img, *more)
            K.stretch(px, self.out[:n], *self.assets.lookup(), *clip)
        if fn is not junk:
            return []
        out = []
        for layer, which, x, y, turn, s in props[:found[0]].tolist():
            t, (w, h) = names[int(which)][:2]
            out.append((int(layer), names[int(which)], turned(complex(x, y), w * 10, h * 10, turn), int(s)))
        return out
