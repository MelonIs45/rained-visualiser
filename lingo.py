"""What the renderer's effect scripts need to run as Python: Lingo's points, rectangles, lists, pictures and random numbers.

Nothing is drawn right away. Every copyPixels becomes a row of numbers, and K.paint_rows does many of them at once.
Only one effect can run at a time, see effects.py.
"""
import math
from array import array
from math import atan, cos, pi, sin, tan

import numpy as np

import kernels as K

__all__ = ["P", "R", "L", "D", "G", "PXL", "amount", "atan", "bitand", "cat", "chars", "color", "copypixelstoeffectcolor",
           "copypixelstorooteffectcolor", "cos", "degtovec", "depthpnt", "diag", "div", "eq", "givegridpos", "givemiddleoftile", "gradient", "image",
           "kind", "layer", "length", "lerp", "lookatpoint", "low", "lsqrt", "member", "mod", "movetopoint", "nothing", "painted", "pi",
           "power", "random", "rect", "replace_picture", "restrict", "rgb", "rotatetoquad", "seedfortile", "sin", "solid",
           "solidafamv", "afamvlvledit", "span", "span_down", "strayed", "string", "tan", "tb", "things", "tofloat", "toint",
           "withinboundsoflevel", "writemessage", "drfslimeapply", "joar_applyblackgoo", "joar_applydarkslime",
           "standard_applystandarderosion"]

WHITE = 0xffffff
CODES = {0xffffff: 0, 0xff0000: 1, 0x00ff00: 2, 0x0000ff: 3, 0xff00ff: 4, 0x00ffff: 5, 0xff96ff: 6, 0x96ffff: 7, 0x960096: 8,
         0x009696: 9, 0x960000: 10, 0x009600: 11, 0x000096: 12}
COLOURS = [0xffffff] * 16
for _colour, _code in CODES.items():
    COLOURS[_code] = _colour


class Everything:
    """The renderer's globals. Each effect sets its options here, and what it doesn't set stays from the one before."""


G = Everything()


# ---- numbers and words -------------------------------------------------------------------------------------------

def toint(a):
    if type(a) is int:
        return a
    if type(a) is float:
        return math.floor(a + 0.5) if a >= 0 else -math.floor(0.5 - a)
    if type(a) is str:
        return toint(float(a))
    return 0 if a is None else int(a)


def tofloat(a):
    return 0.0 if a is None else a.map(tofloat) if type(a) in (P, R) else float(a)


def div(a, b):
    """Whole numbers stay whole, and lose what is left over."""
    if type(a) is float or type(b) is float:
        return a / b if b else math.copysign(math.inf, a) if a else math.nan
    if isinstance(a, int) and isinstance(b, int):
        n = abs(a) // abs(b)
        return n if (a < 0) == (b < 0) else -n
    return a / b


def mod(a, b):
    if isinstance(a, int) and isinstance(b, int):
        n = abs(a) % abs(b)
        return -n if a < 0 else n
    return math.fmod(a, b)


def tb(a):
    if type(a) is float:
        return toint(a) != 0
    if isinstance(a, int):
        return a != 0
    return a is not None


def nothing(a):
    return a is None


def eq(a, b):
    if a is ANY or b is ANY:
        return True
    if a is None or b is None:
        return not a and not b
    if type(a) is str and type(b) is str:
        return a.lower() == b.lower()
    return a == b


class Any_:
    """Equal to everything. The camera that is being rendered, which here is always the right one."""


ANY = Any_()


def low(a):
    return a.lower() if type(a) is str else None if a is None else string(a).lower()


def string(a):
    return a if type(a) is str else "%.4f" % a if type(a) is float else "" if a is None else str(int(a))


def cat(*parts):
    return "".join([string(p) for p in parts])


def length(a):
    return len(a)


def chars(a, first, last):
    return a[first - 1:last]


def power(a, b):
    try:
        return math.pow(a, b)
    except OverflowError:
        return math.inf
    except ValueError:
        return math.nan


def lsqrt(a):
    r = math.sqrt(a) if a >= 0 else math.nan
    return r if type(a) is float else toint(r)


def bitand(a, b):
    return toint(a) & toint(b)


def span(a, b):
    """The numbers of a repeat, which may end at a fraction."""
    return range(toint(a), (b if isinstance(b, int) else math.floor(b)) + 1)


