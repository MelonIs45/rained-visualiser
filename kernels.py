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
def merge_front(px, g, x0, y0, x1, y1):
    """Put the front pictures of one of the three layers in place."""
    for y in prange(y0, y1):
        for x in range(x0, x1):
            c = px[y, x, 30 + g]
            if c:
                px[y, x, g * 10] = c


@njit(cache=True, nogil=True)
def _hash(a):
    a = (a ^ (a >> 15)) * 0x2c1b3c6d & 0xffffffff
    a = (a ^ (a >> 12)) * 0x297a2d39 & 0xffffffff
    return (a ^ (a >> 15)) & 0xffffffff


@njit(cache=True, nogil=True, inline="always", error_model="numpy")
def _undo(px, py, ax, ay, bx, by, cx, cy, dx, dy):
    """Where a point is inside four corners, across and down from 0 to 1, or -1 if it is outside."""
    k1x, k1y = cx - dx + ax - bx, cy - dy + ay - by
    k4x, k4y, k5x, k5y = bx - ax, by - ay, dx - ax, dy - ay
    qx, qy = px - ax, py - ay
    b = (ax - dx) * k4y - (ay - dy) * k4x - (k1x * qy - k1y * qx)
    c = qx * k4y - qy * k4x
    root = b * b - 4 * (k1x * k5y - k1y * k5x) * c
    if root < 0:
        return -1.0, -1.0
    root = np.sqrt(root)
    for way in (root, -root):
        v = -2 * c / (b + way)
        ex, ey = qx - k5x * v, qy - k5y * v
        u = (ex * ex + ey * ey) / ((k4x + k1x * v) * ex + (k4y + k1y * v) * ey)
        if 0 < u < 1 and 0 < v < 1:
            return u, v
    return -1.0, -1.0


QUAD = 17       # job columns: image, left, top, width, height, four corners as x and y, first layer, last, colour, bevel


@njit(cache=True, nogil=True, parallel=True, error_model="numpy")
def stretch(px, jobs, atlas, off, aw, ah, x0, y0, x1, y1):
    """Paint pieces of pictures into any four corners. colour: 0 = from the picture, 256 = remove what is there."""
    bands = 16
    step = (y1 - y0 + bands - 1) // bands
    for band in prange(bands):
        by0 = y0 + band * step
        by1 = min(y1, by0 + step)
        for n in range(jobs.shape[0]):
            j = jobs[n]
            ax, ay, bx, by, cx, cy, dx, dy = j[5], j[6], j[7], j[8], j[9], j[10], j[11], j[12]
            ya = max(by0, int(np.floor(min(ay, by, cy, dy))))
            yb = min(by1, int(np.ceil(max(ay, by, cy, dy))))
            if ya >= yb:
                continue
            xa = max(x0, int(np.floor(min(ax, bx, cx, dx))))
            xb = min(x1, int(np.ceil(max(ax, bx, cx, dx))))
            if xa >= xb:
                continue
            if (bx - ax) ** 2 + (by - ay) ** 2 < 0.1:       # the renderer opens up corners that touch
                far = np.sqrt((cx - bx) ** 2 + (cy - by) ** 2)
                if far > 0:
                    bx, by = bx + (cx - bx) / far * 0.25, by + (cy - by) / far * 0.25
            img = int(j[0])
            base, w, h = off[img], aw[img], ah[img]
            la, lb, colour, bevel = int(j[13]), int(j[14]), int(j[15]), int(j[16])
            for y in range(ya, yb):
                for x in range(xa, xb):
                    c = 0
                    s, t = _undo(x + 0.5, y + 0.5, ax, ay, bx, by, cx, cy, dx, dy)
                    if s > 0:
                        u, v = int(np.floor(j[1] + s * j[3])), int(np.floor(j[2] + t * j[4]))
                        if 0 <= u < w and 0 <= v < h:
                            c = atlas[base + v * w + u]
                    if c == 0:
                        continue
                    if bevel:
                        c = 2
                        for k in range(1, bevel + 1):
                            for side in range(6):
                                # dark where the shape ends below or to the right of here, light where it ends above
                                way = k if side < 3 else -k
                                ox, oy = (0 if side % 3 == 1 else way), (0 if side % 3 == 2 else way)
                                s, t = _undo(x + ox + 0.5, y + oy + 0.5, ax, ay, bx, by, cx, cy, dx, dy)
                                full = False
                                if s > 0:
                                    u, v = int(np.floor(j[1] + s * j[3])), int(np.floor(j[2] + t * j[4]))
                                    full = 0 <= u < w and 0 <= v < h and atlas[base + v * w + u] > 0
                                if not full:
                                    c = 1 if side < 3 else 3
                    if colour:
                        c = colour & 255
                    for l in range(la, lb):
                        px[y, x, l] = c


