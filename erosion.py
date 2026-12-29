"""The effects that eat away at a room or let it drip: slime, rust, barnacles, melting and so on.

They pick random pixels, look at what is there and change what is around it, up to thousands of times a cell. So this follows the
renderer's scripts (StandardEffects, LSlime and JoarEffects) by hand, in code that gets compiled, down to the order in which they ask
for random numbers.
"""
import math

import numpy as np
from numba import njit, prange

import kernels as K

# name: (which of the rules below, how many times for a cell at full strength, how much it also happens in open air)
KINDS = {"Slime": (0, 130, .5), "LSlime": (0, 130, .5), "SlimeX3": (0, 390, .5), "DecalsOnlySlime": (1, 130, .5), "Rust": (2, 60, .2),
         "Barnacles": (3, 60, .3), "Colored Barnacles": (4, 60, .3), "Clovers": (5, 20, .2), "Erode": (6, 80, .5), "Sand": (7, 80, .5),
         "Super Erode": (8, 60, .5), "Ultra Super Erode": (9, 60, .5), "Melt": (10, 60, .5), "Fat Slime": (11, 200, .5),
         "Roughen": (12, 30, .05), "Super Melt": (13, 50, .5), "Destructive Melt": (14, 50, .5), "Impacts": (15, 75, .05),
         "DarkSlime": (16, 80, 0)}
COLOURED = {4, 5, 7}                    # the ones that can put down an effect colour
STAMPS = ("rustDot", "barnacle1", "barnacle2", "4LCloverGraf", "3LCloverGraf", "SuperErodeMask", "blob", "roughenTexture",
          "destructiveMeltMask", "destructiveMeltDestroy", *(f"CloverRoot{i}" for i in range(1, 7)))
STRONG = ("rustDot", "barnacle2", "4LCloverGrad", "3LCloverGrad", "Impact1", "Impact2", "Impact3",
          *(f"CloverRoot{i}G" for i in range(1, 7)))


@njit(cache=True, nogil=True, inline="always")
def _random(s, top):
    return (K._draw(s) & 0x7fffffff) % top + 1 if top > 0 else 1


@njit(cache=True, nogil=True, inline="always")
def _has(sheet, y, x, l):
    """What a sheet has at a place, where 0 is nothing. A sheet that isn't in use has nothing anywhere."""
    if sheet.shape[0] == 1 or not (0 <= y < sheet.shape[0] and 0 <= x < sheet.shape[1]):
        return 0
    return sheet[y, x, l]


@njit(cache=True, nogil=True)
def _box(sheet, l, value, left, top, right, bottom, clip):
    for y in range(max(top, clip[1]), min(bottom, clip[3])):
        for x in range(max(left, clip[0]), min(right, clip[2])):
            sheet[y, x, l] = value


@njit(cache=True, nogil=True, error_model="numpy")
def _stamp(sheet, l, value, left, top, right, bottom, atlas, base, w, h, darkest, clip):
    """Put a value wherever a picture has something. darkest: use the picture itself, where that is stronger."""
    f = np.float32
    across, down = f(f(1) / f(right - left)), f(f(1) / f(bottom - top))
    for y in range(max(top, clip[1]), min(bottom, clip[3])):
        b = min(h - 1, int(f(f(f(y - top) + f(.5)) * down) * f(h)))
        for x in range(max(left, clip[0]), min(right, clip[2])):
            v = atlas[base + b * w + min(w - 1, int(f(f(f(x - left) + f(.5)) * across) * f(w)))]
            if darkest:
                sheet[y, x, l] = max(sheet[y, x, l], K._shade(v))
            elif v:
                sheet[y, x, l] = value


@njit(cache=True, nogil=True)
def _take(sheet, l, left, top, out):
    for y in range(out.shape[0]):
        for x in range(out.shape[1]):
            out[y, x] = _has(sheet, top + y, left + x, l)


@njit(cache=True, nogil=True)
def _give(sheet, l, piece, left, top, bottom, way, atlas, base, clip):
    """Put a piece back, stretched to another height. way: 0 all of it, 1 what isn't empty, 2 what is stronger.
    base: where the atlas has a mask that says which part of it, or -1."""
    f = np.float32
    h, w = piece.shape
    if bottom <= top:
        return
    down = f(f(1) / f(bottom - top))
    v = f(f(1) / f((bottom - top) * 2))
    for y in range(top, bottom):
        b = int(f(v * f(h)))
        v = f(v + down)
        if not clip[1] <= y < clip[3] or b >= h:
            continue
        for x in range(max(left, clip[0]), min(left + w, clip[2])):
            c = piece[b, x - left]
            if base >= 0 and not atlas[base + b * w + x - left] or way == 1 and c == 0 or way == 2 and c <= sheet[y, x, l]:
                continue
            sheet[y, x, l] = c