def span_down(a, b):
    return range(toint(a), (b if isinstance(b, int) else math.ceil(b)) - 1, -1)


def restrict(v, a, b):
    return a if v < a else b if v > b else v


def lerp(a, b, v):
    v = 0 if v < 0 else 1 if v > 1 else v
    if b < a:
        a, b, v = b, a, 1.0 - v
    v = a + (b - a) * v
    return a if v < a else b if v > b else v


def color(r, g=None, b=None):
    if g is None:
        return 0xffffff if not r else 0 if r == 255 else (255 - toint(r)) * 0x10101
    return toint(r) << 16 | toint(g) << 8 | toint(b)


rgb = color


# ---- points, rectangles and lists ----------------------------------------------------------------------------------

class P:
    __slots__ = ("loch", "locv")

    def __init__(self, x, y):
        self.loch, self.locv = x, y

    def __add__(self, o):
        return P(self.loch + o.loch, self.locv + o.locv) if type(o) is P else P(self.loch + o, self.locv + o)

    def __sub__(self, o):
        return P(self.loch - o.loch, self.locv - o.locv) if type(o) is P else P(self.loch - o, self.locv - o)

    def __mul__(self, o):
        return P(self.loch * o.loch, self.locv * o.locv) if type(o) is P else P(self.loch * o, self.locv * o)

    def __truediv__(self, o):
        return P(div(self.loch, o.loch), div(self.locv, o.locv)) if type(o) is P else P(div(self.loch, o), div(self.locv, o))

    __radd__, __rmul__ = __add__, __mul__

    def __rsub__(self, o):
        return P(o - self.loch, o - self.locv)

    def __neg__(self):
        return P(-self.loch, -self.locv)

    def __eq__(self, o):
        return type(o) is P and self.loch == o.loch and self.locv == o.locv

    def __getitem__(self, i):
        return self.locv if i == 2 else self.loch

    def map(self, f):
        return P(f(self.loch), f(self.locv))

    def inside(self, r):
        return 1 if r.left <= self.loch < r.right and r.top <= self.locv < r.bottom else 0


class R:
    __slots__ = ("left", "top", "right", "bottom")

    def __init__(self, a, b, c, d):
        self.left, self.top, self.right, self.bottom = a, b, c, d

    def _with(self, o, f):
        if type(o) is R:
            return R(f(self.left, o.left), f(self.top, o.top), f(self.right, o.right), f(self.bottom, o.bottom))
        if isinstance(o, list):
            return L([f(a, b) for a, b in zip(self, o)])
        return R(f(self.left, o), f(self.top, o), f(self.right, o), f(self.bottom, o))

    def __add__(self, o):
        if type(o) is R:
            return R(self.left + o.left, self.top + o.top, self.right + o.right, self.bottom + o.bottom)
        return self._with(o, lambda a, b: a + b)

    def __sub__(self, o):
        return self._with(o, lambda a, b: a - b)

    def __mul__(self, o):
        return self._with(o, lambda a, b: a * b)

    def __truediv__(self, o):
        return self._with(o, div)

    __radd__, __rmul__ = __add__, __mul__

    def __neg__(self):
        return R(-self.left, -self.top, -self.right, -self.bottom)

    def __eq__(self, o):
        return type(o) is R and tuple(self) == tuple(o)

    def __iter__(self):
        return iter((self.left, self.top, self.right, self.bottom))

    def __getitem__(self, i):
        return (self.left, self.top, self.right, self.bottom)[i - 1]

    def map(self, f):
        return R(*map(f, self))

    @property
    def width(self):
        return self.right - self.left

    @property
    def height(self):
        return self.bottom - self.top


def rect(a, b, c=None, d=None):
    if c is None:       # made from two points, it loses the fractions
        return R(toint(a.loch), toint(a.locv), toint(b.loch), toint(b.locv))
    return R(a, b, c, d)