NO_TONES = np.zeros((1, 1, 1), np.uint8)


# ---- effects ---------------------------------------------------------------------------------------------------------

@njit(cache=True, nogil=True, inline="always")
def _derive(n):
    m = 0xffffffff
    n &= m
    s = n - (1 << 32) if n >> 31 else n
    v = ((((n << 13) & m) ^ n) - (s >> 21)) & m
    v = ((((v * v * 0x3d73 + 0xc0ae5) * v + 0xd208dd0d) & 0x7fffffff) + v) & m
    s = v - (1 << 32) if v >> 31 else v
    v = ((((v * 0x2000) & m) ^ v) - (s >> 21)) & m
    return v - (1 << 32) if v >> 31 else v


@njit(cache=True, nogil=True, inline="always")
def _draw(s):
    """The next of the renderer's random numbers, before it is cut down to a size. s: the seed, in an array of one."""
    n = s[0] or 1
    n = (n >> 1) ^ (0xA3000000 if n & 1 else 0)
    s[0] = n
    return _derive(n * 0x47)


@njit(cache=True, nogil=True)
def random_numbers(s, count):
    out = np.empty(count, np.int64)
    for i in range(count):
        out[i] = _draw(s)
    return out


@njit(cache=True, nogil=True)
def first_numbers(seeds, count):
    """The first random numbers for each of many seeds, which become what they are after that."""
    out, s = np.empty((len(seeds), count), np.int64), np.empty(1, np.int64)
    for k in range(len(seeds)):
        s[0] = seeds[k]
        for i in range(count):
            out[k, i] = _draw(s)
        seeds[k] = s[0]
    return out


@njit(cache=True, nogil=True, inline="always")
def _whole(v):
    return int(np.floor(v + 0.5)) if v >= 0 else -int(np.floor(0.5 - v))


@njit(cache=True, nogil=True, inline="always")
def _shade(v):
    """How strong an effect colour ends up. A render only keeps 32 shades of these."""
    return int(255.5 - int((255 - v) * 31 / 255 + 0.5) * (255 / 31))


@njit(cache=True, nogil=True, inline="always")
def _put(px, dc, fa, fb, target, y, x, l, value, ink, colour, one, two):
    """One pixel of a picture. ink: 0 also puts what is empty, 1 only what is full, 2 only what is darker, 3 as dark as can be,
    4 mixes with what is there. A mix of over 100% comes out strange, in a render too."""
    if target < 2:
        if value == 0 and ink == 1:
            return
        c = 0 if value == 0 else value if colour < 0 else colour
        if target == 0:
            px[y, x, l] = c
        else:
            dc[y, x, l] = c
        return
    if ink == 3:
        dark = 255 if value else 0
    else:
        if value == 0 and ink == 1:
            return
        v = min(255, 255 - value + max(0, colour))
        if one != 1:
            under = 255 if ink != 4 else 255 - fa[y, x, l] if target == 2 else 255 - fb[y, x, l]
            v = int(np.float32(under) * np.float32(1 - one) + np.float32(v) * np.float32(one)) & 255
        if two != 1:
            v = int(np.float32(255) * np.float32(1 - two) + np.float32(v) * np.float32(two))
        dark = _shade(255 - v)
    sheet = fa if target == 2 else fb
    if ink < 2 or ink == 4 or dark > sheet[y, x, l]:
        sheet[y, x, l] = dark


