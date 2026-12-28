"""Draws props the way Rained's renderer does. Points are complex numbers in room pixels: x + yj."""
import math

import numpy as np

import kernels as K

ERASE = 16          # a job colour that removes what is there
MOSS_REACH = 8      # tiles that moss can hang below or beside its prop
AROUND = [((-1, -1), 3), ((0, -1), 3), ((-1, 0), 3), ((-2, -2), 3), ((1, 1), 1), ((0, 1), 1), ((1, 0), 1), ((2, 2), 1), ((0, 0), 2)]
EDGES = [(-4, 3), (-3, 3), (3, 1), (4, 1), (-2, 2), (-1, 2), (0, 2), (1, 2), (2, 2)]

# rope: half its width, picture, then a list of (first sublayer, how many, picture left, right, height of each step, top)
SIMPLE_ROPES = {"tube": (5, "tubeGraf", (0, 4, 0, 10, 10, 0)), "thickwire": (2, "thickWireGraf", (0, 3, 0, 4, 4, 0)),
                "ridgedtube": (5, "ridgedTubeGraf", (0, 4, 0, 5, 10, 0)),
                "ornate wire": (-8.5, "tangledWireGraf", (0, 1, 0, 17, 24, 1))}
# the same for ropes with a ring at every joint: first the parts between the rings, then the rings
RINGED_ROPES = {"fat hose": (20, "fatHoseGraf", (1, 5, 40, 80, 40, 0), (0, 6, 0, 40, 10, 0), True),
                "big big pipe": (20, "bigBigPipeGraf", (1, 5, 40, 80, 40, 0), (0, 6, 0, 40, 10, 0), True),
                "ring chain": (20, "ringChainGraf", (0, 5, 40, 80, 40, 0), (0, 5, -19, 21, 10, 0), True),
                "small vents": (17, "smallVentGraf", (1, 5, 36, 66, 48, 0), (0, 6, 0, 34, 11, 0), False),
                "reinforced duct": (53, "reinforcedDuctGraf", (1, 10, 106, 212, 104, 0), (0, 10, 0, 106, 12, 0), False)}
BIKE_CHAINS = {"bike chain": ("BikeChain", 17), "big bike chain": ("BigBikeChain", 34), "huge bike chain": ("HugeBikeChain", 68)}
# long props made of one picture that repeats: picture, step, half width, half height, first picture, how many sublayers
REPEATED = {"stretched pipe": ("stretchedPipeGraf", 20, 10, 11, 1), "stretched wire": ("stretchedWireGraf", 2, 1, 2, 1),
            "long barbed wire": ("barbedWireGraf", 20, 2.5, 10, 1), "twisted thread": ("twistedThreadGraf", 8, 4, 4, 1),
            "drill": ("drillGraf", 20, 10, 10, 10)}
OTHER_LONG = ("cabinet clamp", "thick chain", "drill suspender", "piston", "moss drop", "moss drop a", "moss drop b",
              "moss hang", "moss hang a", "moss hang b")
ROPES = {*SIMPLE_ROPES, *RINGED_ROPES, *BIKE_CHAINS, "wire", "zero-g wire", "christmas wire", "fuel hose", "zero-g tube",
         "broken fuel hose", "large chain", "large chain 2", "big chain", "chunky chain", "small chain", "fat chain",
         "wire bunch", "wire bunch 2"}
BUILT_IN = {**{n: {"tp": "rope"} for n in ROPES}, **{n: {"tp": "long"} for n in (*REPEATED, *OTHER_LONG)},
            "fez tree": {"tp": "feztree"}, "mosaic plant": {"tp": "mosaicplant"}}


# ---- the renderer's maths ----------------------------------------------------------------------------------------

def whole(x):
    """Rounded, with halves away from zero."""
    return int(math.copysign(math.floor(abs(x) + 0.5), x))


def between(value, low, high):
    return low if value < low else high if value > high else value


def lerp(a, b, t):
    return a + (b - a) * between(t, 0, 1)


def towards(a, b, length=1.0):
    far = abs(b - a)
    return (b - a) / far * length if far > 0 else 1j * length


def direction(degrees):
    r = -2 * math.pi * (degrees + 90) / 360
    return complex(-math.cos(r), math.sin(r))


def square_to(a, b):
    """Unit vector at a right angle to the line from a to b."""
    dx, dy = a.real - b.real, a.imag - b.imag
    slope = dy / dx if dx else 1
    v = complex(1, -1 / slope if slope else 1) * (1 if b.imag < a.imag else -1)
    return v / abs(v)


def side(d):
    return square_to(-d + 0.001 - 0.001j, d)


def heading(a, b):
    """Degrees of the direction from a to b."""
    dx = a.real - b.real
    turn = math.atan((b.imag - a.imag) / dx) if dx else 1.5 * math.pi
    return ((0 if b.real > a.real else math.pi) - turn) * 180 / math.pi + 90


def box(middle, w, h):
    """Corners of an upright box, from half its width and height."""
    return [middle + complex(-w, -h), middle + complex(w, -h), middle + complex(w, h), middle + complex(-w, h)]


def turned(middle, w, h, degrees=None, way=None):
    d = direction(degrees) if way is None else way
    out = square_to(-d, d) * w
    return [middle + d * h + out, middle + d * h - out, middle - d * h - out, middle - d * h + out]


def bezier(a, ca, b, cb, t):
    middle = lerp(ca, cb, t)
    return lerp(lerp(lerp(a, ca, t), middle, t), lerp(middle, lerp(cb, b, t), t), t)