class L(list):
    """A Lingo list, which starts counting at 1."""

    def __getitem__(self, i):
        return list.__getitem__(self, (i if type(i) is int else toint(i)) - 1)

    def __setitem__(self, i, v):
        list.__setitem__(self, toint(i) - 1, v)

    def _with(self, o, f):
        if type(o) is P:
            o = (o.loch, o.locv)
        return L([f(a, b) for a, b in zip(self, o)] if isinstance(o, (list, tuple, R)) else [f(a, o) for a in self])

    def __add__(self, o):
        return self._with(o, lambda a, b: a + b)

    def __sub__(self, o):
        return self._with(o, lambda a, b: a - b)

    def __mul__(self, o):
        return self._with(o, lambda a, b: a * b)

    def __truediv__(self, o):
        return self._with(o, div)

    def add(self, v):
        self.append(v)

    @property
    def count(self):
        return len(self)

    def getpos(self, v):
        for i, a in enumerate(self):
            if eq(a, v):
                return i + 1
        return 0

    findpos = getpos

    def deleteone(self, v):
        i = self.getpos(v)
        if i:
            del self[i - 1:i]

    def deleteat(self, i):
        i = toint(i)
        if 0 < i <= len(self):
            del self[i - 1:i]

    def getlast(self):
        return self[len(self)] if self else None

    def duplicate(self):
        return L(self)


class D(dict):
    """A Lingo property list."""

    def __getattr__(self, name):
        return self.get(name)

    def __setattr__(self, name, value):
        self[name] = value

    def findpos(self, name):
        return 1 if name.lower() in self else 0


def lingo_value(a):
    """Something from a level or an Init.txt, as the scripts want it."""
    if isinstance(a, dict):
        return D({k.lower(): lingo_value(v) for k, v in a.items()})
    if isinstance(a, tuple) and len(a) == 2:
        return P(*a)
    return L([lingo_value(v) for v in a]) if isinstance(a, (list, tuple)) else a


# ---- random numbers -----------------------------------------------------------------------------------------------

raw, drawn = [], 0          # the numbers that come next, before they are cut down to a size
state = np.ones(1, np.int64)


def reseed(seed, count=64):
    global raw, drawn
    state[0] = toint(seed) & 0xffffffff
    raw, drawn = K.random_numbers(state, count).tolist(), 0


def random(top):
    global raw, drawn
    try:
        v = raw[drawn]
    except IndexError:
        raw, drawn = K.random_numbers(state, 256).tolist(), 0
        v = raw[0]
    drawn += 1
    if type(top) is not int:
        top = toint(top)
    return (v & 0x7fffffff) % top + 1 if top > 0 else v + 1


# ---- the level ------------------------------------------------------------------------------------------------------

wide = high = 0
kinds, stuff, solids, matrix = [], [], [], []
seen = array("l")               # the cells an effect has looked at
looked = array("l")             # and the pixels: sheet, layer, y, x and what was there


def _at(x, y, l):
    if type(x) is not int or type(y) is not int or type(l) is not int:
        x, y, l = toint(x), toint(y), toint(l)
    seen.append((x - 1) * high + y - 1 if 0 < x <= wide and 0 < y <= high else -1)
    return ((x - 1) * high + y - 1) * 3 + l - 1 if 0 < x <= wide and 0 < y <= high else -1


def kind(x, y, l):
    i = _at(x, y, l)
    return kinds[i] if i >= 0 else 1


def solid(x, y, l):
    i = _at(x, y, l)
    return solids[i] if i >= 0 else 1


def things(x, y, l):
    i = _at(x, y, l)
    return L([n for n in range(1, 40) if stuff[i] >> n & 1]) if i >= 0 else L()


def solidafamv(pos, l):
    i = _at(pos.loch, pos.locv, l) if 1 <= pos.loch < wide + 1 and 1 <= pos.locv < high + 1 else -1
    return solids[i] if i >= 0 else 1


def afamvlvledit(pos, l):
    i = _at(pos.loch, pos.locv, l) if 1 <= pos.loch < wide + 1 and 1 <= pos.locv < high + 1 else -1
    return kinds[i] if i >= 0 else 1


