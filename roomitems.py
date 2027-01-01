"""The packed lines of a room's settings: its effects, objects and ambient sounds, as lists of separate items.

Each item stays the exact text from the file until something in it is changed, and then only that part changes, so whatever
this program doesn't know about is kept. Objects are "type><x><y><data", with the data split by "~".
"""
import difflib
import math
import random
import uuid

import devdata

SINGLE = [("Amount", 0)]
RIPPLE = "Ripple Settings"                      # the one effect with a layout of its own
KINDS = {name: kind for group in devdata.OBJECTS.values() for name, kind in group}
GROUPS = {name: group for group, items in devdata.OBJECTS.items() for name, _ in items}
# kinds of data that repeat the object's own position, and where
POSITION_COPY = {"CosmeticRipple": 4, "FlameJet": 2, "AetherRainbow": 2, "WallLight": 2, "UrbanLife": 2, "UrbanLifePath": 2,
                 "UrbanCandleHolder": 0, "TerrainGrassPatch": 0}


def split(line):
    """The items of a packed line."""
    return [i for i in (line or "").split(", ") if i.strip().strip(",")]


def join(items):
    return "".join(i + ", " for i in items) or None


def number(value, places=4):
    """A number the way the game writes them."""
    if isinstance(value, int):
        return str(value)
    text = f"{value:.{places}f}".rstrip("0").rstrip(".")
    return "0" if text in ("-0", "") else text


def to_float(text, default=0.0):
    try:
        value = float(text)
        return value if math.isfinite(value) else default
    except (TypeError, ValueError):
        return default


def merge(base, mine, theirs):
    """The line `theirs` with the changes that lead from `base` to `mine`. Used when the file changed in the meantime."""
    old, new, out = split(base), split(mine), split(theirs)
    if old == out:
        return mine
    for tag, a, b, c, d in difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes():
        if tag == "equal":
            continue
        for i in range(max(b - a, d - c)):
            was, now = old[a + i] if a + i < b else None, new[c + i] if c + i < d else None
            if was in out:
                at = out.index(was)
                out[at:at + 1] = [now] if now is not None else []
            elif now is not None and now not in out:
                # changed on both sides: this program's version replaces the other one
                name = now.split("><")[0].split("-")[0]
                other = [x for x in out if was is not None and x not in old and x.split("><")[0].split("-")[0] == name]
                if other:
                    out[out.index(other[0])] = now
                else:
                    out.append(now)
    return join(out)


# ---- effects -------------------------------------------------------------------------------------------------------------


def sliders(name):
    return devdata.SLIDERS.get(name, SINGLE)


class Effect:
    """One item of the Effects line: name-amount,more amounts-panel x-panel y."""

    def __init__(self, text):
        self.text = text
        self.parts = text.split("-")
        self.name = self.parts[0].strip()

    @classmethod
    def new(cls, name):
        if name == RIPPLE:
            return cls(f"{RIPPLE}-0-20-20-NULL-NULL-NULL-0-1-0-0")
        return cls(f"{name}-{','.join(number(v) for _, v in sliders(name))}-20-20")

    @property
    def amounts(self):
        """One amount per slider."""
        given = self.parts[1].split(",") if len(self.parts) > 1 else []
        return [to_float(given[i], start) if i < len(given) else start for i, (_, start) in enumerate(sliders(self.name))]

    def with_amount(self, i, value):
        given = self.parts[1].split(",") if len(self.parts) > 1 else []
        for j in range(len(given), i + 1):
            given.append(number(sliders(self.name)[j][1]))
        given[i] = number(value)
        return Effect("-".join([self.parts[0], ",".join(given)] + (self.parts[2:] or ["20", "20"])))

    def part(self, i, default=""):
        return self.parts[i] if i < len(self.parts) else default

    def with_part(self, i, text):
        parts, start = list(self.parts), Effect.new(self.name).parts
        while len(parts) <= i:
            parts.append(start[len(parts)] if len(parts) < len(start) else "0")
        parts[i] = text
        return Effect("-".join(parts))


# ---- objects -------------------------------------------------------------------------------------------------------------