def _derive(n):
    n &= 0xffffffff
    signed = n - (1 << 32) if n >> 31 else n
    v = (((n << 13) & 0xffffffff ^ n) - (signed >> 21)) & 0xffffffff
    v = ((((v * v * 0x3d73 + 0xc0ae5) * v + 0xd208dd0d) & 0x7fffffff) + v) & 0xffffffff
    signed = v - (1 << 32) if v >> 31 else v
    return ((v * 0x2000 & 0xffffffff ^ v) - (signed >> 21)) & 0xffffffff


class Random:
    """The renderer's random numbers, so everything random ends up in the same place."""

    def __init__(self, seed):
        self.seed = seed & 0xffffffff

    def __call__(self, top):
        """A whole number from 1 to top."""
        self.seed = self.seed or 1
        self.seed = self.seed >> 1 ^ (0xA3000000 if self.seed & 1 else 0)
        return (_derive(self.seed * 0x47) & 0x7fffffff) % max(1, whole(top)) + 1

    def span(self, a, b):
        return min(a, b) + self(abs(b - a))


def reach(p, info):
    """How many tiles a prop can stick out from its corners and points."""
    kind, name = info["tp"].lower(), info.get("nm", p[1]).lower()
    if "decal" in kind:
        size = max(abs(complex(*p[3][i]) - complex(*p[3][i - 1])) for i in range(4)) * 1.25
        return 1 + int(size / 80)
    if name.startswith("moss"):
        return MOSS_REACH
    return {"rope": 5, "customrope": 5, "long": 3, "customlong": 3, "feztree": 6, "mosaicplant": 4}.get(kind, 1)