def amount(x, y):
    i = _at(x, y, 1)
    return matrix[i // 3] if i >= 0 else 0


def withinboundsoflevel(pos):
    return 1 if 2 <= pos.loch < wide and 2 <= pos.locv < high else 0


def givegridpos(pos):
    return P(toint(pos.loch / 20.0 + 0.4999), toint(pos.locv / 20.0 + 0.4999))


def givemiddleoftile(pos):
    return P(pos.loch * 20 - 10, pos.locv * 20 - 10)


def _camera(x, y):
    """How far the pictures of the camera that sees a point best are moved."""
    global camera_seen
    camera_seen = True
    return min(corners, key=lambda c: abs(x + c[0] - 1000) + abs(y + c[1] - 600))


def strayed(pos):
    """A few scripts forget where the camera is, so what they draw is that far off in a render."""
    pos = givemiddleoftile(pos)
    x, y = _camera(pos.loch, pos.locv)
    return P(pos.loch - x, pos.locv - y)


def seedfortile(tile, seed):
    return seed + tile.loch + tile.locv * wide


# ---- directions -------------------------------------------------------------------------------------------------------

def diag(a, b):
    x, y = b.loch - a.loch, b.locv - a.locv
    r = math.sqrt(x * x + y * y)
    return r if type(x) is float or type(y) is float else toint(r)


def movetopoint(a, b, far):
    b = b - a
    d = diag(ORIGIN, b)
    return (b / d if d > 0 else P(0, 1)) * far


def degtovec(a):
    a = -2 * pi * ((a + 90) / 360.0)
    return P(-cos(a), sin(a))


def lookatpoint(a, b):
    x, y = float(a.loch) - float(b.loch), float(b.locv) - float(a.locv)
    turn = atan(y / x) if x else 1.5 * pi
    return ((0 if b.loch > a.loch else pi) - turn) * 180 / pi + 90


def rotatetoquad(r, a):
    a = -2 * pi * ((a + 90) / 360.0)
    x, y = -cos(a), sin(a)
    mx, my = (r.left + r.right) * 0.5, (r.top + r.bottom) * 0.5
    high_, wide_ = (r.bottom - r.top) * 0.5, (r.right - r.left) * 0.5
    ax, ay = x * high_, y * high_
    # the direction across, worked out the long way like the renderer
    sx, sy = _across(-x, -y, x, y)
    bx, by = sx * wide_, sy * wide_
    return L([P(mx + ax + bx, my + ay + by), P(mx + ax - bx, my + ay - by), P(mx - ax - bx, my - ay - by), P(mx - ax + bx, my - ay + by)])


def _across(ax, ay, bx, by):
    """At a right angle to a line, with the renderer's own idea of that for level and upright ones."""
    x, y = bx - ax, by - ay
    way = 1 if y < 0 else -1
    slope = y / x if x else 1
    if not slope:
        return way, way
    turned = -1.0 / slope
    d = math.sqrt(1 + turned * turned)
    return way / d, turned * way / d


def depthpnt(pnt, depth):
    """Where something deeper in the room has to be, to look like it is at a point. That depends on the camera."""
    x, y = _camera(pnt.loch, pnt.locv)
    k = (10 + (depth + 30 * tb(G.ldEvilCangleLayer)) * 0.025) * 0.1
    return P((pnt.loch + x - 700) / k + 700 - x, (pnt.locv + y - 266) / k + 266 - y)


ORIGIN = P(0, 0)


# ---- pictures ------------------------------------------------------------------------------------------------------------

ROW = 20        # target, layer, corners or not, 8 numbers for where, 4 for the part of the picture, picture, ink, colour, two strengths
rows = array("d")
flushed = 0
before = []             # what has to be drawn before those, by row
ready = True            # can pixels be looked at?
camera_seen = False     # did a script need to know where the cameras are?
assets = None
pictures = {}
sheets = None           # the four arrays that are drawn on: the room, painted colours, strength of effect colours A and B
clip = None
corners = [(0, 0)]      # for each camera, how far the pictures it is rendered on are moved
used = set()
bad = L([P(0, 0)] * 4)


def offset(camera):
    """How far a camera moves the pictures that a room is rendered on."""
    return (15 - toint(camera[0] / 20 - .49999)) * 20, (10 - toint(camera[1] / 20 - .49999)) * 20


class NotYet(Exception):
    """An effect wants to know what a pixel is, but the room hasn't been drawn that far."""


def flush():
    """Draw everything that has been asked for up to now."""
    global flushed
    if len(rows) > flushed * ROW:
        before.append(np.array(rows[flushed * ROW:], np.float64).reshape(-1, ROW))
        flushed = len(rows) // ROW
    if before:
        todo = np.concatenate(before)
        del before[:]
        if len(todo):
            K.paint_rows(*sheets(used), todo, *assets.lookup(), *corners[0], *clip)


def _where(to):
    if type(to) is R:
        return 0, to.left, to.top, to.right, to.bottom, 0, 0, 0, 0
    a, b, c, d = to
    return 1, a.loch, a.locv, b.loch, b.locv, c.loch, c.locv, d.loch, d.locv


class Layer:
    """One of the 30 pictures that a room is made of, or of the ones that go with them."""

    def __init__(self, target, number):
        self.target, self.number = target, number
        self.rect = R(0, 0, wide * 20, high * 20)
        self.width, self.height = wide * 20, high * 20

    def copypixels(self, source, to, part=None, options=None):
        if not 0 <= self.number < 30 or to is None:
            return
        options = options or {}
        ink, colour = options.get("ink"), options.get("color")
        ink = 1 if ink == 36 else 2 if ink == 39 else 0
        used.add(self.target)
        if type(source) is Wire:
            for r in source.rows:
                rows.extend((self.target, self.number, *r, 3 if self.target > 1 else ink, CODES.get(colour, 1), 1, 1))
            return
        if self.target == 0:
            image = source.code
            c = -1 if colour is None or not colour else CODES.get(colour, 1)
        elif self.target == 1:
            image, c = source.tones(), -1
        else:
            image, c = source.strong(), 0 if colour is None else colour & 255
        blend = options.get("blend", 100) / 100.0
        if blend != 1 and self.target > 1:
            ink = 4
        rows.extend((self.target, self.number, *_where(to), *(part or source.rect), image, ink, c, blend, 1))

    def setpixel(self, x, y, colour=None):
        if colour is None:
            x, y, colour = x.loch, x.locv, y
        x, y = toint(x), toint(y)
        self.copypixels(PXL, R(x, y, x + 1, y + 1), PXL.rect, {"color": colour or 0x000001})

    def getpixel(self, x, y=None):
        if y is None:
            x, y = x.loch, x.locv
        x, y = toint(x), toint(y)
        if not (0 <= x < wide * 20 and 0 <= y < high * 20 and 0 <= self.number < 30):
            return WHITE
        if not ready:
            raise NotYet
        flush()
        sheet = sheets(used)[self.target]
        there = int(sheet[y, x, self.number]) if sheet.shape[0] > 1 else 0
        looked.extend((self.target, self.number, y, x, there))
        if self.target == 0:
            return COLOURS[there & 15]
        v = 255 - there
        return v << 16 | v << 8 | v


class Picture:
    """A picture that comes with the renderer."""
    factor = 1

    def __init__(self, name, folder="Graphics"):
        self.name_, self.folder = name, folder
        self.load()

    def load(self):
        self.code = assets.image(self.name_, self.folder)
        self.width, self.height = int(assets.w[self.code]), int(assets.h[self.code])
        self.rect = R(0, 0, self.width, self.height)
        self._strong = self._tones = self._pixels = None

    def strong(self):
        if self._strong is None:
            self._strong = assets.darkness(self.name_, self.folder)
        return self._strong

    def tones(self):
        if self._tones is None:
            self._tones = assets.tones(self.name_, self.folder) or self.code
        return self._tones

    def importfileinto(self, path):
        folder, name = path.split("/")
        self.name_, self.folder = name[:-4], folder
        self.load()

    def getpixel(self, x, y=None):
        if y is None:
            x, y = x.loch, x.locv
        if self._pixels is None:
            self._pixels = assets.raw(self.name_, self.folder)
        x, y = toint(x), toint(y)
        if not (0 <= x < self.width and 0 <= y < self.height):
            return WHITE
        r, g, b = self._pixels[y, x].tolist()
        return r << 16 | g << 8 | b


class Soft(Picture):
    """softbrush2, which is always softbrush1 made lighter."""

    def copypixels(self, source, to, part=None, options=None):
        self.factor = (options or {}).get("blend", 100) / 100.0


class Wire:
    """A picture that a wire or chain is drawn on, before it is known whether it can stay."""

    def __init__(self):
        self.rows = []
        self.rect = R(0, 0, wide * 20, high * 20)

    def copypixels(self, source, to, part=None, options=None):
        self.rows.append((*_where(to), *(part or source.rect), source.code))


def image(w, h, depth):
    return Wire()


def member(name):
    if type(name) is not str:
        name = string(name)
    try:
        return pictures[name]
    except KeyError:
        pass
    n = name.lower()
    if n.startswith("layer") and n[5:].isdigit():
        found = layer(int(n[5:]))
    elif n.startswith("gradient") and n[9:].isdigit():
        found = gradient(n[8], int(n[9:]))
    elif n == "softbrush2":
        found = Soft("softbrush1")
    elif n == "previewimprt":
        found = Picture("pxl")
    else:
        found = Picture(name)
    if n in ("softbrush2", "previewimprt"):         # these change, so there can only be one of each
        found = pictures.setdefault(n, found)
    pictures[name] = found
    return found


def replace_picture(name, new):
    pictures[name] = new


layers, soaks = [], {"a": [], "b": []}


def layer(d):
    d = toint(d)
    return layers[d] if 0 <= d < 30 else Layer(0, -1)


def painted(d):
    return Layer(1, toint(d))


def gradient(letter, d):
    d = toint(d)
    return soaks[letter.lower()][d] if letter.lower() in "ab" and 0 <= d < 30 else Layer(2, -1)


def copypixelstoeffectcolor(letter, lr, to, source, part, bleed=0, blend=1.0, far=1):
    if letter not in ("A", "B") or blend <= 0:
        return
    source = member(source)
    target, lr = 2 if letter == "A" else 3, restrict(toint(lr), 0, 29)
    used.add(target)
    where = (*_where(to), *part, source.strong(), 2, 0, source.factor * blend)
    rows.extend((target, lr, *where, 1))
    if bleed > 0:
        for d in range(1, far + 1):
            rows.extend((target, min(29, lr + d), *where, min(bleed, 1)))
            rows.extend((target, max(0, lr - d), *where, min(bleed, 1)))


def copypixelstorooteffectcolor(letter, lr, to, source, part, bleed=0, blend=1.0):
    copypixelstoeffectcolor(letter, lr, to, source, part, bleed, blend, 3)


# ---- the ones that are drawn in another way ---------------------------------------------------------------------------------

def writemessage(*text):
    pass


drfslimeapply = joar_applyblackgoo = joar_applydarkslime = standard_applystandarderosion = writemessage


def start(assets_, lv, solid_, sheets_, clip_):
    """Get ready to run effects in a level. solid_: which cells count as solid."""
    global assets, wide, high, kinds, stuff, solids, layers, sheets, clip, pictures, corners
    if assets is not assets_:
        pictures = {}
    assets, (wide, high), sheets, clip = assets_, lv.size, sheets_, clip_
    kinds, stuff = lv.geo.reshape(-1).tolist(), lv.objects.reshape(-1).tolist()
    solids = solid_.astype(int).reshape(-1).tolist()
    corners = [offset(c) for c in lv.cameras]
    pictures = {k: v for k, v in pictures.items() if isinstance(v, Picture)}
    layers = [Layer(0, d) for d in range(30)]
    soaks["a"], soaks["b"] = [Layer(2, d) for d in range(30)], [Layer(3, d) for d in range(30)]
    pxl = Picture("pxl")
    PXL.__dict__.update(pxl.__dict__)
    PXL.rect, PXL.width, PXL.height = R(0, 0, 1, 1), 1, 1
    G.gRenderCameraTilePos = P(0, 0)
    G.gLOprops = D(size=P(wide, high))
    G.gCameraProps = D(cameras=L([P(*c) for c in lv.cameras]))
    G.gCurrentRenderCamera, G.the_randomseed = ANY, 0
    G.solidMtrx = Sized(wide, high)
    G.DRPxl, G.DRPxlRect, G.DRWhite = PXL, R(0, 0, 1, 1), WHITE


class Sized(L):
    """Only knows how large a room is. What is in the cells comes from solid()."""

    def __init__(self, *sizes):
        super().__init__()
        self.sizes = sizes

    @property
    def count(self):
        return self.sizes[0]

    def __getitem__(self, i):
        return Sized(*self.sizes[1:])


PXL = Picture.__new__(Picture)