@njit(cache=True, nogil=True, inline="always", error_model="numpy")
def _undo_single(px, py, ax, ay, bx, by, cx, cy, dx, dy):
    """_undo with less exact numbers, because the renderer's mistakes in thin shapes come from those."""
    k1x, k1y = cx - dx + ax - bx, cy - dy + ay - by
    k4x, k4y, k5x, k5y = bx - ax, by - ay, dx - ax, dy - ay
    k2 = np.float32(-4) * (k1x * k5y - k1y * k5x)
    k3 = (ax - dx) * k4y - (ay - dy) * k4x
    qx, qy = px - ax, py - ay
    b = k3 - (k1x * qy - k1y * qx)
    c = qx * k4y - qy * k4x
    root = np.sqrt(b * b + k2 * c)
    half = np.float32(0.5)
    v = np.float32(-2) * c / (b + root)
    ex, ey = qx - k5x * v, qy - k5y * v
    u = (ex * ex + ey * ey) / ((k4x + k1x * v) * ex + (k4y + k1y * v) * ey)
    if not (abs(u - half) <= half and abs(v - half) <= half):
        v = np.float32(-2) * c / (b - root)
        ex, ey = qx - k5x * v, qy - k5y * v
        u = (ex * ex + ey * ey) / ((k4x + k1x * v) * ex + (k4y + k1y * v) * ey)
    if abs(u - half) < half and abs(v - half) < half:
        return u, v
    return np.float32(-1), np.float32(-1)


@njit(cache=True, nogil=True, error_model="numpy")
def _paint_rows(px, dc, fa, fb, rows, atlas, off, aw, ah, sx, sy, x0, y0, x1, y1):
    f = np.float32
    for n in range(rows.shape[0]):
        j = rows[n]
        target, l, img, ink, colour, one, two = int(j[0]), int(j[1]), int(j[15]), int(j[16]), int(j[17]), j[18], j[19]
        base, w, h = off[img], aw[img], ah[img]
        sl, st, sr, sb = f(j[11] / w), f(j[12] / h), f(j[13] / w), f(j[14] / h)
        if j[2] == 0:
            left, top, right, bottom = _whole(j[3]), _whole(j[4]), _whole(j[5]), _whole(j[6])
            if right <= left or bottom <= top or right <= x0 or left >= x1 or bottom <= y0 or top >= y1:
                continue
            across, down = f((sr - sl) / f(right - left)), f((sb - st) / f(bottom - top))
            u0, v0 = f((sr - sl) / f((right - left) * 2) + sl), f((sb - st) / f((bottom - top) * 2) + st)
            v = v0
            for y in range(top, min(bottom, y1)):
                if y >= y0:
                    b = int(f(v * f(h)))
                    inside = 0 <= v < 1
                    u, group = u0, u0
                    for x in range(left, min(right, x1)):
                        if ink != 2:        # it does eight at once then
                            k = (x - left) & 7
                            if k == 0 and x > left:
                                group = f(group + f(across * f(8)))
                            u = f(group + f(f(k) * across))
                        if x >= x0:
                            a = int(f(u * f(w)))
                            value = atlas[base + b * w + a] if inside and 0 <= u and a < w else 0
                            _put(px, dc, fa, fb, target, y, x, l, value, ink, colour, one, two)
                        if ink == 2:
                            u = f(u + across)
                v = f(v + down)
            continue
        # the renderer counts from the corner of what the camera sees
        ax, ay, bx, by = f(j[3] + sx), f(j[4] + sy), f(j[5] + sx), f(j[6] + sy)
        cx, cy, dx, dy = f(j[7] + sx), f(j[8] + sy), f(j[9] + sx), f(j[10] + sy)
        ya, yb = max(y0, int(min(ay, by, cy, dy)) - sy), min(y1, int(np.ceil(max(ay, by, cy, dy))) - sy)
        xa, xb = max(x0, int(min(ax, bx, cx, dx)) - sx), min(x1, int(np.ceil(max(ax, bx, cx, dx))) - sx)
        if not (ya < yb and xa < xb):
            continue
        if (bx - ax) * (bx - ax) + (by - ay) * (by - ay) < f(0.1):       # it opens up corners that touch
            far = np.sqrt((cx - bx) * (cx - bx) + (cy - by) * (cy - by))
            if far > 0:
                bx, by = bx + (cx - bx) / far * f(0.25), by + (cy - by) / far * f(0.25)
        for y in range(ya, yb):
            for x in range(xa, xb):
                s, t = _undo_single(f(x + sx) + f(0.5), f(y + sy) + f(0.5), ax, ay, bx, by, cx, cy, dx, dy)
                if s > 0:
                    u, v = f(sl + s * (sr - sl)), f(st + t * (sb - st))
                    value = atlas[base + int(v * f(h)) * w + int(u * f(w))] if 0 <= u < 1 and 0 <= v < 1 else 0
                    _put(px, dc, fa, fb, target, y, x, l, value, ink, colour, one, two)