class PropDrawer:
    def __init__(self, renderer, lv, clip):
        self.r, self.lv, self.clip, self.jobs, self.tones = renderer, lv, clip, [], []
        self.assets = renderer.assets

    # ---- putting pictures down -----------------------------------------------------------------------------------

    def flush(self):
        for jobs, target in ((self.jobs, self.r.px), (self.tones, self.r.dc)):
            if jobs:
                K.stretch(target, np.array(jobs, np.float64), *self.assets.lookup(), *self.clip)
                jobs.clear()

    def put(self, image, src, quad, layer, colour=0, bevel=0, last=None, tone=False):
        """Paint a part of a picture (left, top, right, bottom) into four corners. last: sublayer to stop before."""
        layer = int(layer)
        if layer < 0 or layer > 29:
            return
        image = self.assets.image(image, "Props") if isinstance(image, str) else image
        if image < 0:
            return
        l, t, r, b = src or (0, 0, self.assets.w[image], self.assets.h[image])
        if tone:
            self.r.need_tones()
        (self.tones if tone else self.jobs).append(
            (image, l, t, r - l, b - t, *(v for c in quad for v in (c.real, c.imag)), layer, min(30, last or layer + 1),
             colour, bevel))

    def fill(self, quad, layer, colour=2):
        self.put("pxl", (0, 0, 1, 1), quad, layer, colour)

    # ---- one prop ------------------------------------------------------------------------------------------------

    def draw(self, p, info, folder):
        """Returns False if this kind of prop can't be drawn."""
        name, dp = p[1], max(0, -int(p[0]))
        self.set = p[4] if isinstance(p[4], dict) else {}
        self.quad = [complex(a[0], a[1]) * 1.25 for a in p[3]]
        middle = sum(self.quad) / 4
        self.random = Random(whole(self.set.get("seed", 0)) + whole(middle.real / 20 + .4999)
                             + whole(middle.imag / 20 + .4999) * self.lv.size[0])
        self.info, self.name, self.folder = info, name, folder
        self.points = [complex(*a) for a in self.set.get("points") or p[4].get("points") or []]
        kind = str(info.get("tp", "")).lower()
        if dp > 29:
            return True
        if kind in ("standard", "variedstandard"):
            ok = self.voxels(dp, kind[0] == "v")
        elif kind in ("simpledecal", "varieddecal"):
            ok = self.decal(dp, kind[0] == "v")
        elif kind in ("soft", "variedsoft", "coloredsoft", "antimatter"):
            ok = self.soft(dp, kind)
        elif kind in ("rope", "customrope"):
            ok = len(self.points) > 1 and self.rope(dp, kind)
        elif kind in ("long", "customlong"):
            ok = self.long(dp, kind)
        elif kind == "mosaicplant":
            ok = self.mosaic(dp, middle)
        elif kind == "feztree":
            ok = self.tree(dp, p[4].get("treeparameters"))
        else:
            ok = False
        if ok is not False:
            for tag in info.get("tags") or []:
                if "Sign" in str(tag):
                    self.sign(tag, dp, middle)
        return ok is not False

    def steps(self, image, w, h, quad, dp, variation, colourful):
        """Paint the slices of a prop, one below the other in its picture, into the sublayers."""
        info = self.info
        bevel = int(info.get("bevel", 0)) if info.get("colortreatment") == "bevel" else 0
        for i, n in enumerate(info.get("repeatl") or [1]):
            if dp > 29:
                break
            src = (w * variation, h * i + 1, w * (variation + 1), h * (i + 1) + 1)
            if n > 0:
                self.put(image, src, quad, dp, 0, bevel, dp + n)
                if colourful:
                    tint = w * colourful
                    self.put(self.assets.tones(self.picture, self.folder), (src[0] + tint, src[1], src[2] + tint, src[3]),
                             quad, dp, last=dp + n, tone=True)
            dp += n

    def colourful(self, varied):
        """How many variations to the right the colours of a prop are, or 0 if it has none."""
        tags = self.info.get("tags") or []
        if "colored" not in tags or "effectColorA" in tags or "effectColorB" in tags:
            return 0
        return max(1, int(self.info.get("vars", 1))) if varied else 1

    def voxels(self, dp, varied):
        self.picture = self.name
        image = self.assets.image(self.name, self.folder)
        if image < 0:
            return False
        w, h = self.info["sz"][0] * 20, self.info["sz"][1] * 20
        self.steps(image, w, h, self.quad, dp, max(0, int(self.set.get("variation", 1)) - 1) if varied else 0,
                   self.colourful(varied))

    def decal(self, dp, varied):
        tint = int(self.set.get("color", 0) or 0)
        image = self.assets.tones(self.name, self.folder, tint)
        if image is None:
            return False
        depth, zero = int(self.info.get("depth", 10)), dp
        for start in (0, 10, 20):
            if dp <= start < dp + depth:
                zero = start
                break
        rnd, q = self.random, self.quad
        first = direction(rnd(360))
        shifts = [(rnd(100), first), (rnd(100), -first)]
        shifts += [(rnd(100), direction(rnd(360))) for _ in range(2)]
        shifts.sort(key=lambda s: s[0])
        size = (sum(abs(q[i] - q[(i + 1) % 4]) for i in range(4)) / 4 + 80) / 24 / ((4 + min(depth, 29 - dp)) / 5)
        src = None
        if varied:
            (w, h), v = self.info["pxlsize"], int(self.set.get("variation", 1))
            src = (w * (v - 1), 1, w * v, h + 1)
        for l in range(dp, min(30, dp + int(self.set.get("customdepth", depth)))):
            self.put(image, src, [c + s[1] * size * (l - zero) for c, s in zip(q, shifts)], l, tone=True)

    def soft(self, dp, kind):
        self.flush()
        info, tags = self.info, self.info.get("tags") or []
        try:
            image = self.assets.raw(self.name, self.folder)
        except OSError:
            return False
        high, wide = image.shape[:2]
        x, y, (w, h) = 0, 0, (wide, high)
        if kind in ("variedsoft", "coloredsoft"):
            y, (w, h) = 1, info["pxlsize"]
            x = w * (int(self.set.get("variation", 1)) - 1) if kind == "variedsoft" else 0
        sheet, left, top = K.place(np.array([v for c in self.quad for v in (c.real, c.imag)], np.float64),
                                   float(x), float(y), float(w), float(h), wide, high)
        image, depth = image.reshape(-1, 3), int(self.set.get("customdepth", info.get("depth", 5)))
        if kind == "antimatter":
            K.carve(self.r.px, sheet, left, top, image, dp, depth, *self.clip)
            return True
        tone, tint = np.zeros(1, np.uint8), int(self.set.get("color", 0) or 0)
        if tint > 0:
            tone[0] = self.assets.prop_colour(tint)
        elif info.get("colorize") and self.set.get("applycolor"):
            tone = self.assets.images[self.assets.tones(self.name, self.folder)].ravel()
        if tone.any():
            self.r.need_tones()
        look = [info.get(k, d) for k, d in (("contourexp", 1), ("round", 0), ("selfshade", 1), ("smoothshading", 1),
                                            ("highlightborder", .5), ("depthaffecthilites", .5), ("shadowborder", .5))]
        codes = (8, 4, 6) if "effectColorA" in tags else (9, 5, 7) if "effectColorB" in tags else (1, 2, 3)
        K.soft(self.r.px, sheet, left, top, image, dp, depth, np.array(look, np.float64), np.array(codes),
               self.r.dc if tone.any() else K.NO_TONES, tone, int(h) * wide, *self.clip)

    # ---- ropes ---------------------------------------------------------------------------------------------------

    def rope(self, dp, kind):
        name, points = self.name.lower(), self.points
        if kind == "customrope":
            return self.custom_rope(dp)
        if name in ("small chain", "fat chain"):
            return self.thin_chain(dp, name == "fat chain")
        if name not in ROPES:
            return False
        last, last_d = points[0], towards(points[0], points[1])
        last_s, self.bunch = side(last_d), None
        for n, pos in enumerate(points, 1):
            d = towards(pos, points[n]) if n < len(points) else last_d
            s = side(d)
            self.segment(name, n, dp, pos, d, s, last, last_d, last_s)
            last, last_d, last_s = pos, d, s

    def segment(self, name, n, dp, pos, d, s, last, last_d, last_s):
        def strip(w, ends=(s, last_s)):
            return [pos - ends[0] * w, pos + ends[0] * w, last + ends[1] * w, last - ends[1] * w]

        def slices(image, quad, parts, tone=False):
            first, count, left, right, high, top = parts
            for a in range(count):
                self.put(image, (left, top + a * high, right, top + (a + 1) * high), quad, dp + first + a, tone=tone)

        if name in ("wire", "zero-g wire"):
            self.fill(strip(self.set.get("thickness", 2) / 2), dp, 1)
        elif name in SIMPLE_ROPES:
            w, image, parts = SIMPLE_ROPES[name]
            slices(image, strip(w), parts)
        elif name == "christmas wire":
            slices("christmasWireGraf%d" % (2 - n % 2), strip(-8.5), (0, 1, 0, 17, 24, 1))
        elif name in RINGED_ROPES:
            w, image, parts, ring, bolt = RINGED_ROPES[name]
            slices(image, strip(w), parts)
            slices(image, [pos - s * w - d * 5, pos + s * w - d * 5, pos + s * w + d * 5, pos - s * w + d * 5], ring)
            if bolt:
                self.put(image, (80, 0, 90, 10), box((pos + last) / 2, 5, 5), dp)
        elif name in ("fuel hose", "zero-g tube", "broken fuel hose"):
            w, joint = (6, 4) if name == "zero-g tube" else (7, 6)
            if name == "broken fuel hose":
                back = pos - last
                for b in range(3):
                    a1, a2 = (towards(0, lerp(last_s, s, x / 3)) * 5 for x in (b, b + 1))
                    p1, p2 = pos - back * b / 3, pos - back * (b + 1) / 3
                    slices("ridgedTubeGraf", [p1 - a1, p1 + a1, p2 + a2, p2 - a2], (2, 4, 0, 5, 10, 10))
                if self.random(5) >= 4:
                    return
            quad = strip(w, (last_s, last_s))
            slices("fuelHoseGraf", quad, (0, 5, 0, 14, 16, 1))
            if name == "zero-g tube" and self.set.get("applycolor"):
                slices(self.assets.tones("fuelHoseCol", ""), quad, (0, 5, 0, 14, 16, 1), True)
            slices("fuelHoseJoint", box(pos, joint, joint), (1, 4, 0, 12, 12, 1))
        elif name in ("large chain", "large chain 2", "big chain", "chunky chain"):
            big, back, thin = name in ("big chain", "chunky chain"), towards(pos, last), n % 2
            w = (7 if thin else 20) if big else (3.5 if thin else 10)
            across = complex(back.imag, -back.real) if big else last_s
            a, b = last + back * 11, pos - back * 11
            quad = [a - across * w, a + across * w, b + across * w, b - across * w]
            image = "bigChainGraf" if big else "largeChainGraf" + ("2" if name.endswith("2") else "")
            wide, thinner, high = (40, 14, 100) if big else (20, 7, 50)
            left, right = (wide, wide + thinner) if thin else (0, wide)
            for i in range(6):
                for first, k in ((0, i), (4, 5 - i)):
                    src, layer = (left, 1 + k * high, right, 1 + (k + 1) * high), min(29, dp + first + i)
                    self.put(image, src, quad, layer)
                    self.put(image + "HighLight", src, [c - 2 - 2j for c in quad], layer)
        elif name in BIKE_CHAINS:
            image, w = BIKE_CHAINS[name]
            self.put(image + "Bolt", None, box(last, w // 17 * 8, w // 17 * 8), dp, 0, 2)
            if n == 1 and w > 17:
                return
            for a in range(1, 10):
                self.put(image + "Bolt", None, box(last, w // 17 * 8, w // 17 * 8), min(29, dp + a), 2)
            back = towards(pos, last)
            a, b = last + back * w, pos - back * w
            quad = [a - last_s * w, a + last_s * w, b + last_s * w, b - last_s * w]
            for first in (3, 6) if n % 2 else (1, 8):
                self.put(image + "Segment", None, quad, min(29, dp + first), 0, 1)
                self.put(image + "Segment", None, quad, min(29, dp + first + 1), 2)
        else:
            self.wires(name, n, dp, pos, d, s, last, last_d, last_s)

    def wires(self, name, n, dp, pos, d, s, last, last_d, last_s):
        """A bunch of wires that cross each other between clamps."""
        rnd = self.random
        back = towards(pos, last) if n % 2 == 0 or n == len(self.points) else 0
        if back:
            if self.bunch is None:
                self.bunch = [last, last_d] + [direction(rnd(360)) for _ in range(19)]
            free = [direction(i / 10 * 360) for i in range(1, 11)] + [direction(i / 6 * 360) * .75 for i in range(1, 7)] \
                + [direction(i / 3 * 360) * .5 for i in range(1, 4)]
            from_pos, from_d = self.bunch[:2]
            from_s = square_to(-from_d, from_d)
            for i in range(19):
                a, b = self.bunch[i + 2], free.pop(rnd(len(free)) - 1)
                pa, pb = from_pos + from_s * a.real * 18, pos + s * b.real * 18
                la, lb = (whole(dp + 2.5 + e.imag * 2.5) + 1 for e in (a, b))
                ha = pa + from_d * lerp(abs(pa - pb) / 2, 40 + rnd(40), .5)
                hb = pb - d * lerp(abs(pa - pb) / 2, 40 + rnd(40), .5)
                middle = last + last_s * lerp(a, b, .5).real * 18
                ha, hb = lerp(ha, middle, .5), lerp(hb, middle, .5)
                if rnd(35) == 1:
                    pb = pa + from_d * 60 + direction(rnd(360)) * rnd(60)
                    hb = lerp(hb, pb + direction(rnd(360)) * rnd(30), .5)
                elif rnd(35) == 1:
                    pa = pb - d * 60 + direction(rnd(360)) * rnd(60)
                    ha = lerp(ha, pa + direction(rnd(360)) * rnd(30), .5)
                self.wire(last_d, pa, ha, pb, hb, la, lb)
                self.bunch[i + 2] = b
            self.bunch[:2] = pos, d
        w, low = s * 20, 6 if dp >= 6 else 0
        quad = [pos - back * 3.5 - w, pos - back * 3.5 + w, pos + back * 3.5 + w, pos + back * 3.5 - w]
        image, top = ("wireBunchGraf2", 0) if name.endswith("2") else ("wireBunchGraf", 1)
        for a in range(10, -1, -1):
            self.put(image, (0, top + a * 7, 42, top + (a + 1) * 7), quad, between(dp + a - 1, low, 29))

    def wire(self, start, a, ha, b, hb, la, lb):
        count, last_d, last = whole(abs(a - b) / 5), start, a - start
        last_s = square_to(last, a)
        for i in range(1, count + 1):
            pos = bezier(a, ha, b, hb, i / count)
            d, s = towards(last, pos), square_to(last, pos)
            layer = whole(lerp(la, lb, i / count))
            quad = [pos - s * 2 + d, pos + s * 2 + d, last + last_s * 2 - last_d, last - last_s * 2 - last_d]
            for k in range(3):
                self.put("thickWireGraf", (0, k * 4, 4, k * 4 + 4), quad, layer + k)
            last, last_d, last_s = pos, d, s

    def thin_chain(self, dp, fat):
        points, spacing, k = self.points, 16 if fat else 8, 2 if fat else 1
        lengths = [abs(b - a) for a, b in zip(points, points[1:])]
        for q in range(1, max(2, whole(sum(lengths) / spacing + .4999)) + 1):
            left = q * spacing
            for i, length in enumerate(lengths):
                left -= length
                if left <= 0:
                    break
            else:
                continue
            part = 1 + left / length if length else 0
            if not 0 < part < 1:
                continue
            a, b = points[i], points[i + 1]
            src, w = ((0, 0, 6 * k, 10 * k), 3 * k) if q % 2 else ((13, 0, 16, 20) if fat else (7, 0, 8, 10), k)
            self.put("bigChainSegment" if fat else "chainSegment", src, turned(lerp(a, b, part), w, 5 * k, heading(a, b)),
                     dp, 1)

    def variations(self):
        """Which picture each piece of a rope or long prop gets."""
        count, now = max(1, int(self.info.get("vars", 1))), 0
        while True:
            yield self.random(count) - 1 if self.info.get("random") else now
            now = (now + 1) % count

    def custom_rope(self, dp):
        info, points = self.info, self.points
        self.picture = self.name + "Segment"
        image, (w, h) = self.assets.image(self.picture, self.folder), info["pixelsize"]
        if image < 0:
            return False
        extra, pick = (h - info["segmentlength"]) * .5, self.variations()
        last, last_d = points[0], towards(points[0], points[1])
        last_s = side(last_d)
        for n, pos in enumerate(points, 1):
            d = towards(pos, points[n]) if n < len(points) else last_d
            back = towards(pos, last) * extra
            a, b = last + back, pos - back
            if n == 1:
                a, b = last + (back + last_d * w * .5) * .5, pos - 1.5 * back - last_d * w * .5
            across = last_s * w * .5
            self.steps(image, w, h, [a - across, a + across, b + across, b - across], dp, next(pick), self.colourful(True))
            last, last_d, last_s = pos, d, side(d)

    # ---- long props ----------------------------------------------------------------------------------------------

    def long(self, dp, kind):
        q, name, rnd = self.quad, self.name.lower(), self.random
        a, b = (q[0] + q[3]) / 2, (q[1] + q[2]) / 2
        d, dist = towards(a, b), abs(b - a)
        s, turn = side(d), heading(a, b)
        if kind == "customlong":
            info = self.info
            self.picture = self.name + "Segment"
            image, (w, h), step = self.assets.image(self.picture, self.folder), info["pixelsize"], info["segmentlength"]
            if image < 0:
                return False
            pick, back = self.variations(), d * ((h - step) + w) * .5
            for n in range(1, whole(dist / step + .4999) + 1):
                self.steps(image, w, h, turned(a + d * step * n - back, w / 2, h / 2, way=d), dp, next(pick),
                           self.colourful(True))
        elif name in REPEATED:
            image, step, w, h, deep = REPEATED[name]
            start = rnd(100) * .01
            for n in range(1, whole(dist / step + .4999) + 1):
                quad = turned(a + d * step * (n - start), w, h, turn)
                for e in range(deep):
                    self.put(image, (0, e * h * 2, w * 2, (e + 1) * h * 2), quad, min(29, dp + e))
        elif name == "thick chain":
            wide, start = rnd(2) - 1, rnd(100) * .01
            for n in range(1, whole(dist / 12 + .4999) + 1):
                self.put("bigChainSegment", (0, 0, 12, 20) if wide else (13, 0, 16, 20),
                         turned(a + d * 12 * (n - start), 6 if wide else 2, 10, turn), dp, 2)
                wide = not wide
        elif name == "cabinet clamp":
            self.clamp(dp, a, b, d, s, dist)
        elif name == "drill suspender":
            self.suspender(dp, a, b, d, s, dist)
        elif name == "piston":
            self.piston(dp, a, b, d, s)
        elif name.startswith("moss drop"):
            self.moss_drop(dp, a, b, {"a": 4, "b": 5}.get(name[10:], 2))
        elif name.startswith("moss hang"):
            self.moss_hang(dp, a, b, {"a": 4, "b": 5}.get(name[10:], 2))
        else:
            return False

    def clamp(self, dp, a, b, d, s, dist):
        image = self.assets.image("clampSegmentGraf")
        w, h = s * self.assets.w[image] * .5, self.assets.h[image]
        count = whole(dist / h - .5)
        spare = d * (dist - count * h) * .5
        self.fill([a - w + spare, a + w + spare, a + w, a - w], dp)
        self.fill([b - w - spare, b + w - spare, b + w, b - w], dp)
        for n in range(count):
            at = a + spare + d * h * n
            self.put(image, None, [at - w + d * h, at + w + d * h, at + w, at - w], dp, 2)
        bolt = self.assets.image("clampBoltGraf")
        for at in (a, b):
            self.put(bolt, None, box(at, self.assets.w[bolt] // 2, self.assets.h[bolt] // 2), dp)

    def suspender(self, dp, a, b, d, s, dist):
        layer, part = min(29, dp + 3), dist / 4
        for at, way in ((a, d), (b, -d)):
            end = at + way * part
            for quad in ([at - s, at + s, end + s, end - s], [at - s * 2, at + s * 2, at + way * 10 + s * 2, at + way * 10 - s * 2],
                         [end - s * 18, end + s * 18, end - way * 2.5 + s * 18, end - way * 2.5 - s * 18]):
                self.fill(quad, layer)
            quad = [c + way * 2 for c in (end - s * 3, end + s * 3, end - s * 3 - way * 28, end + s * 3 - way * 28)]
            for e in range(3):
                self.put("DrillSuspenderClamp", (0, min(e, 1) * 28, 6, min(e, 1) * 28 + 28), quad, min(29, dp + 2 + e))
            self.put("DrillSuspenderBolt", (0, 0, 6, 6), box(at, 3, 3), min(29, dp + 2))
            for e in (3, 4):
                self.put("DrillSuspenderBolt", (0, 6, 8, 14), box(at, 4, 4), min(29, dp + e))
        a, b = a + d * part, b - d * part
        for off in (-10, 10):
            self.fill([a - s * (off - .65), a - s * (off + .65), b - s * (off + .65), b - s * (off - .65)], layer)
            for at in (a - s * off, b - s * off):
                for k in range(6):
                    size = d * (3 + 7 * math.sin(k / 5 * math.pi))
                    self.fill([at + size - s, at + size + s, at - size + s, at - size - s], min(29, dp + k))

    def piston(self, dp, a, b, d, s):
        def rod(p, q, w, layer, colour=2, shift=0):
            self.fill([p - s * w + shift, p + s * w + shift, q + s * w + shift, q - s * w + shift], min(29, layer), colour)

        for k in range(3):
            rod(a, b, 3 + k, dp + k + 1)
            self.put("pistonHead", None, box(a, 5, 5), min(29, dp + k + 1))
        rod(a + d, b - d, 1, dp + 1, 3, -1 - 1j)
        a = b + towards(b, a, 200) if abs(a - b) > 200 else a
        for k in range(5):
            w = 5 + k + (k > 0)
            rod(a, b, w, dp + k)
            if k == 0:
                w = 3
                rod(a + d * 2, b - d * 2, w, dp, 3, -2 - 2j)
            rod(a, a + d * 2, w, dp + k, 1)

    def solid(self, at, layer):
        x, y, px = whole(at.real), whole(at.imag), self.r.px
        return 0 <= x < px.shape[1] and 0 <= y < px.shape[0] and px[y, x, between(layer, 0, 29)] > 0

    def moss(self, quad, size, layer, colour):
        left = self.random(6) * 30
        return "MossDropGraf", (left - 30, size * 50 - 50, left, size * 50), quad, between(layer, 0, 29), colour

    def moss_drop(self, dp, a, b, colour):
        self.flush()
        dist, off, points = abs(a - b) / 8, 0, []
        wide = between(dist, 20, 30)
        for t in range(1, whole(dist) + 1):
            at = lerp(b, a, t / dist)
            points.append((at, between(dp - off, 0, 29)))
            while between(dp - off, 0, 29) != 0 and self.solid(at, dp - off - 1):
                points.append((at, dp - off))
                off += 1
        for t, (at, layer) in enumerate(points, 1):
            part = t / len(points)
            for i in range(3):
                w = lerp(wide, 30, part)
                w = math.sqrt(max(0, w * w - (i + 10) ** 2))
                size = 2 if part < .1 and i == 2 else 4 if part > .9 else whole(between(lerp(1, 3, part) + i, 1, 3))
                job = self.moss(None, size, layer - i, colour)
                quad = turned(at, w, w, self.random(360))
                if not (part > .75 and i == 2 or part > .9 and i):
                    self.put(job[0], job[1], quad, *job[3:])

    def moss_hang(self, dp, a, b, colour):
        self.flush()
        rnd, dist, off, points = self.random, abs(a - b) / 20, 0, []
        length = lerp(60, 120, rnd(100) / 100)
        for t in range(1, whole(dist) + 1):
            top, strand = lerp(b, a, t / dist), []
            length = between(length + lerp(-dist, dist, rnd(100) / 100), 10, dist * 5)
            for k in range(1, whole(length) // 2 + 1):
                at = top + 1j * length * between(k / (length / 2), 0, 1)
                strand.append((at, dp - off))
                while True:
                    if between(dp - off, 0, 29) == 0:
                        if not self.solid(at, dp - off):
                            off -= 3
                        break
                    if not self.solid(at, dp - off - 1):
                        break
                    strand.append((at, dp - off))
                    off += 1
            points.append(strand)
        line = lerp(.3, .7, rnd(100) / 100)
        for t, strand in enumerate(points, 1):
            total = t / len(points)
            full = lerp(0, 1, total / line) if total < line else lerp(1, 0, (total - line) / line)
            for k in range(2, len(strand) + 1, 2):
                (at, layer), part = strand[k - 1], k / len(strand)
                job = self.moss(None, whole(lerp(1, 2, full)), layer, colour)
                shift = lerp(-30, 30, rnd(100) / 100)
                quad = turned(at, 15, 30, rnd(360))
                self.put(job[0], job[1], quad, *job[3:])
                if part < .75:
                    self.put(*self.moss(quad, whole(lerp(2, 3, full)), layer - 1, colour))
                if part < .6:
                    self.put(*self.moss([c + shift for c in quad], whole(lerp(2, 4, full)), layer - 2, colour))

    # ---- plants --------------------------------------------------------------------------------------------------

    def mosaic(self, dp, start):
        rnd, layer, leaves = self.random, min(28, dp), []
        codes = {"color1": 4, "color2": 5, "dead": 2}
        colour = codes.get(str(self.set.get("effectcolor")).lower(), 5)
        petals = codes.get(str(self.set.get("flowercolor")).lower(), 4)
        if self.set.get("colorintensity") == "Random":
            rnd(3)
        size = abs(self.quad[0] - self.quad[1]) / 2
        rnd(1500)
        turn, at, i = rnd(360), start, 1
        while (i < 10 + rnd(6)) | (abs(start - at) < size):       # a new random number every time
            far, angle = whole(math.sqrt(i)) * 6, i * math.pi * (3 - math.sqrt(5)) + turn
            at = start + complex(math.cos(angle), math.sin(angle)) * far
            leaves.append(at)
            i += 1
        count = len(leaves)
        for i in range(count, 0, -1):
            if rnd(count) < i - 8:
                del leaves[i - 1]
        for leaf in reversed(leaves):
            self.put("pxl", (0, 0, 1, 1), turned((start + leaf) / 2, 1, whole(abs(start - leaf)) / 2, heading(leaf, start)),
                     layer + 1, 1)
            self.put("mosaicLeafGraf", (0, 0, 6, 11), turned(leaf, 3, 6.5, heading(leaf, start)), layer, colour)
        for _ in range(whole(len(leaves) / 50) + 1):
            if self.set.get("hasflowers", 0) and rnd(3) == 1:
                far, angle = rnd(abs(start - leaves[-1])) * .45, rnd(360) / math.pi
                at = start + complex(math.cos(angle), math.sin(angle)) * far
                angle, count = rnd(360 / math.pi), rnd(3) + 3
                for j in range(count):
                    way = angle + 2 * math.pi / count * j
                    petal = at + complex(math.cos(way), math.sin(way)) * 6.5
                    self.put("mosaicLeafGraf", (0, 0, 6, 11), turned(petal, 3, 6.5, heading(petal, at)), max(0, layer - 1),
                             petals)

    def lump(self, at, layer, radius, deep):
        """A rough ball, for bark."""
        layer = between(layer, 0, 29)
        for k in range(int(deep) + 1):
            r = radius * (1 - (k / (deep + 1)) ** 1.5) if deep else radius
            self.put("lumpyCircle", None, turned(at, r, r, self.random(360)), max(0, layer - k), 2)

    def branch(self, step, a, la, ra, da, va, b, lb, rb, db, vb, low, high, seen=None):
        length = abs(a - b) / step
        for i in range(whole(length) + 1):
            t = i / length if length else 0
            at = bezier(a, a + va * 3, b, b - vb * 3, t)
            layer = whole(lerp(la, lb, t))
            if seen is not None:
                seen.append((at, layer))
            self.lump(at, layer, lerp(ra, rb, t) + self.random.span(low, high), lerp(da, db, t))

    def leaf(self, at, layer, turn, row, colour):
        left = (self.random(7) - 1) * 24
        self.put("fezTreeGraf", (left, 1 + row * 48, left + 24, 49 + row * 48), turned(at, 12, 24, turn), layer, colour)

    def tree(self, dp, shape):
        if not shape:
            return False
        rnd, span = self.random, self.random.span
        base, top, size = (complex(*shape[k]) for k in ("trunkpos", "leafpos", "leafsize"))
        base_turn, turn, layer = shape["trunkangle"], shape["leafangle"], between(dp + 8, 3, 25)
        density, colour = self.set.get("leafdensity", 1), {1: 4, 2: 5}.get(self.set.get("effectcolor"), 2)
        rx, ry, up = size.real, size.imag, direction(turn)

        waves, wave = span(1, 3), span(1, 7)
        path = [base, top]
        for _ in range(2):
            i = rnd(len(path) - 1)
            a, b = path[i - 1], path[i]
            x, y = abs(a - b) * .4, abs(a - b) * .05
            path.insert(i, lerp(a, b, .5) + complex(span(-x, x), span(-y, y)))
        ways = [direction(base_turn + span(-10, 10)) * -25]
        for i in range(1, len(path) - 1):
            d = path[i + 1] - path[i - 1]
            wide = complex(d.real * 2, d.imag)
            ways.append(wide / abs(wide) * abs(d) * .2 if wide else 0j)
        ways.append(up * 30)
        total, gone, bark = sum(abs(a - b) for a, b in zip(path, path[1:])) or 1, 0, []
        for i in range(len(path) - 1):
            ends = [gone / total, (gone + abs(path[i] - path[i + 1])) / total]
            gone += abs(path[i] - path[i + 1])
            (la, ra), (lb, rb) = ((whole(max(1, math.sin(waves * 3.141592 * f) * wave + layer)),
                                   6 + 12 * (1 - math.sqrt(min(1, f)))) for f in ends)
            self.branch(2.5, path[i], la, ra, 2, ways[i], path[i + 1], lb, rb, 2, ways[i + 1], 0,
                        whole((ra + rb) * .5 * .23), bark)
        if len(bark) < 13:
            return True
        for _ in range(span(0, 8)):
            thin = span(1, 2)
            i = rnd(len(bark) - 6)
            (a, la), (b, lb) = bark[i - 1], bark[span(i + 5, len(bark)) - 1]
            slack = lerp(a, b, .5) + 1j * span(40, 150)
            last, last_l, last_r = a, la, thin + 2
            for t in range(1, 9):
                f = t / 8
                at, l = lerp(lerp(a, slack, f), lerp(slack, b, f), f), whole(lerp(la, lb, f))
                r = between(1 + (abs(f - .5) * 2 - 1) / .7, 0, 1)
                r = lerp(thin, thin + 2, r * r) + span(-1, 0)
                n = abs(at - last)
                for k in range(whole(n) + 1):
                    p = k / n if n else 0
                    self.lump(lerp(last, at, p), whole(lerp(last_l, l, p)), lerp(last_r, r, p), 0)
                last, last_l, last_r = at, l, r
        for _ in range(span(2, 12)):
            a, la = bark[span(1, 12) - 1]
            off, along, down = span(-30, 30), direction(base_turn + 90), -direction(base_turn)
            sign = (off > 0) - (off < 0)
            end, le = base + along * off + down * 20, between(la + span(-10, 10), 1, 29)
            self.branch(1.5, a, la, 6, 2, along * sign * 30 + down * 10, end, le, 2, 2, along * sign * 5 + down * 20, -1, 2)

        left, right = top + direction(turn + 90) * rx, top + direction(turn - 90) * rx
        left_up, right_up, area = left + up * ry * 2, right + up * ry * 2, rx * ry * 4
        for _ in range(whole(area * .0075) + 1):
            ball = span(12, 25)
            out, over = direction(turn + 90) * -ball * .8, up * -ball * .8
            x, y = rnd(10000) / 10000, rnd(10000) / 10000
            at = lerp(lerp(left + out, right - out, x), lerp(left_up + out + over, right_up - out + over, x), y)
            deep = whole(3 + (ball - 12) * 3 / 13)
            self.lump(at, span(layer - (10 - deep), layer), ball, deep)
        for _ in range(whole(area * .02 * density)):
            x, y = rnd(10000) / 10000, rnd(10000) / 10000
            at = lerp(lerp(left, right, x), lerp(left_up, right_up, x), y)
            at += complex(span(-20, 20) * (1 - y), span(-5, 5))
            tilt = math.atan(-(x - .5) / y) * 57.2958 + turn + span(-15, 15)
            l = span(layer - 12, layer - 10)
            self.leaf(at, between(l, 0, 29), tilt, whole(3 - 3 * max(abs(x - .5) * 2, y)), colour)
        for _ in range(whole((rx * 2 + ry * 4) * .57 * density)):
            where, x = rnd(3), rnd(10000) / 10000
            a, b, out = {1: (left, left_up, direction(turn + 90)), 2: (left_up, right_up, 0),
                         3: (right, right_up, direction(turn - 90))}[where]
            at = lerp(a, b, x)
            way = at - top
            tilt = math.atan(-way.real / way.imag) * 57.2958 if way.imag else 90
            l = span(layer - 10, layer + 3)
            far = (1 - x) ** 3 * (rnd(10000) / 10000) ** 4 * 20
            rise = (rnd(10000) / 10000) ** 5 * 20
            nudge = span(-5, 5)
            at += out * far + up * (nudge if abs(nudge) > abs(rise) else rise)
            self.leaf(at, between(l, 0, 29), tilt, 0, colour)
        for _ in range(span(2, 5) + 1):
            at = lerp(left, right, rnd(10000) / 10000)
            at += span(0, -5) * up
            end = at + 1j * span(30, 80)
            l, r = span(layer - 5, layer), span(.2, 1)
            self.branch(1.5, at, l, r, 0, 1j, end, l, r + 1, 1, 1j, -1, 2)

    # ---- signs ---------------------------------------------------------------------------------------------------

    def sign(self, tag, dp, middle):
        """The picture that a prop with a sign tag gets on top. Which one is random."""
        n = self.random(14) - 1
        if tag.startswith("Circular"):
            left, whole_box = n * 120, box(middle, 60, 60)
            for (x, y), colour in AROUND:
                self.put("circularSigns", (left, 241, left + 120, 361), [c + complex(x, y) for c in whole_box], dp, colour)
            self.put("circularSigns", (left, 121, left + 120, 241), whole_box, dp, 2)
            self.put("circularSigns", (left, 1, left + 120, 121), whole_box, dp,
                     5 if tag.endswith(" B") else 1 if tag.endswith("Off") else 4)
        elif tag.startswith("Larger"):
            src, whole_box = (n * 80, 0, n * 80 + 80, 100), box(middle, 40, 50)
            for off, colour in EDGES:
                for k in range(2):
                    self.put("largerSigns", src, [c + complex(off, off) for c in whole_box], min(29, dp + k), colour)
            self.put("largerSigns", src, whole_box, dp, ERASE)
            self.put("largerSigns", src, whole_box, min(29, dp + 1), 5 if tag.endswith(" B") else 4)
