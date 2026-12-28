"""The inner loops. Compiled by numba; the first run takes a little while, then it is cached on disk.

`px` is the room as [y, x, sublayer]: 30 sublayers, plus 3 temporary "front" planes. Each value is a colour code:
0 empty, 1 shadow, 2 base, 3 highlight, 4-9 the same with an effect colour. Bit 128 means sunlit.
"""
import numpy as np
from numba import njit, prange

# job columns: image, sx, sy, sw, sh, dx, dy, dw, dh, first layer, last layer (exclusive), colour, mask
# colour: 0 = take it from the image. mask: 0 none, 2-5 cut to that slope, 9 only paint over solid pixels
JOB = 13


@njit(cache=True, nogil=True, parallel=True)
def blit(px, jobs, atlas, off, aw, ah, x0, y0, x1, y1):
    bands = 16
    step = (y1 - y0 + bands - 1) // bands
    for b in prange(bands):
        by0 = y0 + b * step
        by1 = min(y1, by0 + step)
        for j in range(jobs.shape[0]):
            img, sx, sy, sw, sh, dx, dy, dw, dh, la, lb, colour, mask = jobs[j]
            ya, yb = max(by0, dy), min(by1, dy + dh)
            if ya >= yb:
                continue
            xa, xb = max(x0, dx), min(x1, dx + dw)
            if xa >= xb:
                continue
            base, w, h = off[img], aw[img], ah[img]
            for y in range(ya, yb):
                v = sy + (y - dy if sh == dh else (y - dy) * sh // dh)
                if v < 0 or v >= h:
                    continue
                for x in range(xa, xb):
                    u = sx + (x - dx if sw == dw else (x - dx) * sw // dw)
                    if u < 0 or u >= w:
                        continue
                    c = atlas[base + v * w + u]
                    if c == 0:
                        continue
                    if mask:
                        i, k = x - dx, y - dy
                        if mask == 2 and i > k:
                            continue
                        if mask == 3 and i + k < 19:
                            continue
                        if mask == 4 and i + k > 19:
                            continue
                        if mask == 5 and k > i:
                            continue
                        if mask == 9 and px[y, x, la] == 0:
                            continue
                    if colour:
                        c = colour
                    for l in range(la, lb):
                        px[y, x, l] = c


@njit(cache=True, nogil=True, parallel=True)
def clear(px, x0, y0, x1, y1):
    for y in prange(y0, y1):
        px[y, x0:x1, :] = 0


@njit(cache=True, nogil=True, parallel=True)
def merge_front(px, x0, y0, x1, y1):
    for y in prange(y0, y1):
        for x in range(x0, x1):
            for g in range(3):
                c = px[y, x, 30 + g]
                if c:
                    px[y, x, g * 10] = c


@njit(cache=True, nogil=True)
def _hash(a):
    a = (a ^ (a >> 15)) * 0x2c1b3c6d & 0xffffffff
    a = (a ^ (a >> 12)) * 0x297a2d39 & 0xffffffff
    return (a ^ (a >> 15)) & 0xffffffff


@njit(cache=True, nogil=True)
def warp(px, hom, img, w, h, sx, sy, la, lb, bevel, x0, y0, x1, y1):
    """Paint an image through a 3x3 output->source mapping (props can be rotated and stretched)."""
    for y in range(y0, y1):
        for x in range(x0, x1):
            fx, fy = x + 0.5, y + 0.5
            d = hom[2, 0] * fx + hom[2, 1] * fy + hom[2, 2]
            if d == 0:
                continue
            u = (hom[0, 0] * fx + hom[0, 1] * fy + hom[0, 2]) / d
            v = (hom[1, 0] * fx + hom[1, 1] * fy + hom[1, 2]) / d
            if u < 0 or v < 0 or u >= w or v >= h:
                continue
            c = _at(img, sx + int(u), sy + int(v))
            if c == 0:
                continue
            if bevel:
                c = 2
                for k in range(bevel, 0, -1):
                    for s, code in ((-k, 3), (k, 1)):
                        uu = u + (hom[0, 0] + hom[0, 1]) * s / d
                        vv = v + (hom[1, 0] + hom[1, 1]) * s / d
                        if uu < 0 or vv < 0 or uu >= w or vv >= h or _at(img, sx + int(uu), sy + int(vv)) == 0:
                            c = code
            for l in range(la, lb):
                px[y, x, l] = c


@njit(cache=True, nogil=True)
def _at(img, u, v):
    if u < 0 or v < 0 or v >= img.shape[0] or u >= img.shape[1]:
        return 0
    return img[v, u]


@njit(cache=True, nogil=True)
def warp_soft(px, hom, img, w, h, sx, sy, dp, thick, exponent, round_, x0, y0, x1, y1):
    """Soft props store a height map in green; the slope of it gives light and shadow."""
    for y in range(y0, y1):
        for x in range(x0, x1):
            fx, fy = x + 0.5, y + 0.5
            d = hom[2, 0] * fx + hom[2, 1] * fy + hom[2, 2]
            if d == 0:
                continue
            u = int((hom[0, 0] * fx + hom[0, 1] * fy + hom[0, 2]) / d)
            v = int((hom[1, 0] * fx + hom[1, 1] * fy + hom[1, 2]) / d)
            if u < 0 or v < 0 or u >= w or v >= h or sy + v >= img.shape[0] or sx + u >= img.shape[1]:
                continue
            g = int(img[sy + v, sx + u])
            if g == 0:
                continue
            a = int(img[sy + max(0, v - 1), sx + max(0, u - 1)])
            b = int(img[min(img.shape[0] - 1, sy + v + 1), min(img.shape[1] - 1, sx + u + 1)])
            slope = (b - a) / 255.0
            c = 3 if slope > 0.04 else (1 if slope < -0.09 else 2)
            depth = (1 - g / 255.0) ** exponent
            first = dp + int(depth * thick)
            last = dp + (thick - int(depth * thick) if round_ else thick)
            for l in range(max(0, first), min(30, max(first + 1, last))):
                px[y, x, l] = c


@njit(cache=True, nogil=True, parallel=True)
def slime(px, amount, solid, open_area, repeats, la, lb, seed, cx0, cy0, cx1, cy1, x0, y0, x1, y1):
    """Drips: pick random pixels and pull their colour downwards."""
    for band in prange((cy1 - cy0 + 3) // 4):
        for cy in range(cy0 + band * 4, min(cy1, cy0 + band * 4 + 4)):
            for cx in range(cx0, cx1):
                m = amount[cx, cy]
                if m <= 0:
                    continue
                r = _hash(seed * 7919 + cx * 104729 + cy * 1299709)
                for lr in range(29, -1, -1):
                    if lr < la or lr >= lb:
                        continue
                    g = 1 if 10 <= lr < 20 else 2
                    s = solid[cx, cy, g]
                    fc = open_area + (1 - open_area) * s
                    deep = lr % 10 == 0 or s == 0
                    n = int(m * (1.0 if deep else 0.2) * 0.01 * repeats * fc)
                    for _ in range(n):
                        r = _hash(r + 0x9e3779b9)
                        ox, oy = r % 20, (r >> 5) % 20
                        if not deep:
                            if r & 0x10000:
                                ox = 19 * ((r >> 17) & 1)
                            else:
                                oy = 19 * ((r >> 17) & 1)
                        x, y = cx * 20 + ox, cy * 20 + oy
                        c = px[y, x, lr]
                        if c == 0:
                            continue
                        length = 3 + (r >> 18) % (1 + (r >> 21) % (1 + (r >> 24) % 6)) + 1
                        l = min(29, lr + ((r >> 27) & 1))
                        x += (r >> 28) & 1
                        side = x + (1 if (r >> 29) & 1 else -1)
                        for yy in range(max(y0, y), min(y1, y + length)):
                            if x0 <= x < x1:
                                px[yy, x, l] = c
                            if x0 <= side < x1 and y < yy < y + length - 1:
                                px[yy, side, l] = c


@njit(cache=True, nogil=True, parallel=True)
def dark_slime(px, amount, solid, la, lb, seed, cx0, cy0, cx1, cy1, x0, y0, x1, y1):
    """Long streaks in a random shade, only where there is solid material above and below."""
    H = px.shape[0]
    for band in prange((cy1 - cy0 + 3) // 4):
        for cy in range(cy0 + band * 4, min(cy1, cy0 + band * 4 + 4)):
            for cx in range(cx0, cx1):
                m = amount[cx, cy]
                if m <= 0:
                    continue
                r = _hash(seed * 6151 + cx * 104729 + cy * 1299709)
                for l in range(la, lb):
                    s = solid[cx, cy, l // 10]
                    deep = l % 10 == 0 or s == 0
                    for _ in range(int(m * (1.0 if deep else 0.2) * 0.8 * s)):
                        r = _hash(r + 0x9e3779b9)
                        ox, oy = r % 20, (r >> 5) % 20
                        if not deep:
                            if r & 0x10000:
                                ox = 19 * ((r >> 17) & 1)
                            else:
                                oy = 19 * ((r >> 17) & 1)
                        x, y, n = cx * 20 + ox, cy * 20 + oy, 1 + (r >> 18) % 40
                        if px[y, x, l] == 0 or y + n >= H or px[y + n, x, l] == 0:
                            continue
                        c = 1 + (r >> 24) % 3
                        side = x + (1 if (r >> 29) & 1 else -1)
                        for yy in range(max(y0, y), min(y1, y + n)):
                            if x0 <= x < x1:
                                px[yy, x, l] = c
                            if x0 <= side < x1 and y < yy < y + n - 1:
                                px[yy, side, l] = c


@njit(cache=True, nogil=True, parallel=True)
def black_goo(px, goo, amount, extra, seed, x0, y0, x1, y1):
    """Fill solid ground with black, except in a ragged band next to open air. goo: 1 = green rim, 2 = black."""
    H, W = px.shape[0], px.shape[1]
    for y in prange(y0, y1):
        for x in range(x0, x1):
            goo[y, x] = 2 if amount[x // 20, y // 20] > 0 else 0
    reach = 24
    for band in prange(16):
        step = (y1 - y0 + 15) // 16
        by0, by1 = y0 + band * step, min(y1, y0 + (band + 1) * step)
        for sy in range(max(0, by0 - reach) // 2 * 2, min(H, by1 + reach), 2):
            for sx in range(max(0, x0 - reach) // 2 * 2, min(W, x1 + reach), 2):
                if px[sy, sx, 0]:
                    continue
                near = False
                for ox, oy in ((-3, 0), (3, 0), (0, -3), (0, 3)):
                    a, b = sx + ox, sy + oy
                    if 0 <= a < W and 0 <= b < H and px[b, a, 0]:
                        near = True
                if not near:
                    # a 2x2 block can start in the band above this one
                    for yy in range(max(by0, sy), min(by1, sy + 2)):
                        for xx in range(max(x0, sx), min(x1, sx + 2)):
                            goo[yy, xx] = 0
                    continue
                r = _hash(sx * 73856093 ^ sy * 19349663 ^ seed)
                inner = 6 + (r & 0xff) % (1 + ((r >> 8) & 0xff) % 11) + extra
                outer = max(inner + 1, 7 + ((r >> 16) & 0xff) % (1 + ((r >> 24) & 0xff) % 14) + extra)
                for yy in range(max(by0, sy - outer), min(by1, sy + outer + 1)):
                    for xx in range(max(x0, sx - outer), min(x1, sx + outer + 1)):
                        d = (yy - sy) ** 2 + (xx - sx) ** 2
                        if d <= inner * inner:
                            goo[yy, xx] = 0
                        elif d <= outer * outer and goo[yy, xx] == 2:
                            goo[yy, xx] = 1
    for y in prange(y0, y1):
        for x in range(x0, x1):
            if goo[y, x]:
                px[y, x, 0] = 1 if goo[y, x] == 2 else 2


LIGHT_MARGIN = 300      # the renderer adds the 150 pixel light margin twice, so this copies that


@njit(cache=True, nogil=True, parallel=True)
def light(px, lamp, goo, reach, vx, vy, flat):
    """Follow each light ray backwards through the sublayers until it hits something solid.

    reach[y, x] becomes the last sublayer that ray gets to (-1 = never lit).
    """
    H, W = px.shape[0], px.shape[1]
    LH, LW = lamp.shape
    ox, oy = np.zeros((30, flat), np.int64), np.zeros((30, flat), np.int64)
    fx = fy = 0.0
    for l in range(30):
        for q in range(flat):
            ox[l, q], oy[l, q] = int(np.round(fx)) - LIGHT_MARGIN, int(np.round(fy)) - LIGHT_MARGIN
            fx += vx
            fy += vy
    for b in prange(LH):
        for a in range(LW):
            if lamp[b, a] == 0:
                reach[b, a] = -1
                continue
            gx, gy = a - LIGHT_MARGIN, b - LIGHT_MARGIN
            if 0 <= gx < W and 0 <= gy < H and goo[gy, gx] == 2:
                reach[b, a] = -1
                continue
            last = 29
            for l in range(30):
                hit = False
                for q in range(flat):
                    x, y = a + ox[l, q], b + oy[l, q]
                    if 0 <= x < W and 0 <= y < H and px[y, x, l]:
                        hit = True
                        break
                if hit:
                    last = l
                    break
            reach[b, a] = last
    for y in prange(H):
        for x in range(W):
            for l in range(30):
                c = px[y, x, l] & 127
                if c == 0:
                    continue
                for k in range(5):
                    a = x + (1 if k == 1 else (-1 if k == 2 else 0))
                    b = y + (1 if k == 3 else (-1 if k == 4 else 0))
                    ok = True
                    for q in range(flat):
                        aa, bb = a - ox[l, q], b - oy[l, q]
                        if aa < 0 or bb < 0 or aa >= LW or bb >= LH or reach[bb, aa] < l:
                            ok = False
                            break
                    if ok:
                        c |= 128
                        break
                px[y, x, l] = c


@njit(cache=True, nogil=True, parallel=True)
def unlight(px):
    for y in prange(px.shape[0]):
        for x in range(px.shape[1]):
            for l in range(30):
                px[y, x, l] &= 127


@njit(cache=True, nogil=True, parallel=True)
def compose(px, out, left, top, camx, camy, corners, lut, sky):
    """Flatten the sublayers with the same perspective the game render has for this camera."""
    H, W = px.shape[0], px.shape[1]
    oh, ow = out.shape
    bent = False
    for k in range(4):
        if corners[k, 0] != 0 or corners[k, 1] != 0:
            bent = True
    xs, ys = np.empty((ow, 30), np.int32), np.empty((oh, 30), np.int32)
    cy = 800.0 / 3
    for l in range(30):
        k = 1 + 0.0025 * (l - 5)
        for i in range(ow):
            xs[i, l] = int(np.floor((i + 0.5 + left - camx - 700) * k + 700 + camx))
        for j in range(oh):
            ys[j, l] = int(np.floor((j + 0.5 + top - camy - cy) * k + cy + camy))
    for j in prange(oh):
        for i in range(ow):
            c = sky
            for l in range(30):
                x, y = xs[i, l], ys[j, l]
                if bent:
                    u = min(1.0, max(0.0, (x - camx + 300) / 2000.0))
                    v = min(1.0, max(0.0, (y - camy + 200) / 1200.0))
                    f = (l - 5) * 3.75
                    a, b, cc, d = (1 - u) * (1 - v), u * (1 - v), u * v, (1 - u) * v
                    x -= int(f * (a * corners[0, 0] + b * corners[1, 0] + cc * corners[2, 0] + d * corners[3, 0]))
                    y -= int(f * (a * corners[0, 1] + b * corners[1, 1] + cc * corners[2, 1] + d * corners[3, 1]))
                if x < 0 or y < 0 or x >= W or y >= H:
                    continue
                p = px[y, x, l]
                if p:
                    c = lut[l, p >> 7, p & 15]
                    break
            out[j, i] = c


@njit(cache=True, nogil=True, parallel=True)
def show(out, back, bl, bt, real, rl, rt, use_real, x0, y0, s, clip, water_y, water_r):
    """Scale the picture into the window. out is [h, w, 3]; x0, y0 is the room pixel in the window's corner."""
    h, w = out.shape[0], out.shape[1]
    n = 1 if abs(s - np.round(s)) < 0.01 else 2         # average 2x2 samples unless the scale is a whole number
    for j in prange(h):
        for i in range(w):
            r = g = b = 0
            for v in range(n):
                for u in range(n):
                    x = int(np.floor(x0 + (i + (u + 0.5) / n) / s))
                    y = int(np.floor(y0 + (j + (v + 0.5) / n) / s))
                    c = 0x18181c
                    if clip[0] <= x < clip[2] and clip[1] <= y < clip[3]:
                        if use_real and 0 <= x - rl < real.shape[1] and 0 <= y - rt < real.shape[0]:
                            c = int(real[y - rt, x - rl])
                        elif 0 <= x - bl < back.shape[1] and 0 <= y - bt < back.shape[0]:
                            c = int(back[y - bt, x - bl])
                    cr, cg, cb = (c >> 16) & 255, (c >> 8) & 255, c & 255
                    if y >= water_y and 0 <= x < water_r:
                        cr, cg, cb = (cr * 7 + 40 * 3) // 10, (cg * 7 + 90 * 3) // 10, (cb * 7 + 130 * 3) // 10
                    r += cr
                    g += cg
                    b += cb
            out[j, i, 0], out[j, i, 1], out[j, i, 2] = r // (n * n), g // (n * n), b // (n * n)


@njit(cache=True, nogil=True, inline="always")
def _noise(tex, u, v):
    """Smoothed lookup in a repeating square texture, with v counted from the bottom."""
    n = tex.shape[0]
    x, y = u * n - 0.5, v * n - 0.5
    fx, fy = np.floor(x), np.floor(y)
    x0, y0 = int(fx) % n, int(fy) % n
    x1, y1 = (x0 + 1) % n, (y0 + 1) % n
    fx, fy = x - fx, y - fy
    return (tex[y0, x0] * (1 - fx) + tex[y0, x1] * fx) * (1 - fy) + (tex[y1, x0] * (1 - fx) + tex[y1, x1] * fx) * fy


@njit(cache=True, nogil=True, parallel=True)
def shade(codes, out, ox, oy, pal, decals, noise, light, grime, darkness, brightness, contrast, saturation, hue):
    """Colour a room the way the game's level shader does, with time standing still.

    codes: red | green << 8 | blue << 16 of the rendered room. ox, oy: its corner relative to the camera.
    pal: [row from the top, column, rgb], 0 to 1. noise: rows from the bottom.
    """
    h, w = codes.shape
    cos, sin, k = np.cos(hue), np.sin(hue), 0.57735
    adjust = darkness != 1 or brightness != 0 or contrast != 1 or saturation != 1 or hue != 0
    fog = min(1.0, max(0.0, 1 - pal[0, 9, 0]))
    turn = 2 * np.pi
    for j in prange(h):
        v = 1 - (j + oy + 0.5) / 800
        c = np.zeros(3)
        for i in range(w):
            code = codes[j, i]
            red, green, blue = int(code & 255), int((code >> 8) & 255), int((code >> 16) & 255)
            if red == 255 and green == 255 and blue == 255:
                for n in range(3):
                    c[n] = pal[0, 0, n]
            else:
                u = (i + ox + 0.5) / 1400
                floor = 1
                if green >= 16:
                    floor, green = 0, green - 16
                decal = green >= 8
                if decal:
                    green -= 8
                shadow = 1.0
                if red > 90:
                    red -= 90
                    shadow = 0.0
                kind = min(2, max(0, (red - 1) // 30))
                red = max(0, red - 1) % 30
                if shadow == 0 and light < 0.875:
                    s = _noise(noise, u * 0.5 - 0.003 * (red + 1), 1 - v * 0.5 - 0.003 * (red + 1))
                    s = 0.5 + np.sin(((s - v) % 1.0) * turn) * 0.5
                    shadow = min(1.0, max(0.0, (s - 0.5) * 6 + 0.5 - light * 4))
                d = red * floor
                for n in range(3):
                    c[n] = pal[4 - kind, d, n] * (1 - shadow) + pal[7 - kind, d, n] * shadow
                if green >= 4 and grime > 0:
                    s = 0.5 + 0.5 * np.sin((_noise(noise, u * 2, v * 2) * 4 + red / 12.0) * turn)
                    x = min(31, int(5.5 + s * 25))
                    for n in range(3):
                        c[n] += (pal[1, x, n] - c[n]) * 0.2 * grime
                if decal:
                    a = min(1.0, max(0.0, (red - 3.5) * 0.3))
                    a = 0.9 + (0.3 + 0.4 * shadow - 0.9) * a
                    for n in range(3):
                        t = decals[255 - blue, n]
                        if kind == 2:
                            t += (1 - t) * (0.2 - shadow * 0.1)
                        t += (pal[0, 1, n] - t) * red / 60.0
                        c[n] = (c[n] * 0.3 + t * 0.7) * (1 - a) + c[n] * t * 1.5 * a
                elif green == 1 or green == 2:
                    row, far, amount = green * 2, red / 30.0, blue / 255.0
                    for n in range(3):
                        near = pal[row, 30, n] * (1 - shadow) + pal[row, 31, n] * shadow
                        back = pal[row + 1, 30, n] * (1 - shadow) + pal[row + 1, 31, n] * shadow
                        c[n] += (near * (1 - far) + back * far - c[n]) * amount
                f = min(1.0, red * (0.5 + 0.5 * floor if red < 10 else 1.0) * fog / 30)
                for n in range(3):
                    c[n] += (pal[0, 1, n] - c[n]) * f
            if adjust:
                for n in range(3):
                    c[n] = (c[n] * darkness - 0.5) * contrast + 0.5
                grey = c[0] * 0.222 + c[1] * 0.707 + c[2] * 0.071
                r = grey + (c[0] - grey) * saturation
                g = grey + (c[1] - grey) * saturation
                b = grey + (c[2] - grey) * saturation
                dot = k * (r + g + b) * (1 - cos) * k
                c[0] = r * cos + k * (b - g) * sin + dot + brightness
                c[1] = g * cos + k * (r - b) * sin + dot + brightness
                c[2] = b * cos + k * (g - r) * sin + dot + brightness
            out[j, i] = np.uint32(0xff000000 | int(min(1.0, max(0.0, c[0])) * 255 + 0.001) << 16
                                  | int(min(1.0, max(0.0, c[1])) * 255 + 0.001) << 8
                                  | int(min(1.0, max(0.0, c[2])) * 255 + 0.001))