@njit(cache=True, nogil=True, parallel=True)
def _paint_many(px, dc, fa, fb, rows, atlas, off, aw, ah, sx, sy, x0, y0, x1, y1):
    bands = 32
    step = (y1 - y0 + bands - 1) // bands
    for band in prange(bands):
        _paint_rows(px, dc, fa, fb, rows, atlas, off, aw, ah, sx, sy, x0, y0 + band * step, x1, min(y1, y0 + band * step + step))


def paint_rows(px, dc, fa, fb, rows, *rest):
    """Copy pieces of pictures onto the layers, exactly like the renderer's copyPixels. See lingo.ROW."""
    (_paint_many if len(rows) > 200 else _paint_rows)(px, dc, fa, fb, rows, *rest)


@njit(cache=True, nogil=True, error_model="numpy")
def place(quad, x, y, w, h, wide, high):
    """Put a part of a picture into four corners, on a sheet of its own.

    Returns the sheet and where its corner goes. The sheet has the place of every pixel in the picture, or -1 for none.
    """
    ax, ay, bx, by, cx, cy, dx, dy = quad
    left, top = min(ax, bx, cx, dx), min(ay, by, cy, dy)
    sheet = np.full((int(max(ay, by, cy, dy) - top + 0.5), int(max(ax, bx, cx, dx) - left + 0.5)), -1, np.int64)
    for b in range(sheet.shape[0]):
        for a in range(sheet.shape[1]):
            s, t = _undo(left + a + 0.5, top + b + 0.5, ax, ay, bx, by, cx, cy, dx, dy)
            if s > 0:
                u, v = int(np.floor(x + s * w)), int(np.floor(y + t * h))
                if 0 <= u < wide and 0 <= v < high:
                    sheet[b, a] = v * wide + u
    return sheet, int(np.floor(left + 0.5)), int(np.floor(top + 0.5))


@njit(cache=True, nogil=True, inline="always")
def _height(sheet, img, x, y):
    if 0 <= y < sheet.shape[0] and 0 <= x < sheet.shape[1] and sheet[y, x] >= 0:
        r, g, b = img[sheet[y, x]]
        if r != 255 or g != 255 or b != 255:
            return g / 255.0
    return 0.0


@njit(cache=True, nogil=True, error_model="numpy")
def soft(px, sheet, left, top, img, dp, thick, look, codes, dc, tone, below, x0, y0, x1, y1):
    """Props with a height map in green, blue as light and shadow, and red where there is no thickness.

    look: contour power, round, shade by slope, how far to look for it, limit for light, power of the height for that,
    limit for shadow. codes: shadow, normal, light. tone: painted colour of each picture pixel, below places further on.
    """
    power, round_, by_slope, far, light, high, shadow = look
    for b in range(max(0, y0 - top), min(sheet.shape[0], y1 - top)):
        for a in range(max(0, x0 - left), min(sheet.shape[1], x1 - left)):
            at = sheet[b, a]
            if at < 0:
                continue
            red, green, blue = img[at]
            if green == 0 or (red == 255 and green == 255 and blue == 255):
                continue
            g, red = green / 255.0, red / 255.0
            c = codes[1]
            if not by_slope:
                c = codes[2] if blue > 170 else codes[0] if blue < 85 else c
            else:
                slope = 0.0
                for k in range(1, int(far) + 1):
                    for ox, oy in ((k, 0), (k, k), (0, k)):
                        slope += _height(sheet, img, a + ox, b + oy) - _height(sheet, img, a - ox, b - oy)
                slope = slope / (far * 3) * (1 - red) * 10
                c = codes[2] if slope * g ** high > light else codes[0] if -slope > shadow else c
            less = (1 - g) ** power * thick
            first, last = dp + less, float(dp + thick)
            if round_:
                first, last = dp + less / 2, last - less / 2
            first, last = first + (dp + less - first) * red, last + (dp + less - last) * red
            colour = 0
            if dc.shape[0] > 1:
                colour = tone[0] if tone.size == 1 else tone[at + below] if at + below < tone.size else 0
            for l in range(max(0, min(29, int(first + 0.5))), max(0, min(29, int(last + 0.5))) + 1):
                px[top + b, left + a, l] = c
                if colour:
                    dc[top + b, left + a, l] = colour