@njit(cache=True, nogil=True, inline="always")
def _near(s, l, first, last, three_d):
    """The layer that something ends up on: the same one or the one in front of it, or in 3D also the one behind."""
    if three_d:
        n = min(last, max(first, l - 2 + _random(s, 3)))
        return 6 if l == 6 and n == 5 else 5 if l == 5 and n == 6 else n
    return min(last, max(first, l - 1 + _random(s, 2)))


@njit(cache=True, nogil=True, inline="always")
def _spot(s, x, y, deep):
    """A random pixel of a cell, or only one from its edge."""
    if deep:
        a = _random(s, 20)
        return x + a, y + _random(s, 20)
    if _random(s, 2) == 1:
        a = 1 + 19 * (_random(s, 2) - 1)
        return x + a, y + _random(s, 20)
    a = _random(s, 20)
    return x + a, y + 1 + 19 * (_random(s, 2) - 1)


@njit(cache=True, nogil=True, error_model="numpy")
def erode(px, dc, fa, fb, kind, cells, amounts, seeds, solid, full, repeats, opened, first, last, three_d, spread, tones_too, letter, colour,
          stamps, strong, atlas, off, aw, ah, corner, clip):
    """cells: x, y of each cell in the order of a render. full: which cells have any kind of ground, by layer. first, last: the layers it is for. spread: painted and effect colours too.
    letter: 0 no effect colour, 1 A, 2 B."""
    s = np.empty(1, np.int64)
    f = np.float32
    grid = fa if letter == 1 else fb
    mask_w, mask_h = aw[stamps[8]], ah[stamps[8]]
    piece = np.empty((4, mask_h, mask_w), np.uint8)
    four = np.empty((4, 4), np.uint8)
    size = np.array([1, 1, 1, 1, 1, 1, 2, 1.5])
    painted = dc.shape[0] > 1
    for n in range(len(cells)):
        cx, cy = cells[n]
        s[0], m = seeds[n], amounts[n]
        x0, y0 = cx * 20, cy * 20
        if kind == 5 and m >= (15 if letter else 50):
            _clover_roots(px, grid, s, cx, cy, full, first, last, letter, colour, stamps, strong, atlas, off, aw, ah, clip)
        for d in range(1, 31):
            l = 30 - d
            # the front layers go by what is solid in the back, which is a mistake in the renderer
            ground = solid[cx, cy, 1 if 10 <= l < 20 else 2]
            deep = l % 10 == 0 or l > 19 or not ground
            inside = first <= l <= last
            for _ in range(int(math.floor(m * (0.2 + 0.8 * deep) * 0.01 * repeats * (opened + (1.0 - opened) * ground)))):
                x, y = _spot(s, x0, y0, deep)
                fx, fy = float(x), float(y)
                if 2 <= kind <= 9 and kind != 7:
                    a = -2 * math.pi * ((_random(s, 360) + 90) / 360.0)
                    far = 4 if kind < 6 else 2
                    fx, fy = x - math.cos(a) * far, y + math.sin(a) * far
                    x, y = K._whole(fx), K._whole(fy)
                if kind == 6 or kind == 8 or kind == 9:
                    here = _has(px, y, x, l) == 0
                    if kind == 6 and not (_random(s, 108) == 1) and not here:
                        continue
                    if kind == 9:
                        _random(s, 108)
                    if kind == 8 and not here:
                        continue
                    if kind == 6:
                        o = min(last, max(first, l + (0 if _random(s, 6) > 1 else 1)))
                        i = stamps[0]
                        for _ in range(6):
                            fx += _random(s, 5) - 3
                            fy += _random(s, 5) - 3
                            x, y, z = K._whole(fx), K._whole(fy), _random(s, 2) - 1
                            _stamp(px, o, 0, x - 2 + z, y - 2, x + 2 + z, y + 2, atlas, off[i], aw[i], ah[i], False, clip)
                    else:
                        if _random(s, 40 + (4 * l if l > 19 else 0)) > 1:
                            o = min(last, max(first, l))
                        else:
                            o = min(last, max(first, l - 2 + _random(s, 3)))
                        i, r = (stamps[5], 4) if kind == 8 else (stamps[6], 8)
                        for _ in range(6):
                            fx += _random(s, 7) - 4
                            fy += _random(s, 7) - 4
                            x, y = K._whole(fx), K._whole(fy)
                            _stamp(px, o, 0, x - r, y - r, x + r, y + r, atlas, off[i], aw[i], ah[i], False, clip)
                    continue
                c = _has(px, y, x, l) & 15 if inside else 0
                if kind == 15:
                    if not inside:
                        continue
                    chance = _random(s, 110)
                    if l <= 9:
                        chance = _random(s, 6)
                    elif l <= 19:
                        chance = _random(s, 90)
                    if chance != 1:
                        continue
                    which = _random(s, 8) - 1
                    for a in range(20):
                        for b in range(1, 21):
                            u, v = x - 15 + a, y - 15 + b
                            if _has(px, v, u, l) == 0 or not (clip[0] <= u < clip[2] and clip[1] <= v < clip[3]):
                                continue
                            for k in range(3):
                                i = strong[4 + k]
                                if b < ah[i] and a + which * 20 < aw[i] and atlas[off[i] + b * aw[i] + a + which * 20]:
                                    px[v, u, min(last, max(first, l + k))] = 0
                    continue
                if c == 0 and not (kind == 14 and inside):
                    continue
                cd, ca, cb = _has(dc, y, x, l), _has(fa, y, x, l), _has(fb, y, x, l)
                if kind == 0 or kind == 1:
                    z = _random(s, 2) - 1
                    length = 3 + _random(s, _random(s, _random(s, 6)))
                    o = _near(s, l, first, last, three_d) if kind == 0 else l
                    side = z + 1 if _random(s, 2) == 1 else z - 1
                    for left, top, bottom in ((x + z, y, y + length), (x + side, y + 1, y + length - 1)):
                        if kind == 0:
                            _box(px, o, c, left, top, left + 1, bottom, clip)
                        if cd and (spread or tones_too or kind == 1):
                            _box(dc, o, cd, left, top, left + 1, bottom, clip)
                        if spread or kind == 1:
                            if ca:
                                _box(fa, o, ca, left, top, left + 1, bottom, clip)
                            if cb:
                                _box(fb, o, cb, left, top, left + 1, bottom, clip)
                elif kind == 2:
                    z, i = _random(s, 2) - 1, stamps[0]
                    o = _near(s, l, first, last, True) if three_d else l
                    for sheet, v in ((px, c), (dc, cd if spread else 0), (fa, ca if spread else 0), (fb, cb if spread else 0)):
                        if v:
                            _stamp(sheet, o, v, x - 2 + z, y - 2, x + 2 + z, y + 2, atlas, off[i], aw[i], ah[i], False, clip)
                elif kind == 3 or kind == 4:
                    o = _near(s, l, first, last, three_d)
                    if _random(s, 2) == 2:
                        i, j = stamps[1], stamps[2]
                        _stamp(px, o, c, x - 3, y - 3, x + 4, y + 4, atlas, off[i], aw[i], ah[i], False, clip)
                        if spread and kind == 3:
                            for sheet, v in ((dc, cd), (fa, ca), (fb, cb)):
                                if v:
                                    _stamp(sheet, o, v, x - 3, y - 3, x + 4, y + 4, atlas, off[i], aw[i], ah[i], False, clip)
                        _stamp(px, o, colour if kind == 4 and letter else 1, x - 2, y - 2, x + 3, y + 3, atlas, off[j], aw[j], ah[j],
                               False, clip)
                        if kind == 4 and letter:
                            j = strong[1]
                            _stamp(grid, o, 0, x - 2, y - 2, x + 3, y + 3, atlas, off[j], aw[j], ah[j], True, clip)
                    else:
                        i, z = stamps[0], _random(s, 2) - 1
                        shade = colour if kind == 4 and letter else 1 if _random(s, 2) == 1 else c
                        _stamp(px, o, shade, x - 2 + z, y - 2, x + 2 + z, y + 2, atlas, off[i], aw[i], ah[i], False, clip)
                        if spread and kind == 3:
                            for sheet, v in ((dc, cd), (fa, ca), (fb, cb)):
                                if v:
                                    _stamp(sheet, o, v, x - 2 + z, y - 2, x + 2 + z, y + 2, atlas, off[i], aw[i], ah[i], False, clip)
                        if kind == 4 and letter:
                            i = strong[0]
                            _stamp(grid, o, 0, x - 2 + z, y - 2, x + 2 + z, y + 2, atlas, off[i], aw[i], ah[i], True, clip)
                elif kind == 5:
                    o = _near(s, l, first, last, three_d)
                    if o > 9 and _random(s, 2) != 1:
                        continue
                    k = size[_random(s, 8) - 1]
                    turn = _random(s, 360)
                    rare = _random(s, 60) == 1
                    shade = colour if letter else _random(s, 3)
                    _clover(px, dc, fa, fb, 0, o, shade, x, y, k, turn, stamps[3 if rare else 4], 1, atlas, off, aw, ah, corner, clip)
                    if letter:
                        _clover(px, dc, fa, fb, 1 + letter, o, 0, x, y, k, turn, strong[2 if rare else 3], 2, atlas, off, aw, ah, corner, clip)
                elif kind == 7:
                    o = min(last, max(first, l + (0 if _random(s, 6) > 1 else 1)))
                    for _ in range(6):
                        x += _random(s, 5) - 3
                        y += _random(s, 5) - 3
                        _random(s, 2)
                        if letter:
                            v = (4 if letter == 1 else 5) if _random(s, 2) == 1 else (8 if letter == 1 else 9)
                        elif c <= 3:
                            k = _random(s, 4) - 1
                            v = (1 if c > 1 else 2) if k % 2 == 0 else (3 if c < 3 else 2)
                            v += 9 if k > 1 else 0
                        else:
                            k = _random(s, 6) - 1
                            v = k % 3 + 1 + (9 if k > 2 else 0)
                        if clip[0] <= x < clip[2] and clip[1] <= y < clip[3]:
                            px[y, x, o] = v
                            if letter:
                                grid[y, x, o] = 255
                elif kind == 10:
                    for k, sheet in enumerate((px, dc, fa, fb)):
                        way = 1 if k < 2 else 2
                        if sheet.shape[0] == 1 or k and not spread:
                            continue
                        _take(sheet, l, x - 2, y - 2, four)
                        four[0, 0] = four[0, 3] = four[3, 0] = four[3, 3] = 0
                        _give(sheet, l, four, x - 2, y - 1, y + 3, way, atlas, -1, clip)
                elif kind == 11:
                    z = _random(s, 2) - 1
                    length = 3 + _random(s, _random(s, _random(s, 6)))
                    big, fat = _random(s, 3), _random(s, 2)
                    o = _near(s, l, first, last, three_d)
                    left, top, bottom = x + z, y, y + fat + length
                    for again in range(2):
                        if again:
                            left += 1 if _random(s, 2) == 1 else -1
                            top += 1
                            bottom -= 1
                        k = _random(s, 10)
                        _box(px, o, c if k < 8 else k - 7, left, top, left + big, bottom, clip)
                        if spread:
                            for sheet, v in ((dc, cd), (fa, ca), (fb, cb)):
                                if v:
                                    _box(sheet, o, v, left, top, left + big, bottom, clip)
                elif kind == 12:
                    if c != 2:
                        continue
                    i, which = stamps[7], _random(s, 20) - 1
                    for a in range(7):
                        for b in range(7):
                            u, v = x - 3 + a, y - 3 + b
                            if clip[0] <= u < clip[2] and clip[1] <= v < clip[3] and px[v, u, l] == 2:
                                if a + which * 7 < aw[i] and b < ah[i] and atlas[off[i] + b * aw[i] + a + which * 7]:
                                    px[v, u, l] = atlas[off[i] + b * aw[i] + a + which * 7]
                else:
                    left, top = K._whole(x - mask_w / 2.0), K._whole(y - mask_h / 2.0)
                    for k, sheet in enumerate((px, dc, fa, fb)):
                        _take(sheet, l, left, top, piece[k])
                    if kind == 14:
                        left += _random(s, 3) - 2
                        top += _random(s, 3) - 2
                    else:
                        base = off[stamps[8]]
                        for b in range(mask_h):
                            for a in range(mask_w):
                                if atlas[base + b * mask_w + a]:
                                    piece[:, b, a] = 0
                    down = _random(s, 7) * (m / 100.0)
                    o = _near(s, l, first, last, three_d)
                    if (l > 6) != (o > 6):
                        o = l
                    base = off[stamps[9]]
                    for k, sheet in enumerate((px, dc, fa, fb)):
                        if sheet.shape[0] == 1 or k and not spread:
                            continue
                        way = 1 if k < 2 else 2
                        if kind == 13:
                            _give(sheet, o, piece[k], left, top, K._whole(top + mask_h + down), way, atlas, -1, clip)
                            continue
                        _give(sheet, l, piece[k], left, top, K._whole(top + mask_h + down), 0, atlas, base, clip)
                        _give(sheet, o, piece[k], left, top, K._whole(top + mask_h + down * 0.5), way, atlas, base, clip)
                        if (c, cd, ca, cb)[k] == 0:
                            i = stamps[9]
                            _stamp(sheet, l, 0, left, top, left + mask_w, K._whole(top + mask_h + down), atlas, off[i], aw[i], ah[i],
                                   False, clip)