class Thing:
    """One item of the PlacedObjects line."""

    def __init__(self, text):
        self.text = text
        self.parts = text.split("><")
        self.name = self.parts[0].strip()
        self.kind = KINDS.get(self.name, "")
        self.known = self.name in KINDS
        self.x, self.y = (to_float(self.parts[i]) if i < len(self.parts) else 0.0 for i in (1, 2))

    @classmethod
    def new(cls, name, x, y):
        kind = KINDS.get(name, "")
        data = devdata.OWN_DEFAULTS.get(name, devdata.DEFAULTS.get(kind, ""))
        thing = cls(f"{name}><{number(x, 2)}><{number(y, 2)}><{data}")
        if kind == "LightFixture":
            thing = thing.with_token(3, str(random.randrange(100)))
        elif kind == "ScavengerOutpost":
            thing = thing.with_tokens({4: number(random.random()), 5: str(random.randrange(100)),
                                       6: str(random.randrange(100))})
        elif kind == "FloatingDebris":
            thing = thing.with_tokens({2: str(random.randrange(2 ** 31 - 1)), 13: "Rock"})
        elif kind == "UrbanCandleHolder":
            thing = thing.with_token(4, str(random.randrange(111111)))
        return thing.fresh().moved(x, y)

    def fresh(self):
        """The same object with its own identity, for the kinds that have one."""
        return self.with_token(8, str(uuid.uuid4())) if self.kind == "WarpPoint" else self

    @property
    def data(self):
        return self.parts[3] if len(self.parts) > 3 else ""

    @property
    def tokens(self):
        return self.data.split("~") if self.data else []

    def token(self, i):
        """One part of the data. Older files leave out parts that were added later, which then have their usual value."""
        tokens = self.tokens
        if i < len(tokens):
            return tokens[i]
        start = devdata.DEFAULTS.get(self.kind, "").split("~")
        return start[i] if i < len(start) else ""

    def value(self, i):
        return to_float(self.token(i))

    def with_data(self, data):
        parts = self.parts + ["0", "0", ""][len(self.parts) - 1:]
        return Thing("><".join(parts[:3] + [data] + parts[4:]))

    def with_tokens(self, changes):
        tokens, start = self.tokens, devdata.DEFAULTS.get(self.kind, "").split("~")
        for i in range(len(tokens), max(changes) + 1):
            tokens.append(start[i] if i < len(start) else "0")
        for i, text in changes.items():
            tokens[i] = text
        return self.with_data("~".join(tokens))

    def with_token(self, i, text):
        return self.with_tokens({i: text})

    def moved(self, x, y):
        parts = self.parts + ["0", "0", ""][len(self.parts) - 1:]
        parts[1], parts[2] = number(x, 2), number(y, 2)
        thing, copy = Thing("><".join(parts)), POSITION_COPY.get(self.kind)
        return thing if copy is None else thing.with_tokens({copy: parts[1], copy + 1: parts[2]})


# ---- sounds --------------------------------------------------------------------------------------------------------------

EVERYWHERE, DIRECTION, SPOT = "OMNI", "DIR", "SPOT"
# where each value is in the item
VOLUME, PITCH = 4, 5
SPOT_X, SPOT_Y, SPOT_RX, SPOT_RY, SPOT_DOPPLER, SPOT_TAPER = 6, 7, 8, 9, 10, 11


class Sound:
    """One item of the AmbientSounds line."""

    def __init__(self, text):
        self.text = text
        self.parts = text.split("><")
        self.type = self.parts[0].strip()
        self.sample = self.parts[1] if len(self.parts) > 1 else ""

    @classmethod
    def new(cls, kind, sample, x=0.0, y=0.0):
        rest = {DIRECTION: ["180", "0"],
                SPOT: [number(x, 2), number(y, 2), "0", "50", "0", "0.1"]}.get(kind, [])
        return cls("><".join([kind, sample, "100", "100", "0.5", "1"] + rest))

    @property
    def key(self):
        return self.type, self.sample

    def value(self, i):
        return to_float(self.parts[i]) if i < len(self.parts) else to_float(Sound.new(self.type, "").parts[i])

    def with_values(self, changes):
        start = Sound.new(self.type, "").parts
        parts = self.parts + start[len(self.parts):]
        for i, value in changes.items():
            parts[i] = value if isinstance(value, str) else number(value)
        return Sound("><".join(parts))

    def reach(self):
        """Full volume up to the first distance, silent from the second."""
        r = math.hypot(self.value(SPOT_RX), self.value(SPOT_RY))
        return r, r + (r * 2 + 1000) * self.value(SPOT_TAPER)