@njit(cache=True, nogil=True, error_model="numpy")
def carve(px, sheet, left, top, img, dp, thick, x0, y0, x1, y1):
    """Cut a hole, deeper where the picture is darker. The rim gets light and shadow."""
    for y in range(max(y0, top), min(y1, top + sheet.shape[0])):
        for x in range(max(x0, left), min(x1, left + sheet.shape[1])):
            at = sheet[y - top, x - left]
            if at < 0 or (img[at, 0] == 255 and img[at, 1] == 255 and img[at, 2] == 255):
                continue
            painted = False
            for l in range(max(0, min(29, int(dp + thick * (1 - img[at, 1] / 255.0) + 0.5))), dp - 1, -1):
                if px[y, x, l] == 0:
                    continue
                px[y, x, l] = 0
                if painted:
                    continue
                painted = True
                for sign, colour in ((-1, 1), (1, 3)):
                    for ox, oy in ((1, 0), (1, -1), (0, 1), (2, 0), (2, -2), (0, 2)):
                        a, b = x + ox * sign, y + oy * sign
                        if x0 <= a < x1 and y0 <= b < y1 and px[b, a, l]:
                            px[b, a, l] = colour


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
def compose(px, dc, fx, fb, out, left, top, camx, camy, corners, ox, oy, lut, sky):
    """Flatten the sublayers with the same perspective the game render has for this camera.

    dc: which painted colour each pixel has, 0 for none, or NO_TONES. fx, fb: how strong effect colours A and B are, or NO_TONES.
    corners: which way this camera pulls each corner of the layers. ox, oy: from here to the pictures that those are, see lingo.offset.
    """
    f = np.float32
    H, W = px.shape[0], px.shape[1]
    oh, ow = out.shape
    bent = False
    for k in range(4):
        if corners[k, 0] != 0 or corners[k, 1] != 0:
            bent = True
    xs, ys = np.empty((ow, 30), np.int32), np.empty((oh, 30), np.int32)
    for l in range(30):
        # a render stretches the view, with 50 pixels extra all around, between corners that it rounds to whole pixels
        k = 1 + 0.0025 * (l - 5)
        a, b = np.floor(-750 / k + 700.5), np.floor(750 / k + 700.5)
        for i in range(ow):
            xs[i, l] = int(np.floor((i + 0.5 + left - camx - a) * 1500 / (b - a) - 50 + camx))
        a, b = np.floor(-316 / k + 266.5), np.floor(584 / k + 266.5)
        for j in range(oh):
            ys[j, l] = int(np.floor((j + 0.5 + top - camy - a) * 900 / (b - a) - 50 + camy))
    for j in prange(oh):
        for i in range(ow):
            c = sky
            for l in range(30):
                x, y = xs[i, l], ys[j, l]
                if bent:
                    k = (l - 5) * 3.75
                    a, b = _undo_single(f(x + ox) + f(0.5), f(y + oy) + f(0.5), f(corners[0, 0] * k), f(corners[0, 1] * k),
                                        f(2000 + corners[1, 0] * k), f(corners[1, 1] * k), f(2000 + corners[2, 0] * k),
                                        f(1200 + corners[2, 1] * k), f(corners[3, 0] * k), f(1200 + corners[3, 1] * k))
                    if 0 < a < 1 and 0 <= b < 1:
                        x, y = int(a * f(2000)) - ox, int(b * f(1200)) - oy
                    else:       # a render ends here, but there can be more of the room to show
                        u, v = min(1.0, max(0.0, (x + ox) / 2000)), min(1.0, max(0.0, (y + oy) / 1200))
                        for n, share in enumerate(((1 - u) * (1 - v), u * (1 - v), u * v, (1 - u) * v)):
                            x -= int(k * share * corners[n, 0])
                            y -= int(k * share * corners[n, 1])
                if x < 0 or y < 0 or x >= W or y >= H:
                    continue
                p = px[y, x, l]
                if p:
                    code = p & 15
                    c = lut[l, p >> 7, code]
                    # both of these are the way a render stores them
                    if 4 <= code < 10:
                        sheet = fb if code & 1 else fx
                        c |= (1 + (code & 1)) << 8
                        if sheet.shape[0] > 1:
                            c |= np.uint32(min(254, sheet[y, x, l])) << 16
                    elif dc.shape[0] > 1 and dc[y, x, l]:
                        c |= 8 << 8 | (255 - np.uint32(dc[y, x, l])) << 16
                    break
            out[j, i] = c


