"""Draws the effects of a level with the renderer's own scripts, see effect_scripts.py."""
import threading

import numpy as np

import effect_scripts as scripts
import kernels as K
import lingo
from lingo import D, G, L, lingo_value

LETTERS = {"Color1": ("A", 0xff00ff), "Color2": ("B", 0x00ffff), "Dead": ("C", 0x00ff00),
           "EffectColor1": ("A", 0xff00ff), "EffectColor2": ("B", 0x00ffff), "None": ("C", 0x00ff00)}
# option: which of the renderer's globals it sets, and to what
COLOURS = {"Color": ("gdLayer", "colr"), "Detail Color": ("gdDetailLayer", "colrDetail"), "Effect Color": ("gdIndLayer", "colrInd"),
           "Lamp Color": ("lampLayer", "lampColr"), "Frond Color": ("gdFrondLayer", "colrFrond")}
CHOICES = {"Fatness": ("fatOp", {}), "Size": ("chOp", {}), "Color Intensity": ("colrIntensity", {"High": "H", "Medium": "M", "Low": "L", "None": "N", "Random": "R"}),
           "Fruit Density": ("fruitDensity", {"High": "H", "Medium": "M", "Low": "L", "None": "N"}), "Leaf Density": ("leafDensity", {}),
           "Mushroom Size": ("mshrSz", {"Small": "S", "Medium": "M", "Random": "R"}),
           "Mushroom Width": ("mshrSzW", {"Small": "S", "Medium": "M", "Wide": "L", "Random": "R"}),
           "Side": ("effSide", {"Left": "L", "Right": "R", "Top": "T", "Bottom": "B", "Random": "?"}),
           "Finger Thickness": ("fingerSz", {"Small": "S", "Medium": "M", "FAT": "L", "Random": "?"}),
           "Finger Length": ("fingerLen", {"Short": "S", "Medium": "M", "Tall": "L", "Random": "?"}),
           "Blob Size": ("blobSize", {"Big": 3, "Medium": 2, "Small": 1}), "Frond Size": ("frondSz", {"None": "N", "Small": "S", "Large": "L"}),
           "Layers": ("lrSup", {})}
SWITCHES = {"3D": ("effectIn3D", "On"), "Rotate": ("gRotOp", "On"), "Affect Gradients and Decals": ("gradAf", "Yes"), "Flowers": ("hasFlowers", "On"),
            "Should grow on layer behind": ("growOnWalls", "Yes"), "Needs to be attached to walls": ("needsAttach", "Yes")}
# effects that go through a shuffled list of pictures, and how many there are
SHUFFLED = {"Fungi Flowers": (2, 5), "Colored Fungi Flowers": (2, 5), "Lighthouse Flowers": (1, 8), "Colored Lighthouse Flowers": (1, 8),
            "Foliage": (1, 28), "Assorted Trash": (1, 48), "High Grass": (1, 4), "Small Springs": (1, 7), "High Fern": (1, 2),
            "Mistletoe": (1, 6), "Fern": (1, 7), "Giant Mushroom": (1, 7), "Springs": (1, 7)}
BLANK_START = dict(gdLayer="C", colr=0x00ff00, gdDetailLayer="C", colrDetail=0x00ff00, gdIndLayer="C", colrInd=0x00ff00, lampLayer="C",
                   lampColr=0x00ff00, gdFrondLayer="C", colrFrond=0x00ff00, fatOp="2px", chOp="Small", colrIntensity="M", fruitDensity="N",
                   leafDensity=50, mshrSz="M", mshrSzW="M", effSide="?", fingerSz="M", fingerLen="M", blobSize=3, frondSz="L", lrSup="All",
                   gradAf=0, hasFlowers=0, growOnWalls=0, needsAttach=1, ldEvilCangleLayer=0)
lock = threading.Lock()


def set_options(options, before):
    """The renderer's globals for an effect. What it has no option for is still set to what the effect before it used."""
    now = {**before, "effectIn3D": 0, "gRotOp": 0, "skyRootsFix": 0, "effectSeed": 0}
    for name, value in options.items():
        if name in COLOURS and value in LETTERS:
            now[COLOURS[name][0]], now[COLOURS[name][1]] = LETTERS[value]
        elif name in CHOICES:
            key, table = CHOICES[name]
            now[key] = table.get(value, value)
        elif name in SWITCHES:
            now[SWITCHES[name][0]] = int(value == SWITCHES[name][1])
        elif name == "Require In-Bounds":
            now["skyRootsFix"] = int(value == "Yes")
        elif name == "Seed":
            now["effectSeed"] = lingo.toint(value)
    return now


def shuffled(name):
    first, last = SHUFFLED[name]
    left, out = list(range(first, last + 1)), L()
    while left:
        out.append(left.pop(lingo.random(len(left)) - 1))
    return D(list=out, listpos=1)