@njit(cache=True, nogil=True)
def _clover_roots(px, grid, s, cx, cy, full, first, last, letter, colour, stamps, strong, atlas, off, aw, ah, clip):
    """Clovers come with roots, on everything that isn't air."""
    for layer in range(first // 10, last // 10 + 1):
        if not full[cx, cy, layer]:
            continue
        x, y = cx * 20, cy * 20
        moved = -5 if _random(s, 2) == 1 else 5
        for half in range(2):
            l = layer * 10 + half * 5
            for by in (0, moved):
                n = _random(s, 6) - 1
                i, j = stamps[10 + n], strong[7 + n]
                a, b = x + by, y + by
                _stamp(px, l, colour if letter else 3, a, b, a + 20, b + 20, atlas, off[i], aw[i], ah[i], False, clip)
                if letter:
                    _stamp(grid, l, 0, a, b, a + 20, b + 20, atlas, off[j], aw[j], ah[j], True, clip)


@njit(cache=True, nogil=True)
def _clover(px, dc, fa, fb, target, l, shade, x, y, k, turn, i, ink, atlas, off, aw, ah, corner, clip):
    a = -2 * math.pi * ((turn + 90) / 360.0)
    ux, uy = -math.cos(a), math.sin(a)
    half, mx, my = 5.5 * k, x + 0.5 * k, y + 0.5 * k
    # the direction across, worked out the long way like the renderer
    dx, dy = ux + ux, uy + uy
    way = 1 if dy < 0 else -1
    slope = dy / dx if dx else 1.0
    if slope:
        turned = -1.0 / slope
        r = math.sqrt(1 + turned * turned)
        sx, sy = way / r, turned * way / r
    else:
        sx = sy = float(way)
    ax, ay, bx, by = ux * half, uy * half, sx * half, sy * half
    row = np.zeros((1, 20))
    row[0, :3] = target, l, 1
    row[0, 3:11] = mx + ax + bx, my + ay + by, mx + ax - bx, my + ay - by, mx - ax - bx, my - ay - by, mx - ax + bx, my - ay + by
    row[0, 11:] = 0, 0, aw[i], ah[i], i, ink, shade, 1, 1
    K._paint_rows(px, dc, fa, fb, row, atlas, off, aw, ah, corner[0], corner[1], clip[0], clip[1], clip[2], clip[3])


@njit(cache=True, nogil=True)
def dark_slime(px, cells, amounts, seeds, solid, first, last, clip):
    """Long streaks in a random shade, only from one solid place to another."""
    s = np.empty(1, np.int64)
    for n in range(len(cells)):
        cx, cy = cells[n]
        s[0], m = seeds[n], amounts[n]
        ground = 0
        for d in range(30):
            l = min(last, max(first, d))
            if l % 10 == 0:
                ground = solid[cx, cy, l // 10]
            deep = l % 10 == 0 or not ground
            for _ in range(int(math.floor(m * (0.2 + 0.8 * deep) * 0.01 * 80 * ground))):
                x, y = _spot(s, cx * 20, cy * 20, deep)
                if not first <= d <= last or _has(px, y, x, d) == 0:
                    continue
                length = _random(s, 40)
                if _has(px, y + length, x, d) == 0:
                    continue
                c = _random(s, 3)
                _box(px, l, c, x, y, x + 1, y + length, clip)
                x += -1 if _random(s, 2) == 1 else 1
                _box(px, l, c, x, y + 1, x + 1, y + length - 1, clip)


@njit(cache=True, nogil=True, parallel=True)
def _clear_goo(px, goo, cells, amounts, seeds, holes, more, atlas, base, w, h, clip):
    for n in prange(len(cells)):
        s = np.empty(1, np.int64)
        s[0] = seeds[n]
        cx, cy = cells[n]
        x, y = cx * 20, cy * 20
        if amounts[n] > 0 and holes[cx, cy]:
            for again in range(2):
                for sheet, size in ((0, 4), (1, 7)):
                    a, b = x + 10 - size - _random(s, _random(s, 9)), y + 10 - size - _random(s, _random(s, 9))
                    c = x + 10 + size + _random(s, _random(s, 9))
                    _stamp(goo, sheet, 0, a, b, c, y + 10 + size + _random(s, _random(s, 9)), atlas, base, w, h, False, clip)
        if amounts[n] > 0 and not more:
            continue
        for i in range(2, 21, 2):
            for j in range(2, 21, 2):
                if amounts[n] > 0 and _has(px, y + j, x + i, 0):
                    continue
                for sheet, size, extra in ((0, 6, 11), (1, 7, 14)):
                    a, b = x + i - size - _random(s, _random(s, extra)), y + j - size - _random(s, _random(s, extra))
                    c = x + i + size + _random(s, _random(s, extra))
                    _stamp(goo, sheet, 0, a, b, c, y + j + size + _random(s, _random(s, extra)), atlas, base, w, h, False, clip)


def draw_goo(px, dark, name, now, assets, matrix, holes, area, clip):
    """Black goo: everything turns black, except around open air and where the effect isn't. holes: which cells have a pipe entrance or
    a pipe in front of a wall. dark: gets a 2 for every black pixel and a 1 for its edge, which the light needs to know."""
    x0, y0, x1, y1 = area
    cells = np.stack(np.mgrid[x0:x1, y0:y1], -1).reshape(-1, 2).astype(np.int64)
    amounts = matrix[cells[:, 0], cells[:, 1]].astype(np.float64)
    seeds = now["effectSeed"] + cells[:, 0] + 1 + (cells[:, 1] + 1) * matrix.shape[0]
    left, top, right, bottom = clip
    goo = np.ones(px.shape[:2] + (2,), np.uint8)
    blob = assets.image("blob")
    atlas, off, aw, ah = assets.lookup()
    _clear_goo(px, goo, cells, amounts, seeds, holes, name == "BlackGoo", atlas, off[blob],
               aw[blob], ah[blob], np.array(clip, np.int64))
    goo, part = goo[top:bottom, left:right], px[top:bottom, left:right, 0]
    part[goo[..., 0] > 0] = 2
    part[goo[..., 1] > 0] = 1
    dark[top:bottom, left:right] = np.where(goo[..., 1] > 0, 2, goo[..., 0])


def draw(px, dc, fa, fb, name, now, assets, solid, full, matrix, corner, area, clip):
    """Draw one of these effects. area: which cells do something, clip: the pixels that may change."""
    kind, repeats, opened = KINDS[name]
    x0, y0, x1, y1 = area
    ys, xs = np.nonzero(matrix[x0:x1, y0:y1].T > 0)
    cells = np.stack([xs + x0, ys + y0], 1).astype(np.int64)
    amounts, clip = matrix[cells[:, 0], cells[:, 1]].astype(np.float64), np.array(clip, np.int64)
    seeds = now["effectSeed"] + cells[:, 0] + 1 + (cells[:, 1] + 1) * matrix.shape[0]
    layers = "All" if name == "LSlime" else now["lrSup"]
    first, last = {"1": (0, 9), "2": (10, 19), "3": (20, 29), "1:st and 2:nd": (0, 19), "2:nd and 3:rd": (10, 29)}.get(layers, (0, 29))
    if kind == 16:
        dark_slime(px, cells, amounts, seeds, solid, first, last, clip)
        return
    letter = now["gdLayer"] if kind == 5 else now["gdIndLayer"] if kind in COLOURED else "C"
    letter = {"A": 1, "B": 2}.get(letter, 0)
    stamps = np.array([assets.image(n) for n in STAMPS], np.int64)
    strong = np.array([assets.darkness(n) for n in STRONG], np.int64)
    erode(px, dc, fa, fb, kind, cells, amounts, seeds, solid, full, repeats, opened, first, last, bool(now["effectIn3D"]),
          bool(now["gradAf"]) and name != "LSlime", assets.option("Slime always affects editor decals") and name != "LSlime", letter,
          3 + letter, stamps, strong, *assets.lookup(), np.array(corner, np.int64), clip)