@njit(cache=True, nogil=True, inline="always")
def _pick(x, y, back, bl, bt, real, rl, rt, use_real):
    """Colour and depth of a room pixel (see shade): of the real render where there is one, or the estimate. 0 outside both."""
    if use_real and 0 <= x - rl < real.shape[1] and 0 <= y - rt < real.shape[0]:
        return int(real[y - rt, x - rl])
    if 0 <= x - bl < back.shape[1] and 0 <= y - bt < back.shape[0]:
        return int(back[y - bt, x - bl])
    return 0


NOTHING = 0xff18181c       # colour of places outside the picture


@njit(cache=True, nogil=True)
def flatten_part(flat, left, top, x0, y0, x1, y1, back, wet, bl, bt, real, real_wet, rl, rt, use_real, over, clip,
                 front, rear, front_c, rear_c, dry):
    """One part of what flatten makes, with one processor core. Waking all of them 40 times a second costs far more."""
    x0, x1, y0, y1 = max(x0, left), min(x1, left + flat.shape[1]), max(y0, top), min(y1, top + flat.shape[0])
    high = min(front.min(), rear.min()) if len(front) else 1e9          # the first row with water
    off = -0.075 + 0.095 * dry
    for y in range(y0, y1):
        inside = clip[1] <= y < clip[3]
        falls = 0 <= y < over.shape[0]
        for x in range(x0, x1):
            c = 0
            if inside and clip[0] <= x < clip[2]:
                c = _pick(x, y, back, bl, bt, real, rl, rt, use_real)
            depth = (c >> 24) - 1
            if depth < 0:
                flat[y - top, x - left] = np.uint32(NOTHING)
                continue
            if falls and 0 <= x < over.shape[1] and over[y, x]:
                c = int(over[y, x])
            if y >= high and 0 <= x < front.shape[0]:
                if y >= front[x]:
                    if depth >= dry:
                        c = _pick(x, y, wet, bl, bt, real_wet, rl, rt, use_real)
                elif y >= rear[x]:
                    far = (front[x] - y) / (front[x] - rear[x])
                    if depth / 30 >= far + off:
                        c = 0
                        for k in range(3):
                            c = c << 8 | int(front_c[x, k] + (rear_c[x, k] - front_c[x, k]) * far)
            flat[y - top, x - left] = np.uint32(0xff000000 | c & 0xffffff)