class Grid(L):
    """How strong an effect is, by column and row."""

    def __init__(self, x=None):
        super().__init__()
        self.x = x

    @property
    def count(self):
        return lingo.wide if self.x is None else lingo.high

    def __getitem__(self, i):
        return Grid(i) if self.x is None else lingo.amount(self.x, i)


class Cell:
    """What an effect draws in one cell, the cells and pixels it looked at for that, and where it was in its list of variants."""
    __slots__ = ("rows", "seen", "looked", "pixels", "before", "after", "holes")


class Known:
    """What is known about one effect of the room."""

    def __init__(self, key, matrix):
        self.key, self.matrix = key, matrix
        self.cells = {}
        self.cameras = None         # only if it cares about those
        self.starts = ""
        self.end = NOTHING          # drawn after all cells
        self._all = self._seen = self._looked = None

    def rows(self):
        if self._all is None:
            self._all = np.concatenate([NOTHING, *(c.rows for c in self.cells.values()), self.end])
        return self._all

    def _where(self, what):
        lists = [getattr(c, what) for c in self.cells.values()]
        if not lists:
            return np.zeros(0, np.int64), np.zeros(0, np.int64)
        return np.concatenate(lists), np.repeat(np.fromiter(self.cells, np.int64, len(lists)), [len(v) for v in lists])

    def that_saw(self, mask):
        """The cells that looked at any of these."""
        if self._seen is None:
            self._seen = self._where("seen")
        return set(self._seen[1][mask[self._seen[0]]].tolist())

    def that_read(self, mask):
        """The cells that looked at any pixels in these."""
        if self._looked is None:
            self._looked = self._where("looked")
        return set(self._looked[1][mask[self._looked[0]]].tolist())


NOTHING = np.zeros((0, lingo.ROW))