@njit(cache=True, nogil=True, parallel=True)
def flatten(flat, left, top, back, wet, bl, bt, real, real_wet, rl, rt, use_real, over, clip, front, rear, front_c, rear_c, dry):
    """Put the room, the water and the waterfalls together in one picture, at the room's own size.

    flat: 0xffRRGGBB, its first pixel is room pixel left, top. wet, real_wet: what the pictures look like below the water
    (see soak). over: the waterfalls (see pour). clip: the part of the room to show.
    front, rear, front_c, rear_c: the edges of the water surface for each room pixel across, and their colours (see water.py).
    dry: how many layers from the front the water leaves dry.
    """
    for n in prange((flat.shape[0] + 15) // 16):
        j = n * 16
        flatten_part(flat, left, top, left, top + j, left + flat.shape[1], top + j + 16, back, wet, bl, bt, real, real_wet,
                     rl, rt, use_real, over, clip, front, rear, front_c, rear_c, dry)


@njit(cache=True, nogil=True)
def scale(out, flat, xs, ys, left, top, right, bottom):
    """Scale a part of the picture into the window. out is 0xffRRGGBB too.

    xs, ys: for each column and row of the window, the two columns or rows of flat to mix. Once is enough if they are all equal.
    """
    once = xs.shape[1] == 1
    pair, eight, two = np.uint32(0xff00ff), np.uint32(8), np.uint32(2)
    # the edge of flat lies outside the room, and columns of the window that only need that don't have to be mixed
    first, last = left, right
    while left < right and xs[left, -1] == 0:
        left += 1
    while left < right and xs[right - 1, 0] == flat.shape[1] - 1:
        right -= 1
    wide = right - left
    mixed = np.empty((2, 2, wide), np.uint32)       # two rows of the picture mixed sideways: red and blue, then alpha and green
    have = np.array([-1, -1])
    for j in range(top, bottom):
        out[j, first:left] = np.uint32(NOTHING)
        out[j, right:last] = np.uint32(NOTHING)
        if j > top and ys[j, 0] == ys[j - 1, 0] and ys[j, -1] == ys[j - 1, -1]:
            out[j, left:right] = out[j - 1, left:right]
            continue
        row = out[j, left:right]
        if once:
            a = flat[ys[j, 0]]
            for i in range(wide):
                row[i] = a[xs[left + i, 0]]
            continue
        for n in range(2):          # neighbouring rows of the window mostly need the same rows of the picture
            y = ys[j, n]
            if have[y & 1] != y:
                have[y & 1] = y
                a, odd, even = flat[y], mixed[y & 1, 0], mixed[y & 1, 1]
                for i in range(wide):
                    p, q = a[xs[left + i, 0]], a[xs[left + i, 1]]
                    odd[i] = (p & pair) + (q & pair)
                    even[i] = (p >> eight & pair) + (q >> eight & pair)
            if n == 0:
                place = y & 1
                if ys[j, 1] != y and ys[j, 1] & 1 == place:     # far apart when zoomed out: both would use the same place
                    spare = mixed[place].copy()
                    other = ys[j, 1]
                    a = flat[other]
                    for i in range(wide):
                        p, q = a[xs[left + i, 0]], a[xs[left + i, 1]]
                        u = spare[0, i] + (p & pair) + (q & pair)
                        v = spare[1, i] + (p >> eight & pair) + (q >> eight & pair)
                        row[i] = (u >> two & pair) | (v >> two & pair) << eight
                    break
        else:
            a, b, c, d = mixed[place, 0], mixed[ys[j, 1] & 1, 0], mixed[place, 1], mixed[ys[j, 1] & 1, 1]
            for i in range(wide):
                row[i] = (a[i] + b[i] >> two & pair) | (c[i] + d[i] >> two & pair) << eight


@njit(cache=True, nogil=True)
def along(width, x, y, light):
    """Height and light of a line of points for each pixel from 0 to width. Where steep waves fold over, the top counts."""
    high, lit = np.full(width, np.inf), np.zeros(width)
    for i in range(len(x) - 1):
        a, b = (i, i + 1) if x[i] <= x[i + 1] else (i + 1, i)
        for p in range(max(0, int(np.ceil(x[a]))), min(width, int(np.floor(x[b])) + 1)):
            t = (p - x[a]) / max(1e-6, x[b] - x[a])
            line = y[a] + (y[b] - y[a]) * t
            if line < high[p]:
                high[p], lit[p] = line, light[a] + (light[b] - light[a]) * t
    for p in range(width):          # beyond the ends of the line
        if high[p] == np.inf:
            e = 0 if p < x[0] else -1
            high[p], lit[p] = y[e], light[e]
    return high, lit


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
def soak(codes, out, ox, oy, near, far, noise, surface):
    """Colour a room as it looks below the water, the way the game's water shader does, with time standing still.

    codes, ox, oy: as for shade. near, far: the palette's water colours, 0 to 255. surface: row of the codes the water begins at.
    """
    h, w = codes.shape
    bottom = 794 - oy       # the game counts from just below the screen up to the surface
    turn = 2 * np.pi
    for j in prange(max(0, int(surface) - 140), h):         # waves can reach above the still surface
        up = min(1.0, max(0.0, (bottom - j) / max(1.0, bottom - surface)))
        power = min(1.0, max(0.5, 1 - up ** 10))
        v = 1 - (j + oy + 0.5) / 800
        for i in range(w):
            code = codes[j, i]
            depth = 1.0 if code & 0xffffff == 0xffffff else ((max(1, int(code & 255)) - 1) % 30) / 30
            depth = depth ** power * up
            u = (i + ox + 0.5) / 1400
            a = _noise(noise, depth / 10 + (u + (0.5 - u) * depth / 3) * 2.1, depth / 5 + (v + (0.5 - v) * depth / 3) * 2.1)
            b = _noise(noise, depth / 7 + (u + (0.5 - u) * depth / 5) * 1.3, depth / 8 + (v + (0.5 - v) * depth / 6) * 1.3)
            if max(np.sin(a * 7 * turn), np.sin(b * 6.33 * turn)) > 0.9905:       # the glints
                depth = min(1.0, depth + 0.1 * (1 - abs(0.5 - depth) * 2) * up)
            c = 1
            for n in range(3):
                c = c << 8 | int(near[n] + (far[n] - near[n]) * depth)
            out[j, i] = np.uint32(c)


WAVE = np.sin(np.arange(4096) / 2048 * np.pi) * 0.5 + 0.5         # one turn of a wave, from 0 to 1


@njit(cache=True, nogil=True)
def pour(over, back, bl, bt, real, rl, rt, use_real, left, top, width, bottom, flow, time, cx, cy, near, far, noise):
    """Draw a waterfall as it is at a time in seconds, the way the game's shader does.

    over: a picture of the whole room, 0 where there is no water yet. left, top, width, bottom: in room pixels.
    cx, cy: the camera's corner. near, far: the palette's water colours, 0 to 255.
    """
    time /= 5
    x0, x1 = max(0, left), min(over.shape[1], left + width)
    if x0 >= x1:
        return
    h, w = noise.shape
    # the pattern is the same picture stretched tall, so mix its columns once and then only mix down the rows
    columns = np.empty((h, x1 - x0))
    for i in range(x1 - x0):
        u = ((x0 + i - cx + 0.5) / 1400 * 15 % 1) * w - 0.5
        a = int(np.floor(u))
        f = u - a
        for k in range(h):
            columns[k, i] = noise[k, a % w] * (1 - f) + noise[k, (a + 1) % w] * f
    tones = np.empty(11, np.uint32)         # there are only ten steps of depth
    for k in range(11):
        c = 1
        for n in range(3):
            c = c << 8 | int(near[n] + (far[n] - near[n]) * (k / 10) ** 0.7)
        tones[k] = c
    beat = 0.8 * time % 1
    for y in range(max(0, int(top)), min(over.shape[0], int(np.ceil(bottom)))):
        up = (bottom - y - 0.5) / (bottom - top)
        end = min(up, 1 - up) * 100
        v = (1.8 * time + (1 - (y - cy + 0.5) / 800) * 0.2) % 1 * h - 0.5
        b = int(np.floor(v))
        g = v - b
        upper, lower = columns[b % h], columns[(b + 1) % h]
        for x in range(x0, x1):
            if _pick(x, y, back, bl, bt, real, rl, rt, use_real) >> 24 < 6:         # the front of the level hides it
                continue
            i = x - x0
            wave = WAVE[int((beat + (upper[i] * (1 - g) + lower[i] * g) * 3) * 4096 + 0.5) & 4095]
            if wave < 1 - flow:
                continue
            across = (x - left + 0.5) / width
            if min(min(across, 1 - across) * 10, end) + wave < 1:
                continue
            c = _pick(x, y - int((wave - 0.5) * 20.8), back, bl, bt, real, rl, rt, use_real)    # what is behind it looks bent
            depth = ((c >> 24) - 1) / 30 if c else 1.0
            over[y, x] = tones[int((depth * 0.8 + wave * 0.2) * 10)]


@njit(cache=True, nogil=True, parallel=True)
def shade(codes, out, ox, oy, pal, decals, noise, light, grime, darkness, brightness, contrast, saturation, hue):
    """Colour a room the way the game's level shader does, with time standing still.

    codes: red | green << 8 | blue << 16 of the rendered room. ox, oy: its corner relative to the camera.
    pal: [row from the top, column, rgb], 0 to 1. noise: rows from the bottom.
    out: 0xDDRRGGBB, where DD is 1 for the front faces, 2 for the layer behind them, up to 31 for the sky.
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
            mark = 31 << 24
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
                mark = (red + 1) << 24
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
            out[j, i] = np.uint32(mark | int(min(1.0, max(0.0, c[0])) * 255 + 0.001) << 16
                                  | int(min(1.0, max(0.0, c[1])) * 255 + 0.001) << 8
                                  | int(min(1.0, max(0.0, c[2])) * 255 + 0.001))