def around(rows, size):
    """The box of cells that all of these pictures are in, or None."""
    if not len(rows):
        return None
    xs, ys = rows[:, 3:11:2].copy(), rows[:, 4:11:2].copy()
    flat = rows[:, 2] == 0
    xs[flat, 2:], ys[flat, 2:] = xs[flat, :1], ys[flat, :1]
    ok = np.isfinite(xs).all(1) & np.isfinite(ys).all(1)
    if not ok.any():
        return None
    xs, ys = xs[ok], ys[ok]
    x0, y0 = max(0, int((xs.min() - 1) // 20)), max(0, int((ys.min() - 1) // 20))
    x1, y1 = min(size[0], int((xs.max() + 1) // 20) + 1), min(size[1], int((ys.max() + 1) // 20) + 1)
    return (x0, y0, x1, y1) if x0 < x1 and y0 < y1 else None


def together(boxes):
    boxes = [b for b in boxes if b]
    return tuple(f(b[i] for b in boxes) for i, f in enumerate((min, min, max, max))) if boxes else None


class EffectDrawer:
    """Draws the effects that are made of pictures, by the renderer's own scripts.

    That takes far too long to do again for every change in a room, so this keeps what every cell drew and what it looked at. Only the
    cells that looked at something that is different now have to run again. An effect that looks at pixels can only do that while the
    room is being drawn, the others have already run by then.
    """

    def __init__(self, assets, sheets):
        self.assets, self.sheets = assets, sheets
        self.known, self.next = [], []
        self.readers = set()    # the effects that look at pixels
        self.broken = set()

    def custom(self):
        """The effects from Effects/Init.txt."""
        if not hasattr(self.assets, "own_effects"):
            self.assets.own_effects = {name: lingo_value(e) for name, e in self.assets.read_effects().items()}
        return self.assets.own_effects

    def options(self, lv):
        """The renderer's globals for each effect."""
        out, now = [], BLANK_START
        for e in lv.effects:
            now = set_options(e["options"], now)
            out.append(now)
        return out

    @staticmethod
    def key(e, now):
        return e["name"], tuple(sorted(now.items()))

    def begin(self, lv, solid, changed, others):
        """Get ready to draw a room. changed: the cells that aren't the same as last time, or None for a new room. others: the
        effects that aren't drawn here. Returns boxes of cells where effects look different now."""
        self.lv, self.solid, self.now = lv, solid, self.options(lv)
        self.changed = None if changed is None else changed.reshape(-1)
        pool = [] if changed is None else list(self.known)
        self.old, self.next, boxes = [], [], []
        started = False
        for e, now in zip(lv.effects, self.now):
            key = self.key(e, now)
            old = next((k for k in pool if k.key == key and k.matrix.shape == e["matrix"].shape), None)
            if old is not None:
                pool.remove(old)
            self.old.append(old or Known(key, np.zeros_like(e["matrix"])))
            self.next.append(self.old[-1])
            if e["name"] in others or old is None and not e["matrix"].any() or self._still_right(self.old[-1], e):
                continue
            i = len(self.old) - 1
            with lock:
                if not started:
                    lingo.start(self.assets, lv, solid, self.sheets, (0, 0, 0, 0))
                    started = True
                if e["name"] not in self.readers:
                    try:
                        self._run(i, None)
                    except lingo.NotYet:
                        self.readers.add(e["name"])
                if e["name"] not in self.readers:
                    boxes.append(self._difference(i))
                else:
                    old = self.old[i]
                    again = [old.cells[pos] for pos in self._stale(old, e) if pos in old.cells]
                    boxes.append(around(np.concatenate([NOTHING, *(c.rows for c in again)]), lv.size))
        return [b for b in boxes + [around(k.rows(), lv.size) for k in pool] if b]

    def done(self):
        """The room has been drawn, so from now on this is what it looks like."""
        self.known = self.next

    def _still_right(self, known, e):
        return self.changed is not None and np.array_equal(known.matrix, e["matrix"]) and known.cameras in (None, self.lv.cameras) \
            and not (self.changed.any() and known.that_saw(self.changed)) and not known.starts

    def _stale(self, known, e):
        """The cells of an effect that have looked at something that is different now."""
        if self.changed is None or known.cameras not in (None, self.lv.cameras):
            return set(known.cells)
        return known.that_saw(self.changed | (known.matrix != e["matrix"]).reshape(-1))

    def _difference(self, i):
        """Where an effect doesn't look like last time."""
        old, new = self.old[i], self.next[i]
        if old is new or self.changed is None:
            return None
        rows = [] if np.array_equal(old.end, new.end) else [old.end, new.end]
        for pos in {**old.cells, **new.cells}:
            a, b = old.cells.get(pos), new.cells.get(pos)
            if a is not b and not (a and b and np.array_equal(a.rows, b.rows)):
                rows += [c.rows for c in (a, b) if c]
        return around(np.concatenate(rows), self.lv.size) if rows else None

    def draw(self, i, area, outer):
        """Draw effect number i in some cells. area: which of those really are different from the last time, or None if this is a new room.
        Returns a box with the pixels it looked at, and one with everything that looks different, or None for either."""
        e = self.lv.effects[i]
        corner, clip = lingo.offset(self.lv.cameras[0]), tuple(v * 20 for v in outer)
        if e["name"] in self.readers and (e["matrix"].any() or self.old[i].cells):
            with lock:
                lingo.start(self.assets, self.lv, self.solid, self.sheets, clip)
                needs = self._run(i, area)
                lingo.flush()
            return needs, self._difference(i)
        rows = self.next[i].rows()
        if len(rows):
            K.paint_rows(*self.sheets(set(np.unique(rows[:, 0]).astype(int).tolist())), rows, *self.assets.lookup(), *corner, *clip)
        return None, None

    def _run(self, i, area):
        """Run the script in every cell where that is necessary, and replace self.next[i]. area: only for effects that look at pixels, where
        those can be different. Those draw at the same time. Returns a box that has pixels it needs, but that aren't right."""
        e, now, old, lv = self.lv.effects[i], self.now[i], self.old[i], self.lv
        name, m, (w, h) = e["name"], e["matrix"], lv.size
        custom = self.custom()
        G.__dict__.update(now)
        G.gCustomEffects, G.gEffects, G.gLastImported = L(custom), L([D(efs=L(custom.values()))]), None
        effect = D(nm=name, mtrx=Grid(), options=L(), crossscreen=0)
        G.gEEprops, G.r = D(effects=L([effect])), 1
        lingo.matrix = [int(v) if v == int(v) else v for v in m.reshape(-1).tolist()]
        rows, seen, looked = lingo.rows, lingo.seen, lingo.looked
        del rows[:], seen[:], looked[:], lingo.before[:]
        lingo.flushed, lingo.ready, lingo.camera_seen = 0, area is not None, False
        lingo.used.clear()
        lingo.used.update(np.unique(old.rows()[:, 0]).astype(int).tolist())
        lingo.reseed(now["effectSeed"])
        G.gEffectProps = shuffled(name) if name in SHUFFLED else None
        G.daddyCorruptionHoles, G.mosaicPlantStarts = L(), L()
        starts = ""
        if name == "Mosaic Plants":
            scripts.alduris_initmosaicplants()
            starts = repr([(p.loch, p.locv) for p in G.mosaicPlantStarts]) + "."
            lingo.reseed(now["effectSeed"])
        later, new, reach = random_state(), Known(old.key, m), []
        stale = self._stale(old, e) if starts == old.starts else set(old.cells)
        unsure = ()
        if area is not None:
            mask = np.zeros((w, h), bool)
            mask[area[0]:area[2], area[1]:area[3]] = True
            unsure = old.that_read(mask.reshape(-1))
        ys, xs = np.nonzero(m.T > 0)
        states = now["effectSeed"] + xs + 1 + (ys + 1) * w
        first = K.first_numbers(states, 64)
        holes = []
        for n, (x, y) in enumerate(zip(xs.tolist(), ys.tolist())):
            pos, variant = x * h + y, G.gEffectProps
            cell, place = old.cells.get(pos), variant and variant.listpos
            if cell is None or pos in stale or cell.before != place or pos in unsure and not self._reads_the_same(cell):
                cell = Cell()
                cell.before = place
                G.daddyCorruptionHoles = L()
                lingo.raw, lingo.drawn, lingo.state[0] = first[n].tolist(), 0, states[n]
                try:
                    scripts.do_effectontile(x + 1, y + 1, x + 1, y + 1, effect)
                except lingo.NotYet:
                    raise
                except Exception as problem:
                    del rows[len(rows) // lingo.ROW * lingo.ROW:]       # it may have stopped halfway a row
                    self._complain(name, problem)
                cell.rows = np.array(rows, np.float64).reshape(-1, lingo.ROW)
                cell.seen = np.unique(np.array(seen, np.int64))
                cell.seen = cell.seen[cell.seen >= 0]
                cell.pixels = np.array(looked, np.int64).reshape(-1, 5)
                cell.looked = np.unique(cell.pixels[:, 3] // 20 * h + cell.pixels[:, 2] // 20)
                cell.holes, cell.after = list(G.daddyCorruptionHoles), variant and variant.listpos
                if area is not None:
                    lingo.before.append(cell.rows[lingo.flushed:])
                    if len(cell.looked):
                        reach.append(cell.looked)
                del rows[:], seen[:], looked[:]
                lingo.flushed = 0
            else:
                if variant:
                    variant.listpos = cell.after
                if area is not None:
                    lingo.before.append(cell.rows)
            new.cells[pos] = cell
            holes += cell.holes
        lingo.raw, lingo.drawn, lingo.state[0] = later
        if holes:
            self._holes(holes, now["gdLayer"])
            new.end = np.array(rows, np.float64).reshape(-1, lingo.ROW)
            if area is None:
                del rows[:]
        new.starts = starts
        if lingo.camera_seen or old.cameras is not None and new.cells:
            new.cameras = lv.cameras
        self.next[i] = new
        if not reach:
            return None
        reach = np.unique(np.concatenate(reach))
        return int((reach // h).min()), int((reach % h).min()), int((reach // h).max()) + 1, int((reach % h).max()) + 1

    @staticmethod
    def _reads_the_same(cell):
        """Is everything still there that a cell looked at?"""
        lingo.flush()
        sheets = lingo.sheets(lingo.used)
        target, layer, y, x, there = cell.pixels.T
        for t in range(4):
            mine = target == t
            if mine.any() and (sheets[t].shape[0] == 1 and there[mine].any() or sheets[t].shape[0] > 1
                               and (sheets[t][y[mine], x[mine], layer[mine]] != there[mine]).any()):
                return False
        return True

    def _complain(self, name, problem):
        if name not in self.broken:
            self.broken.add(name)
            if DEBUG:
                import traceback
                print("PROBLEM", name, repr(problem), traceback.extract_tb(problem.__traceback__)[-2:])

    @staticmethod
    def _holes(holes, letter):
        """The holes that corruption gets after all of it is there."""
        bulb, part = lingo.member("DaddyBulb"), lingo.rect(60, 1, 134, 74)
        for middle, size, turn, layer, strength in holes:
            box = lingo.rect(middle, middle) + lingo.rect(-size, -size, size, size)
            quad = lingo.rotatetoquad(box, turn)
            for d in (0, 1):
                lingo.layer(layer + d).copypixels(bulb, quad, part, {"color": 0xffffff, "ink": 36})
            if lingo.random(2) == 1 and lingo.random(100) > strength:
                lingo.layer(layer + 2).copypixels(bulb, quad, part, {"color": 0xff0000, "ink": 36})
            else:
                letter, colour = ("A", 0xff00ff) if letter == "A" else ("B", 0x00ffff)
                lingo.layer(layer + 2).copypixels(bulb, quad, part, {"color": colour, "ink": 36})
                box = lingo.rect(middle, middle) + lingo.rect(-size * 1.5, -size * 1.5, size * 1.5, size * 1.5)
                lingo.copypixelstoeffectcolor(letter, layer + 2, box, "softBrush1", lingo.member("softBrush1").rect, 0.5,
                                              lingo.lerp(lingo.random(50) * 0.01, 1.0, lingo.random(strength) * 0.01))


DEBUG = False


def random_state():
    return lingo.raw, lingo.drawn, int(lingo.state[0])
