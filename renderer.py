"""Fast estimate of Rained's final render, following the same drawing rules for everything common."""
import math
import os

import numpy as np
from PIL import Image

import erosion
import kernels as K
import lingo
from level import Level, parse_lingo, read_init, read_tiles
from effects import EffectDrawer, together
from materials import CERAMIC, ORDER, SPREAD, TILED, MaterialDrawer, paint_order, place, write_signs
from propdraw import BUILT_IN, EDGES, PropDrawer, Random, box, direction, lerp, reach, towards, turned, whole

CODES = {(255, 255, 255): 0, (255, 0, 0): 1, (0, 255, 0): 2, (0, 0, 255): 3, (255, 0, 255): 4, (0, 255, 255): 5,
         (255, 150, 255): 6, (150, 255, 255): 7, (150, 0, 150): 8, (0, 150, 150): 9,
         (150, 0, 0): 10, (0, 150, 0): 11, (0, 0, 150): 12}
SHADE = [0, 0, 1, 2, 1, 1, 2, 2, 0, 0, 0, 1, 2, 0, 0, 0]      # colour code -> palette row

TEXTURED = {"concrete": 45, "rainstone": 6, "bricks": 1, "tiny signs": 10, "cliff": 45, "non-slip metal": 5,
            "bulkmetal": 5, "massivebulkmetal": 10, "asphalt": 45}
# how many cells the parts that a tag adds can stick out
TAG_REACH = {"big wheel": 7, "sawblades": 7, "harvester": 8, "randomcords": 6, "fanblade": 2, "temple floor": 7, "larger sign": 3,
             "larger sign b": 3, "station larger sign": 3, "station larger sign b": 3, "chain holder": 1, "big sign": 2,
             "big sign b": 2, "big western sign": 2, "big western sign b": 2, "big western sign tilted": 2,
             "big western sign tilted b": 2, "lumiaireh": 2, "lumiairev": 2, "station lamp": 2}
HARVESTER_EYES = {"Harvester A": (37, -85, "HarvesterAEye", 0), "Harvester B": (75, -126, "HarvesterBEye", 10)}
GOO = ("BlackGoo", "Super BlackGoo")
ON_MATERIALS = ("Ceramic Chaos", "Stained Glass Properties", "Pattern Depth", "Pattern Chaos")      # materials use these themselves
NOT_PICTURES = {*GOO, *ON_MATERIALS, *erosion.KINDS}
LAYERS = {"1": (0, 10), "2": (10, 20), "3": (20, 30), "1:st and 2:nd": (0, 20), "2:nd and 3:rd": (10, 30)}
SLOPE_SIDES = {2: ((-1, 0), (0, 1)), 3: ((0, 1), (1, 0)), 4: ((-1, 0), (0, -1)), 5: ((0, -1), (1, 0))}
HOLE_SHAPES = ["0101", "1010", "1111", "1100", "0110", "0011", "1001", "1110", "0111", "1011", "1101", "0000"]
BLANK = -1

ROOM_EXIT, DEN, SCAV_HOLE, WORM_HOLE = 1 << 6, 1 << 7, 1 << 21, 1 << 19
# the symbols the game puts in pipe entrances, pointing up
ARROW = np.array([[abs(x - 4) <= y for x in range(9)] for y in range(5)])
DOTS = np.array([[x % 5 < 3 for x in range(13)]] * 7)


def rnd(*parts):
    h = 2166136261
    for p in parts:
        h = ((h ^ (int(p) & 0xffffffff)) * 16777619) & 0xffffffff
        h ^= h >> 13
    return h


class Assets:
    def __init__(self, rained_dir, data_dir):
        self.data_dir = data_dir
        self.rained_dir = rained_dir
        self.cast = {}
        cast_dir = os.path.join(rained_dir, "assets", "drizzle-cast")
        for f in sorted(os.listdir(cast_dir)):
            if f.endswith(".png"):
                self.cast.setdefault(f[:-4].split("_", 2)[-1].lower(), os.path.join(cast_dir, f))
        self.categories = read_tiles(os.path.join(data_dir, "Graphics", "Init.txt"))
        for f in os.listdir(cast_dir):
            if f.endswith("Needed Init.txt"):       # tiles that come with the renderer
                self.categories += read_tiles(os.path.join(cast_dir, f))
        self.by_category, self.tiles = {}, {}
        for name, tiles in self.categories:
            self.by_category.setdefault(name, tiles)
            for t in tiles:
                self.tiles.setdefault(t["nm"], t)
        self.choices = {}
        self.props = read_init(os.path.join(data_dir, "Props", "Init.txt"))
        self.materials = read_init(os.path.join(data_dir, "Materials", "Init.txt"))
        self.ids, self.images, self.raws = {}, [], {}
        self.tone_table = np.zeros((256, 3))        # painted colours, 0 to 1, by their number. 0 is none
        self.tone_ids = {}
        self.prop_colours = []
        try:
            with open(os.path.join(data_dir, "Props", "propColors.txt"), encoding="utf-8", errors="replace") as f:
                self.prop_colours = [parse_lingo(line)[1] for line in f.read().splitlines() if line.startswith("[")]
        except (OSError, TypeError, IndexError):
            pass
        try:
            with open(os.path.join(data_dir, "editorConfig.txt"), encoding="utf-8", errors="replace") as f:
                self.config = f.read().lower()
        except OSError:
            self.config = ""
        self.swaps_first = self.option("backgroundscenes fix")
        self.atlas = np.zeros(1 << 22, np.uint8)
        self.used = 0
        self.off, self.w, self.h = [], [], []
        self.arrays = self.signs = None

    def read_effects(self):
        """The effects that somebody has added themselves."""
        try:
            return read_init(os.path.join(self.data_dir, "Effects", "Init.txt"))
        except OSError:
            return {}

    def option(self, name):
        """One of the renderer's settings."""
        return name.lower() + " : true" in self.config

    def image(self, name, folder="Graphics"):
        """Atlas id of an image, or BLANK if there is no such file."""
        key = (folder, name.lower())
        if key not in self.ids:
            path = self.cast.get(name.lower()) or os.path.join(self.data_dir, folder, name + ".png")
            self.ids[key] = self._add(path, name.lower() in self.cast) if os.path.isfile(path) else BLANK
        return self.ids[key]

    @staticmethod
    def _load(path):
        """A picture as RGBA. A render cuts off white borders."""
        with Image.open(path) as im:
            a = np.array(im.convert("RGBA"))
        full = (a[..., :3] != 255).any(-1)
        ys, xs = np.flatnonzero(full.any(1)), np.flatnonzero(full.any(0))
        return a[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1] if len(ys) else a

    def raw(self, name, folder):
        """The colours of a picture. See-through pixels count too, as they do in a render."""
        key = (folder, name.lower())
        if key not in self.raws:
            cast = self.cast.get(key[1])
            self.raws[key] = self._load(cast or os.path.join(self.data_dir, folder, name + ".png"))[..., :3].copy()
        return self.raws[key]

    def tone(self, rgb):
        """The number of a painted colour. A render can have 255, so after that it is the closest one."""
        rgb = tuple(int(c) for c in rgb)
        if rgb == (0, 0, 0) or self.prop_colours and rgb == tuple(self.prop_colours[0]):
            return 0        # a render leaves out black, and the other one only stands for the rainbow shimmer
        if rgb not in self.tone_ids:
            n = len(self.tone_ids) + 1
            if n > 255:
                return int(np.abs(self.tone_table[1:] * 255 - rgb).sum(axis=1).argmin()) + 1
            self.tone_ids[rgb] = n
            self.tone_table[n] = np.array(rgb) / 255
        return self.tone_ids[rgb]

    def prop_colour(self, number):
        """The number of the colour that was picked for a prop."""
        return self.tone(self.prop_colours[number - 1]) if 0 < number <= len(self.prop_colours) else 0

    def tones(self, name, folder, tint=0):
        """Atlas id of a picture's own colours, mixed with one from the prop colour list, or None if there is no file."""
        key = ("tones", folder, name.lower(), tint)
        if key not in self.ids:
            try:
                rgb = self.raw(name, folder).astype(np.int64)
            except OSError:
                return None
            if 0 < tint <= len(self.prop_colours):
                rgb = np.minimum(255, rgb + self.prop_colours[tint - 1])
            packed = rgb[..., 0] << 16 | rgb[..., 1] << 8 | rgb[..., 2]
            empty = (packed == 0xffffff) | (packed == 0)
            if len(np.unique(packed[~empty])) > 60:
                packed = packed & 0xe0e0e0 | 0x101010       # leave room for the other pictures
                self.swaps_first = False        # the colour that a render would swap is only a few pixels of these
            colours, where = np.unique(packed, return_inverse=True)
            used = set(np.unique(packed[~empty]).tolist())
            numbers = np.array([self.tone((c >> 16, c >> 8 & 255, c & 255)) if c in used else 0 for c in colours.tolist()], np.uint8)
            codes = numbers[where.reshape(packed.shape)]
            codes[empty] = 0
            self.ids[key] = self._store(codes)
        return self.ids[key]

    def strength(self, name, folder="Graphics"):
        """Atlas id of how strong an effect colour is, from a picture that is darker where there is more of it."""
        key = ("strength", folder, name.lower())
        if key not in self.ids:
            try:
                # a render only keeps 32 shades of these
                shade = (self.raw(name, folder)[..., 0] * (31 / 255) + 0.5).astype(np.uint8)
                self.ids[key] = self._store((255.5 - shade * (255 / 31)).astype(np.uint8))
            except OSError:
                self.ids[key] = BLANK
        return self.ids[key]

    def darkness(self, name, folder="Graphics"):
        """Atlas id of how dark a picture is, from 0 for white to 255."""
        key = ("darkness", folder, name.lower())
        if key not in self.ids:
            try:
                self.ids[key] = self._store(255 - self.raw(name, folder)[..., 2])
            except OSError:
                self.ids[key] = BLANK
        return self.ids[key]

    def trash_props(self, mega):
        """The props that large trash or mega trash is made of, some of them twice: (name, size, its entry, picture folder)."""
        key = ("trash", mega)
        if key in self.choices:
            return self.choices[key]
        found = [(p, "Props") for _, props in read_tiles(os.path.join(self.data_dir, "Props", "Init.txt")) for p in props
                 if str(p.get("tp")).lower() == "standard"]
        kinds = ["voxelStruct", "voxelStructRockType"]
        if self.option("voxelStructRandomDisplace for tiles as props"):
            kinds += ["voxelStructRandomDisplaceVertical", "voxelStructRandomDisplaceHorizontal"]
        for t in (t for _, tiles in self.categories for t in tiles):
            if t.get("tp") in kinds and "notProp" not in (t.get("tags") or []):
                p = self.tile_prop(t)
                if p["tp"] == "standard":
                    found.append((p, "Graphics"))
        out = []
        for p, folder in found:
            (w, h), tags = p["sz"], p.get("tags") or []
            if mega:
                if 4 <= min(w, h) and max(w, h) <= 20 and not {"colored", "effectColorA", "effectColorB", "notMegaTrashProp"} & set(tags):
                    out.append((p["nm"], (w, h), p, folder))
            elif max(w, h) < 5 and "INTERNAL" not in tags and not ("notTrashProp" in tags and self.option("notTrashProp fix")):
                out += [(p["nm"], (w, h), p, folder)] * (2 if min(w, h) < 3 else 1)
        self.choices[key] = out
        return out

    def tile_prop(self, t):
        """The entry that a tile has in the prop list."""
        bf, rock, fixed = 2 * t.get("bftiles", 0), t.get("tp") == "voxelStructRockType", self.option("Tiles as props fixes")
        tags = [tag for tag in t.get("tags") or [] if fixed or tag in ("notTrashProp", "notMegaTrashProp", "INTERNAL")]
        if rock and not self.option("Rock types in large trash"):
            tags += ["notTrashProp", "notMegaTrashProp"]
        return {"nm": t["nm"], "tp": "variedStandard" if fixed and t.get("rnd", 1) > 1 else "standard",
                "colortreatment": "standard", "sz": (t["sz"][0] + bf, t["sz"][1] + bf),
                "repeatl": [20] if rock else t.get("repeatl") or [10], "vars": t.get("rnd", 1), "tags": tags}

    def _add(self, path, cast):
        a = self._load(path)
        r, g, b = (a[..., i].astype(np.int32) for i in range(3))        # see-through pixels count too
        code = np.full(r.shape, 2, np.uint8)        # what a render makes of any colour it doesn't know
        packed = (r << 16) | (g << 8) | b
        for (cr, cg, cb), c in CODES.items():
            code[packed == ((cr << 16) | (cg << 8) | cb)] = c
        return self._store(code)

    def _store(self, code):
        n = code.size
        while self.used + n > self.atlas.size:
            self.atlas = np.concatenate([self.atlas, np.zeros_like(self.atlas)])
        self.atlas[self.used:self.used + n] = code.ravel()
        self.off.append(self.used)
        self.h.append(code.shape[0])
        self.w.append(code.shape[1])
        self.used += n
        self.images.append(code)
        self.arrays = None
        return len(self.off) - 1

    def make_signs(self, seed):
        """Fill the texture of Tiny Signs, which a render writes new signs on every time."""
        if self.signs != seed:
            self.signs = seed
            i = self.image("Tiny SignsTexture")
            write_signs(self.images[i], self.images[self.image("tinySigns")], seed)
            self.atlas[self.off[i]:self.off[i] + self.images[i].size] = self.images[i].ravel()

    def lookup(self):
        if self.arrays is None:
            self.arrays = (np.array(self.off, np.int64), np.array(self.w, np.int64), np.array(self.h, np.int64))
        return (self.atlas,) + self.arrays


def warm_up(assets):
    """Draw a small room with every kind of random material, so that their code is compiled before it is needed."""
    lv = Level()
    names = [*SPREAD, "Tiny Signs", "Random Metal"]
    shape = (len(names) * 3 + 1, 4, 3)
    lv.geo, lv.objects, lv.head = np.zeros(shape, np.uint8), np.zeros(shape, np.uint32), np.zeros(shape, np.int32)
    lv.material = np.zeros(shape, np.int32)
    for i, name in enumerate(names):
        lv.geo[i * 3:i * 3 + 2, 1:3, 0], lv.material[i * 3:i * 3 + 2, 1:3, 0] = 1, lv.name_id(name)
    lv.default_material, lv.seed, lv.cameras, lv.camera_quads = "Concrete", 1, [(0.0, 0.0)], [[(0, 0)] * 4]
    full = np.full(shape[:2], 50.0, np.float32)
    lv.effects = [{"name": name, "matrix": full, "options": {"Color": "Color1", "Effect Color": "EffectColor1", "Seed": 1}}
                  for name in ("Slime", "DarkSlime", "BlackGoo", "Clovers", "Grass", "Wires")]
    lv.props, lv.chains = [], {}
    lv.sunlight, lv.light_angle, lv.flatness, lv.light_image = False, 0, 1, np.zeros((320, 320), np.uint8)
    Renderer(assets).update(lv)


def pipe_colours(palette_rgb):
    """0xffRRGGBB for the lines (as bright as the game's pulse makes them) and for the entrance symbols."""
    line, symbol = palette_rgb[0, 12].astype(float), palette_rgb[0, 13].astype(float)
    return [0xff000000 | int(c[0]) << 16 | int(c[1]) << 8 | int(c[2]) for c in (line, line * 0.25 + symbol * 0.75)]


def code_table():
    """[depth, sunlit, code] -> the same number a real render stores for it (see kernels.shade)."""
    table = np.zeros((30, 2, 16), np.uint32)
    for lit in range(2):
        for code in range(16):
            table[:, lit, code] = np.arange(1, 31) + 30 * SHADE[code] + 90 * lit
    table[:, :, 10:13] += 16 << 8
    return table


class Jobs:
    """Pictures to put into the room, in order. Whole pixels go to K.blit, and anything in between to K.stretch."""

    def __init__(self, renderer, clip):
        self.r, self.clip = renderer, clip
        self.blits, self.quads = [], []
        self.paint, self.glow = [], []      # painted colours, and how strong the effect colours are

    def append(self, job):
        if self.quads:
            self.flush()
        self.blits.append(job)

    def quad(self, image, src, quad, layer, last=None, colour=0):
        """Put a part of a picture (left, top, width, height), or all of it, into four corners."""
        if self.blits:
            self.flush()
        self.quads.append(self.row(image, src, quad, layer, last, colour))

    def row(self, image, src, quad, layer, last=None, colour=0):
        src = src or (0, 0, self.r.assets.w[image], self.r.assets.h[image])
        return (image, *src, *(v for c in quad for v in (c.real, c.imag)), layer, last or layer + 1, colour, 0)

    def flush(self):
        self.r._run(self.blits, self.clip)
        if self.quads:
            K.stretch(self.r.px, np.array(self.quads, np.float64), *self.r.assets.lookup(), *self.clip)
        self.blits, self.quads = [], []

    def finish(self):
        self.flush()
        for rows, name in ((self.paint, "dc"), (self.glow, "fx")):
            for sheet in (name, "fb") if rows and name == "fx" and self.r.fb is not None else (name,) if rows else ():
                K.stretch(self.r.need(sheet), np.array(rows, np.float64), *self.r.assets.lookup(), *self.clip)
        self.paint, self.glow = [], []


class NoJobs:
    """Stands in for Jobs when a tile only has to use up its random numbers."""

    class Nothing:
        def append(self, job):
            pass

    paint = glow = Nothing()

    def append(self, job):
        pass

    def quad(self, *args, **more):
        pass

    def row(self, *args, **more):
        pass


class GiveUp(Exception):
    """There is a new change to draw first."""


class Renderer:
    def __init__(self, assets):
        self.assets = assets
        self.px = self.goo = None
        self.dc = self.fx = self.fb = None        # colours painted on by decals, and how strong effect colours are
        self.materials = MaterialDrawer(assets)
        self.effects = EffectDrawer(assets, self._sheets)
        self.placed = {}        # the tiles that some materials are made of, by layer and material
        self.cut = None         # which cells have no sides on box tiles
        self.level = self.solid = None
        self.give_up = None     # see refine
        self.rough = False      # does the room have to be drawn as a whole again to be right?
        self.missing = set()

    # ---- what changed ----------------------------------------------------------------------------------------

    def update(self, lv):
        """Redraw whatever differs from the last level. Returns the redrawn cell area, or None if nothing changed."""
        old, (w, h) = self.level, lv.size
        area, before, self.cut = None, self.cut, self._cut_sides(lv)
        solid, self.solid = self.solid, self._solid(lv)
        both = any(str(v).endswith("olor2") for e in lv.effects for v in e["options"].values())
        if old is None or both and self.fb is None or old.size != lv.size or old.seed != lv.seed or old.default_material != lv.default_material:
            self.px = np.zeros((h * 20, w * 20, 33), np.uint8)
            self.goo = np.zeros((h * 20, w * 20), np.uint8)
            self.dc = self.fx = self.fb = None
            if both:        # what glows in any effect colour has to go on both, so this can't wait until an effect needs it
                self.need("fb")
            self._place(lv)
            self._put_in_order(lv)
            self.effects.begin(lv, self.solid, None, NOT_PICTURES)
            area = (0, 0, w, h)
        else:
            boxes = self._changes(old, lv)
            changed = ((old.geo != lv.geo) | (old.objects != lv.objects) | (solid != self.solid)).any(axis=2)
            boxes += self.effects.begin(lv, self.solid, changed, NOT_PICTURES)
            if any((a != b).any() for a, b in zip(before, self.cut)):
                boxes += self._changed_sides(lv, before)
            if self._signs_seed(old) != self._signs_seed(lv):
                boxes.append((0, 0, w, h))
            if boxes:
                area = (max(0, min(b[0] for b in boxes) - 4), max(0, min(b[1] for b in boxes) - 4),
                        min(w, max(b[2] for b in boxes) + 4), min(h, max(b[3] for b in boxes) + 4))
                area = self._with_whole_props(lv, area)
        relight = area is not None or old is None or old.sunlight != lv.sunlight or old.light_angle != lv.light_angle \
            or old.flatness != lv.flatness or not np.array_equal(old.light_image, lv.light_image)
        self.level = lv
        if area:
            area = self._draw(lv, area)
        self.effects.done()
        if relight:
            self._light(lv)
        return area or ((0, 0, 0, 0) if relight else None)

    def refine(self, give_up=None):
        """Draw the whole room again if a change has only been drawn roughly. Returns whether that is done.

        give_up: gets asked now and then whether there is something more important to do."""
        if not self.rough:
            return False
        lv, names = self.level, ("px", "dc", "fx", "fb", "goo")
        keep = {}
        if lv.size[0] * lv.size[1] < 10000:         # not enough memory for two of a larger one, so then it has to be finished
            keep, self.give_up = {name: getattr(self, name) for name in names}, give_up
            for name, was in keep.items():
                setattr(self, name, None if was is None else np.zeros_like(was))
        try:
            self.effects.begin(lv, self.solid, np.zeros(lv.size, bool), NOT_PICTURES)
            self._draw(lv, (0, 0) + lv.size)
            self._light(lv)
        except GiveUp:
            for name, was in keep.items():
                setattr(self, name, was)
            self.rough = True
            return False
        finally:
            self.give_up = None
        self.effects.done()
        return True

    def _busy(self):
        if self.give_up and self.give_up():
            raise GiveUp

    def _light(self, lv):
        if lv.sunlight:
            rad = -2 * math.pi * (lv.light_angle + 90) / 360
            reach = np.empty(lv.light_image.shape, np.int8)
            K.light(self.px, lv.light_image, self.goo, reach, -math.cos(rad), math.sin(rad), lv.flatness)
        else:
            K.unlight(self.px)

    @staticmethod
    def _cut_sides(lv):
        """Where box tiles have no left and right sides, and where no top and bottom ones. The renderer stops drawing them
        at the size of the room, but counts from a corner outside the camera's view, so in small rooms some are lost."""
        w, h = lv.size
        x, y = np.meshgrid(np.arange(w), np.arange(h), indexing="ij")
        near, across, down = np.full((w, h), np.inf), np.zeros((w, h), bool), np.zeros((w, h), bool)
        for cx, cy in lv.cameras:
            dx, dy = np.abs(x * 20 + 10 - cx - 700), np.abs(y * 20 + 10 - cy - 400)
            here = (dx < 720) & (dy < 420) & (dx + dy < near)
            near[here] = (dx + dy)[here]
            down[here] = (y - (whole(cy / 20 - .49999) - 10) >= h)[here]
            across[here] = (x - (whole(cx / 20 - .49999) - 15) >= w)[here]
        return down, across

    def _changed_sides(self, lv, before):
        """The box tiles that get or lose sides because a camera has moved."""
        changed = (before[0] != self.cut[0]) | (before[1] != self.cut[1])
        found = [(x, y, self.assets.tiles.get(lv.tiles[lv.head[x, y, l]])) for x, y, l in np.argwhere(lv.head > 0)]
        found += [(x, y, t) for _, tiles in self.placed.values() for x, y, t, _ in tiles]
        boxes = [self._tile_box(t, x, y) for x, y, t in found if t and t.get("tp") == "box"]
        return [b for b in boxes if changed[max(0, b[0]):b[2], max(0, b[1]):b[3]].any()]

    @staticmethod
    def _signs_seed(lv):
        """What the random numbers for Tiny Signs start from: the deepest layer that has any."""
        found = np.flatnonzero((lv.material == lv.name_ids.get("Tiny Signs", -9)).any(axis=(0, 1)))
        return lv.seed + 1 + int(found[-1]) if len(found) else None

    def _with_whole_props(self, lv, area):
        """Moss hangs over what is there, and holes change what is around them, so these are only redrawn as a whole."""
        whole = [self._prop_box(p) for p in lv.props
                 if p[1].lower().startswith("moss ") or (self._prop_info(p[1])[0] or {}).get("tp") == "antimatter"]
        while True:
            grown = area
            for b in whole:
                if b[0] < area[2] and b[2] > area[0] and b[1] < area[3] and b[3] > area[1]:
                    grown = (max(0, min(grown[0], b[0])), max(0, min(grown[1], b[1])),
                             min(lv.size[0], max(grown[2], b[2])), min(lv.size[1], max(grown[3], b[3])))
            if grown == area:
                return area
            area = grown

    def _put_in_order(self, lv):
        """Paint cells in the same order as a render. That stays as it is while the room is edited, so that adding a tile
        doesn't shuffle all the others."""
        self.order = np.full(lv.geo.shape, -1, np.int64)
        kind = np.where((lv.material < 0) & (lv.head == 0), 0, 2)
        kind[..., 0][lv.geo[..., 0] == 7] = 1
        for i, (x, y) in enumerate(lv.cameras):
            paint_order(self.order, kind, lv.seed, whole(x / 20 - .49999) - 15, whole(y / 20 - .49999) - 10, i)
        for x, y, l in np.argwhere(self.order < 0).tolist():       # what no camera sees, or the rest of a tile
            self.order[x, y, l] = 1 << 50 | rnd(x, y, l, lv.seed)

    def _place(self, lv):
        """Work out where the tiles of some materials go. Only as a whole, as they all depend on each other."""
        old, self.placed = self.placed, {}
        for name in TILED:
            i = lv.name_ids.get(name)
            for l in range(3) if i is not None else ():
                cells = np.where(lv.material[..., l] == i, lv.geo[..., l], 0)
                if cells.any():
                    key = (lv.seed, lv.size, cells.tobytes())
                    if name == "Temple Stone":
                        key += (lv.geo[..., l].tobytes(),)
                    if old.get((l, name), (None,))[0] == key:
                        self.placed[l, name] = old[l, name]
                    else:
                        self.placed[l, name] = key, place(self.assets, lv, l, name, lambda random, x, y, t: self._tile(
                            NoJobs(), lv, x, y, l, t, random))

    @staticmethod
    def _kind(lv, l, name):
        """Where a material is, also counting the cells that have no tile when it is the default one."""
        i = lv.name_ids.get(name)
        return (lv.material[..., l] == i) & (lv.geo[..., l] > 0) if i is not None else np.zeros(lv.size, bool)

    def _changes(self, old, lv):
        boxes = []
        before = self.placed
        self._place(lv)
        for key in {*before, *self.placed}:
            a, b = before.get(key, (None, [])), self.placed.get(key, (None, []))
            if a is not b:
                a, b = [{(x, y, t["nm"], s): self._tile_box(t, x, y) for x, y, t, s in p[1]} for p in (a, b)]
                boxes += [box for k, box in a.items() if k not in b] + [box for k, box in b.items() if k not in a]

        def cells(mask):
            xs, ys = np.nonzero(mask)
            if len(xs):
                boxes.append((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))

        def named(level, ids, names):
            table = np.array([rnd(*n.encode()) for n in names] + [7], np.int64)
            return table[ids]

        diff = (old.geo != lv.geo) | (old.objects != lv.objects) \
            | (named(old, old.material, old.names) != named(lv, lv.material, lv.names))
        heads = named(old, old.head, old.tiles) != named(lv, lv.head, lv.tiles)
        cells((diff | heads).any(axis=2))
        changed = (diff | heads).any(axis=2)
        if changed.any():
            xs, ys = np.flatnonzero(changed.any(axis=1)), np.flatnonzero(changed.any(axis=0))
            for name, (far, out) in SPREAD.items():
                near = np.s_[max(0, xs[0] - far):xs[-1] + far + 1, max(0, ys[0] - far):ys[-1] + far + 1]
                for level in (old, lv):
                    found = np.zeros(lv.size, bool)
                    for l in range(3) if name in level.name_ids else ():
                        found[near] |= self._kind(level, l, name)[near]
                    if found.any():
                        x, y = np.nonzero(found)
                        boxes.append((x.min() - out, y.min() - out, x.max() + 1 + out, y.max() + 1 + out))
        for x, y, l in np.argwhere(heads):
            for level in (old, lv):
                t = self.assets.tiles.get(level.tiles[level.head[x, y, l]])
                if t:
                    boxes.append(self._tile_box(t, x, y))

        if (old.objects[..., 0] != lv.objects[..., 0]).any() or (old.geo[..., 0] != lv.geo[..., 0]).any():
            # an entrance is carved differently when the far end of its pipe changes
            for x, y in np.argwhere(lv.geo[..., 0] == 7):
                if self._trace(old, int(x), int(y)) != self._trace(lv, int(x), int(y)):
                    boxes.append((x - 2, y - 2, x + 3, y + 3))

        if old.chains != lv.chains:
            for (x, y, _), (a, b) in set(old.chains.items()) ^ set(lv.chains.items()):
                boxes.append((min(x, a) - 1, min(y, b) - 1, max(x, a) + 2, max(y, b) + 2))

        if repr(old.props) != repr(lv.props):
            a, b = [repr(p) for p in old.props], [repr(p) for p in lv.props]
            sa, sb = set(a), set(b)
            for props, keys, other in ((old.props, a, sb), (lv.props, b, sa)):
                for p, key in zip(props, keys):
                    if key not in other:
                        boxes.append(self._prop_box(p))

        boxes += self._changed_effects(old, lv, cells)
        return boxes

    def _changed_effects(self, old, lv, cells):
        """What to redraw for effects that are different now. EffectDrawer adds to that where they draw outside their cells."""
        if (old.effects or lv.effects) and lingo.offset(old.cameras[0]) != lingo.offset(lv.cameras[0]):
            return [(0, 0) + lv.size]       # that changes how all of their pictures are rounded
        before, after = ([(self.effects.key(e, now), e) for e, now in zip(v.effects, self.effects.options(v))] for v in (old, lv))
        at, keys = -1, [k for k, _ in before]
        gone = set(range(len(before)))
        for key, e in after:
            i = next((i for i in sorted(gone) if keys[i] == key), None)
            if i is None:
                if e["matrix"].any() and e["name"] in ON_MATERIALS or e["name"] in GOO:
                    return [(0, 0) + lv.size]
                cells(e["matrix"] > 0)
                continue
            if i < at:          # they are in another order
                return [(0, 0) + lv.size]
            at = i
            gone.remove(i)
            if before[i][1]["matrix"].shape == e["matrix"].shape:
                cells(before[i][1]["matrix"] != e["matrix"])
        for i in gone:
            if before[i][1]["name"] in (*ON_MATERIALS, *GOO):
                return [(0, 0) + lv.size]
            cells(before[i][1]["matrix"] > 0)
        return []

    def _solid(self, lv):
        """The cells that effects see as solid ground."""
        out = (lv.geo == 1) & ((lv.objects & (1 << 11)) == 0)
        names = [] if self.assets.option("Invisible material fix") else ["Invisible"]
        if self.assets.option("Trash and Small pipes non solid"):
            names += ["Small Pipes", "Trash"]
        for name in names:
            for l in range(3):
                out[..., l] &= ~(self._kind(lv, l, name) & (lv.head[..., l] == 0))
        for i in np.unique(lv.head):
            t = self.assets.tiles.get(lv.tiles[i])
            if t and "nonSolid" in (t.get("tags") or []):
                (w, h), deep = t["sz"], 2 if isinstance(t.get("specs2"), list) else 1
                for x, y, l in np.argwhere(lv.head == i).tolist():
                    left, top = x - (w + 1) // 2 + 1, y - (h + 1) // 2 + 1
                    part = np.s_[max(0, left):left + w, max(0, top):top + h, l:l + deep]
                    out[part] &= (lv.material[part] >= 0) | (lv.head[part] > 0) & (lv.head[part] != i)
        return out

    @staticmethod
    def _tile_box(t, x, y):
        (sw, sh), bf = t["sz"], t.get("bftiles", 0)
        left, top = x - (sw + 1) // 2 + 1 - bf, y - (sh + 1) // 2 + 1 - bf
        box = left, top, left + sw + 2 * bf, top + sh + 2 * bf
        more = max((TAG_REACH.get(tag.lower(), 0) for tag in t.get("tags") or []), default=0)
        return (min(box[0], x - more), min(box[1], y - more), max(box[2], x + more + 1), max(box[3], y + more + 1)) if more else box

    def _prop_box(self, p):
        """The cells a prop can be in."""
        info, pts = self._prop_info(p[1])[0], list(p[3])
        more = reach(p, info) if info else 1
        tree = p[4].get("treeparameters")
        if tree:
            pts += [(a[0] * .8, a[1] * .8) for a in (tree["trunkpos"], tree["leafpos"])]
        pts += [(a[0] * 0.8, a[1] * 0.8) for a in p[4].get("points") or []]
        xs, ys = [a[0] / 16 for a in pts], [a[1] / 16 for a in pts]
        return int(min(xs)) - more, int(min(ys)) - more, int(max(xs)) + 1 + more, int(max(ys)) + 1 + more

    # ---- drawing -------------------------------------------------------------------------------------------------

    def _run(self, jobs, clip):
        if jobs:
            K.blit(self.px, np.array(jobs, np.int64), *self.assets.lookup(), *clip)

    def _draw(self, lv, area):
        """Draw a part of the room. Returns the cells that were drawn, which can be more than those that had to be."""
        w, h = lv.size
        far = 3 if lv.effects else 0
        eroded = np.zeros((w, h), bool)
        for e in lv.effects:
            if e["name"] in erosion.KINDS and e["matrix"].shape == (w, h):
                eroded |= e["matrix"] > 0
        while True:
            # some effects change what is already there, so they also need that around the part that is drawn
            outer = (max(0, area[0] - far), max(0, area[1] - far), min(w, area[2] + far), min(h, area[3] + far))
            names = ("px", "dc", "fx", "fb", "goo")
            part = np.s_[outer[1] * 20:outer[3] * 20, outer[0] * 20:outer[2] * 20]
            keep = {} if outer == area else {n: None if getattr(self, n) is None else getattr(self, n)[part].copy() for n in names}
            wanted = self._draw_part(lv, outer, area)
            for name, was in keep.items():
                now = getattr(self, name)
                if now is None:
                    continue
                a, b, c, d = ((v - o) * 20 for v, o in zip(area, (*outer[:2], *outer[:2])))
                if was is None:
                    was = np.zeros_like(now[part])
                was[b:d, a:c] = now[area[1] * 20:area[3] * 20, area[0] * 20:area[2] * 20]
                now[part] = was
            wanted = [box for box, inside in wanted if box and not (box[0] >= inside[0] and box[1] >= inside[1] and box[2] <= inside[2]
                                                                    and box[3] <= inside[3])]
            # what erosion does depends on everything before it in the room, so a part of it is never quite right anyway
            self.rough = area != (0, 0, w, h) and bool(eroded[outer[0]:outer[2], outer[1]:outer[3]].any() or self.rough)
            if not wanted or self.rough:
                return area
            area = together([area, *wanted])
            area = self._with_whole_props(lv, (max(0, area[0] - 1), max(0, area[1] - 1), min(w, area[2] + 1), min(h, area[3] + 1)))

    def _draw_part(self, lv, area, inner):
        """Returns boxes that effects need to be right, and the ones they should be in."""
        w, h = lv.size
        ax0, ay0, ax1, ay1 = area
        clip = (ax0 * 20, ay0 * 20, ax1 * 20, ay1 * 20)
        self.missing, self.trash = set(), []
        signs = self._signs_seed(lv)
        if signs is not None:
            self.assets.make_signs(signs)
        for array in (self.px, self.dc, self.fx, self.fb):
            if array is not None:
                K.clear(array, *clip)
        x0, y0, x1, y1 = max(0, ax0 - 1), max(0, ay0 - 1), min(w, ax1 + 1), min(h, ay1 + 1)

        def near(b):
            return b[2] >= ax0 and b[0] <= ax1 and b[3] >= ay0 and b[1] <= ay1

        heads = []
        for x, y, l in np.argwhere(lv.head > 0):
            t = self.assets.tiles.get(lv.tiles[lv.head[x, y, l]])
            if t is None:
                self.missing.add(lv.tiles[lv.head[x, y, l]])
                continue
            b, end = self._tile_box(t, x, y), lv.chains.get((x, y, l))
            if near(b) or end and near((min(x, end[0]) - 1, min(y, end[1]) - 1, max(x, end[0]) + 2, max(y, end[1]) + 2)):
                heads.append((self.order[x, y, l], int(x), int(y), int(l), t))
        heads.sort(key=lambda a: a[:4])

        jobs, poles, holes = Jobs(self, clip), [], []
        pxl = self.assets.image("pxl")
        names = [n for n in (*ORDER, *self.assets.materials) if n in lv.name_ids]
        names += [n for n in lv.names[1:] if n not in names]
        for l in (2, 1, 0):
            late = []
            for _, x, y, tl, t in heads:
                if tl == l and lv.geo[x, y, 0] != 7:
                    if "drawLast" in (t.get("tags") or []):
                        late.append((x, y, t))
                    else:
                        self._tile(jobs, lv, x, y, l, t)
            sub_geo = lv.geo[x0:x1, y0:y1, l]
            for name in names:
                mine = self._kind(lv, l, name)
                if l == 0:
                    mine &= lv.geo[..., 0] != 7
                if not mine.any():
                    continue
                if (l, name) in self.placed:
                    for x, y, t, state in self.placed[l, name][1]:
                        if near(self._tile_box(t, x, y)):
                            self._tile(jobs, lv, x, y, l, t, Random(state))
                    continue
                out = SPREAD.get(name, (0, 1))[1]
                a, b = max(0, ax0 - out), max(0, ay0 - out)
                cells = np.argwhere(mine[a:ax1 + out, b:ay1 + out]) + (a, b)
                cells = cells[np.argsort(self.order[cells[:, 0], cells[:, 1], l], kind="stable")]
                if name in SPREAD:
                    jobs.flush()
                    same = self._same(lv, l, name)
                    self.trash += self.materials.draw(self.px, lv, l, name, cells.astype(np.int64), same,
                                                      self._same(lv, l, "Trash"), clip)
                elif name in CERAMIC:
                    self._ceramic(jobs, lv, l, name, cells.tolist())
                else:
                    for x, y in cells.tolist():
                        self._material(jobs, lv, x, y, l, name)

            objs = lv.objects[x0:x1, y0:y1, l]
            if l < 2:
                for x, y in np.argwhere((objs & 32) > 0):
                    x, y = int(x) + x0, int(y) + y0
                    if lv.geo[x, y, l] == 1 and lv.material[x, y, l] >= 0 and (l == 0 or lv.geo[x, y, 0] != 1):
                        self._shortcut(jobs, lv, x, y, l)
            for x, y, t in late:
                self._tile(jobs, lv, x, y, l, t)
            for bit, box in ((2, (0, 8, 20, 4)), (4, (8, 0, 4, 20))):
                for x, y in np.argwhere((objs & bit) > 0):
                    x, y = int(x) + x0, int(y) + y0
                    poles.append((pxl, 0, 0, 1, 1, x * 20 + box[0], y * 20 + box[1], box[2], box[3],
                                  l * 10 + 4, l * 10 + 5, 1, 0))
            if l == 0:
                for x, y in np.argwhere(sub_geo == 7):
                    self._entrance(jobs, lv, int(x) + x0, int(y) + y0)
            jobs.finish()
            K.merge_front(self.px, l, *clip)
            self._busy()

        rubble = []
        for x, y, l in np.argwhere((lv.objects[x0:x1, y0:y1] & (1 << 11)) > 0):
            for z in range(9):
                for k in range(3):
                    r = rnd(x + x0, y + y0, l, z, k, lv.seed)
                    img = self.assets.image("rubbleGraf%d" % (r % 4 + 1))
                    s = 22 - z + (r >> 4) % 8
                    rubble.append((img, 0, 0, self.assets.w[img], self.assets.h[img],
                                   (int(x) + x0) * 20 + 10 - s // 2 + (r >> 8) % 9 - 4,
                                   (int(y) + y0) * 20 + 10 - s // 2 + (r >> 12) % 9 - 4, s, s,
                                   int(l) * 10 + z, int(l) * 10 + z + 1, 0, 0))
        self._run(rubble, clip)
        self._run(poles, clip)

        self._trash(lv, clip)
        self._busy()
        self._props(lv, clip, 0)
        wanted = self._effects(lv, area, inner, clip)
        self._props(lv, clip, 1)

        for x, y in np.argwhere(((lv.objects[x0:x1, y0:y1, 0] & 32) > 0) & (lv.geo[x0:x1, y0:y1, 0] == 1)):
            self._hole(holes, lv, int(x) + x0, int(y) + y0)
        self._run(holes, clip)
        return wanted

    def _tile(self, jobs, lv, x, y, l, t, random=None):
        """random: where the random numbers have got to, which for a tile on its own only depends on where it is."""
        (sw, sh), bf, tp, tags = t["sz"], t.get("bftiles", 0), t.get("tp"), t.get("tags") or []
        name = t["nm"]
        img = self.assets.image(name)
        if img == BLANK:
            self.missing.add(name)
            return
        random = random or Random(lv.seed + l + 1 + x + 1 + (y + 1) * lv.size[0])
        dp = l * 10
        left, top = (x - (sw + 1) // 2 + 1 - bf) * 20, (y - (sh + 1) // 2 + 1 - bf) * 20
        w, h = (sw + 2 * bf) * 20, (sh + 2 * bf) * 20
        r = t.get("rnd", 1)

        # painted colours and effect colours are to the right of the normal pictures
        colours, rows = None, None
        effect = "effectColorA" in tags or "effectColorB" in tags
        if effect or "colored" in tags:
            rows = jobs.glow if effect else jobs.paint
            colours = self.assets.strength(name) if effect else self.assets.tones(name, "Graphics")

        def put(u, v, first, last, box=None):
            """A part of the picture for some sublayers. box: only this part of the tile."""
            a, b, c, d = box or (0, 0, w, h)
            jobs.append((img, u, v, c, d, left + a, top + b, c, d, first, last, 0, 0))
            if rows is not None and last <= 30:
                quad = [complex(left + a, top + b), complex(left + a + c, top + b), complex(left + a + c, top + b + d),
                        complex(left + a, top + b + d)]
                rows.append(jobs.row(colours, (u + w * max(1, r), v, c, d), quad, first, last))

        if tp == "box":
            var = random(r) - 1
            n = sw * sh
            jobs.append((img, w * var, n * 20, w, h, left, top, w, h, 30 + l, 31 + l, 0, 0))
            k = 0
            for cx in range(sw):
                for cy in range(sh):
                    gx, gy = left + (cx + bf) * 20, top + (cy + bf) * 20
                    at = min(max(gx // 20, 0), lv.size[0] - 1), min(max(gy // 20, 0), lv.size[1] - 1)
                    down, across = self.cut[0][at], self.cut[1][at]
                    for q in range(1, 11):
                        d = dp + 10 - q
                        if not down:
                            jobs.append((img, 40 - q, k * 20, 1, 20, gx + 15, gy, 5, 20, d, d + 1, 0, 0))
                            jobs.append((img, 20 + q, k * 20, 1, 20, gx, gy, 5, 20, d, d + 1, 0, 0))
                        if not across:
                            jobs.append((img, 0, k * 20 + 20 - q, 20, 1, gx, gy + 15, 20, 5, d, d + 1, 0, 0))
                            jobs.append((img, 0, k * 20 + q, 20, 1, gx, gy, 20, 5, d, d + 1, 0, 0))
                    k += 1
        elif tp == "voxelStructRockType":
            var, first = random(r) - 1, dp
            end = min(30, dp + (20 if isinstance(t.get("specs2"), list) else 10))
            for d in range(dp, end):
                if d in (4, 8, 12):
                    if d > first:
                        put(w * var, 1, first, d)
                    var, first = random(r) - 1, d
            put(w * var, 1, first, end)
        elif tp == "voxelStructSandType":
            for d in range(dp + 1, min(30, dp + (21 if isinstance(t.get("specs2"), list) else 11))):
                put(w * (random(r) - 1), 1, d, d + 1)
        else:
            boxes, var = [(0, 0, None)], 0
            if tp in ("voxelStructRandomDisplaceVertical", "voxelStructRandomDisplaceHorizontal"):
                # the picture is cut in two, and the parts swap places
                high, cam = tp.endswith("Vertical"), lv.cameras[0]
                away = x + 1 - whole(cam[0] / 20 - .49999) + 15 if high else y + 1 - whole(cam[1] / 20 - .49999) + 10
                cut = Random(lv.seed + away)(h if high else w)
                boxes = [(0, 0, (0, h - cut, w, cut)), (0, cut, (0, 0, w, h - cut))] if high else \
                    [(0, 0, (w - cut, 0, cut, h)), (cut, 0, (0, 0, w - cut, h))]
            elif r == -1:
                for dx, dy in ((-1, 0), (0, -1), (1, 0), (0, 1)):
                    if self._geo(lv, x + dx, y + dy, 0) in (0, 6):
                        break
                    var += 1
            else:
                var = random(r) - 1
            if "ramp" in tags:
                var = 0 if self._geo(lv, x, y, 0) == 3 else 1
            for u, v, box in boxes:
                put(w * var + u, 1 + v, 30 + l, 31 + l, box)
                d = dp
                for i, n in enumerate(t.get("repeatl") or [10]):
                    if d >= 30:
                        break
                    put(w * var + u, h * i + 1 + v, d, min(30, d + n), box)
                    d += n
        for tag in tags:
            self._tag(jobs, lv, x, y, l, t, tag.lower(), random)

    def _tag(self, jobs, lv, x, y, l, t, tag, random):
        """The extra parts that a tag gives a tile."""
        image, dp, middle = self.assets.image, l * 10, complex(x * 20 + 10, y * 20 + 10)
        front = 30 + l

        def spin(name, half, layer, colour, count=1, at=middle, off=0.0):
            img = image(name)
            jobs.quad(img, None, turned(at, half, half, random(360) + off), layer, layer + count, colour)

        def sign(parts, wide, high, at, layers, colour, way=None):
            """parts: picture, piece of it, and where that goes. The edges are light and dark, and the middle has a colour."""
            for off, c in EDGES + [(0, colour)]:
                for img, src, place in parts:
                    corners = box(at + complex(off, off), wide / 2, high / 2) if way is None else \
                        turned(at + complex(off, off), wide / 2, high / 2, way)
                    a, b, w, h = place
                    quad = [lerp(lerp(corners[0], corners[1], i / wide), lerp(corners[3], corners[2], i / wide), j / high)
                            for i, j in ((a, b), (a + w, b), (a + w, b + h), (a, b + h))]
                    for first, last in layers if off or len(layers) == 1 else layers[-1:]:
                        jobs.quad(img, src, quad, first, last, c)

        def glow(name, at, wide, high, first, last, src=None):
            img = self.assets.strength(name)
            jobs.glow.append(jobs.row(img, src, box(at, wide / 2, high / 2), max(0, first), min(30, last)))

        colour, plain = (5, tag[:-2]) if tag.endswith(" b") else (4, tag)
        if tag == "chain holder":
            end = lv.chains.get((x, y, l))
            if end:
                a, b = middle + 10.1 + 10.1j, complex(end[0] * 20 + 20.1, end[1] * 20 + 20.1)
                steps, way = whole(abs(b - a) / 12 + .4999), towards(a, b)
                wide, off = random(2) == 2, random(100) * 0.01
                for q in range(1, steps + 1):
                    jobs.quad(image("bigChainSegment"), (0, 0, 12, 20) if wide else (13, 0, 3, 20),
                              turned(a + way * 12 * (q - off), 6 if wide else 2, 10, way=way), dp + 2, dp + 3, 1)
                    wide = not wide
        elif tag == "fanblade":
            for layer in (8, 10) if l == 0 else (18, 20) if l == 1 else (23, 25):
                spin("fanBlade", 23, layer, 2)
        elif tag in ("big wheel", "sawblades"):
            wheel = tag == "big wheel"
            for layer in ((0, 7), (9, 17), (19, 27))[l]:
                spin("Big Wheel Graf" if wheel else "sawbladeGraf", 90, layer, 2 if wheel else 3, 3 if wheel else 1,
                     middle + 10 + 10j, 0.001)
        elif tag == "randomcords":
            layer = dp + random(9)
            piece = random(7)
            jobs.quad(image("randomCords"), (piece * 100 - 99, 1, 100, 100),
                      turned(middle + 10j * t["sz"][1], 50, 50, random(60) - 30), layer)
        elif plain == "big sign":
            parts = [(image("bigSigns1"), (26 * random(20) - 26, 0, 26, 30), (3, 3, 26, 30)),
                     (image("bigSigns1"), (26 * random(20) - 26, 0, 26, 30), (31, 3, 26, 30)),
                     (image("bigSigns2"), (55 * random(14) - 55, 0, 55, 24), (3, 35, 55, 24))]
            sign(parts, 60, 60, middle, [(front, front + 1)], colour)
            glow("bigSignGradient", middle, 60, 60, dp - 1, dp + 2)
        elif plain in ("big western sign", "big western sign tilted"):
            parts = [(image("bigWesternSigns"), (36 * random(20) - 36, 0, 36, 48), (0, 0, 36, 48))]
            sign(parts, 36, 48, middle + 10, [(front, front + 1)], colour, random(90) - 45.1 if "tilted" in tag else None)
            glow("bigSignGradient", middle + 10, 50, 60, dp - 1, dp + 2)
        elif "small asian sign" in tag:
            sheet = "smallAsianSignsStation" if "station" in tag else "smallAsianSigns"
            parts = [(image(sheet), (20 * random(14) - 20, 0, 20, 17), (0, 1, 20, 17))]
            wall = "on wall" in tag
            sign(parts, 20, 20, middle, [(dp + 8, dp + 10)] if wall else [(front, front + 1)], colour)
            glow("bigSignGradient", middle, 26, 26, dp + 7 if wall else dp - 1, dp + 10 if wall else dp + 2)
        elif plain in ("larger sign", "station larger sign"):
            station = "station" in tag
            parts = [(image("largerSignsStation" if station else "largerSigns"), (80 * random(14) - 80, int(station), 80, 100), (3, 3, 80, 100))]
            sign(parts, 86, 106, middle + 10, [(dp, dp + 1), (dp + 1, dp + 2)], colour)
            jobs.quad(parts[0][0], parts[0][1], box(middle + 10, 40, 50), dp, dp + 1, 256)
            for _ in range(7 * 14):     # specks on the sign's light, which are too faint to matter here
                if random(7) == 1:
                    random(random(100))
                elif random(7) == 1:
                    random(random(60))
            glow("largeSignGrad", middle + 10, 86, 106, dp, dp + 3, (0, 0, 86, 106))
        elif tag == "station lamp":
            random(1)
            jobs.quad(image("StationLamp"), None, box(middle + 11 + 1j, 20, 10), front, front + 1, 4)
            glow("StationLampGradient", middle + 11 + 1j, 40, 20, dp, dp + 3)
        elif tag in ("lumiaireh", "lumiairev"):
            w, h = (29, 11) if tag[-1] == "h" else (11, 29)
            jobs.quad(image("Lumiaire" + tag[-1].upper()), None, box(middle + 10 + 10j, w, h), dp + 7, dp + 8, 4)
            glow("Lum%sGrad" % tag[-1].upper(), middle + 10 + 10j, 2 * w, 2 * h, dp + 7, dp + 8)
        elif tag == "harvester" and t["nm"] in HARVESTER_EYES:
            dx, dy, name, more = HARVESTER_EYES[t["nm"]]
            img = image(name)
            if img != BLANK:
                for side in (-1, 1):
                    quad = turned(middle + complex(side * dx + more, dy), self.assets.w[img] / 2, self.assets.h[img] / 2, random(360))
                    jobs.quad(img, None, quad, dp + 3, min(30, dp + 7), 2)
        elif tag == "temple floor":
            tiles = self.assets.by_category.get("Temple Stone", [])
            if len(tiles) < 13:
                return
            before, after = [0 <= a < lv.size[0] and lv.tiles[lv.head[a, y, l]] == "Temple Floor" for a in (x - 8, x + 8)]
            self._tile(jobs, lv, x - 4 if before else x - 3, y - 1, l, tiles[12 if before else 6], random)
            if not after:
                self._tile(jobs, lv, x + 4, y - 1, l, tiles[7], random)

    @staticmethod
    def _geo(lv, x, y, l):
        w, h = lv.size
        return lv.geo[x, y, l] if 0 <= x < w and 0 <= y < h else 1

    def _same(self, lv, l, name):
        """Which cells continue a material, with one cell around the level."""
        mine = self._kind(lv, l, name) & (lv.geo[..., l] <= 5)
        return np.pad(mine, 1, constant_values=name == lv.default_material)

    def _open(self, lv, x, y, l, name):
        """Does this neighbour continue the same material?"""
        w, h = lv.size
        if not (0 <= x < w and 0 <= y < h):
            return name == lv.default_material
        m = lv.material[x, y, l]
        return 1 <= lv.geo[x, y, l] <= 5 and m > 0 and lv.names[m] == name

    def _material(self, jobs, lv, x, y, l, name):
        g = lv.geo[x, y, l]
        if g > 6 or name == "Invisible":
            return
        custom = self.assets.materials.get(name)
        if custom:
            self._custom(jobs, lv, x, y, l, custom)
            return
        if name == "Sheet Metal":
            img = self.assets.image("Sheet MetalWVTile")
            for d in range(10):
                jobs.append((img, (int(g) - 1) * 20, d * 20 + 1, 20, 20, x * 20, y * 20, 20, 20, l * 10 + d, l * 10 + d + 1, 0, 0))
            return
        glass = name == "Stained Glass"
        sheet_name = "tileSet" + ("ScaffoldingDR" if name == "Scaffolding" else name)
        sheet = self.assets.image(sheet_name)
        if sheet == BLANK:
            self.missing.add(name)
            sheet_name = "tileSetStandard"
            sheet = self.assets.image(sheet_name)
        dp, X, Y = l * 10, x * 20, y * 20

        if g == 6:
            floor = "SGFL" if glass else sheet_name + "Floor"
            if self.assets.image(floor) != BLANK:
                self._tile(jobs, lv, x, y, l, {"nm": floor, "sz": (1, 1), "tp": "voxelStruct", "rnd": 1,
                                               "repeatl": [10] if glass else [6, 1, 1, 1, 1], "bftiles": 0 if glass else 1})
            if glass:
                self._glass(jobs, lv, x, y, l, 0, 10)
            return

        if g == 1:
            for sx, sy, row in ((-1, -1, 2), (1, -1, 4), (1, 1, 6), (-1, 1, 8)):
                col, row = self._corner(self._open(lv, x + sx, y, l, name), self._open(lv, x, y + sy, l, name),
                                        self._open(lv, x + sx, y + sy, l, name), row)
                u, v = (col - 1) * 10 - 5, (row - 1) * 10 - 5
                qx, qy = X + (5 if sx > 0 else -5), Y + (5 if sy > 0 else -5)
                jobs.append((sheet, u, v, 20, 20, qx, qy, 20, 20, 30 + l, 31 + l, 0, 0))
                jobs.append((sheet, u + 120, v, 20, 20, qx, qy, 20, 20, dp + 1, dp + 10, 0, 0))
        else:
            for i, (dx, dy) in enumerate(SLOPE_SIDES[int(g)]):
                u, v = 5 + 60 * i, 85 + 30 * (int(g) - 2)
                if self._open(lv, x + dx, y + dy, l, name):
                    u += 30
                jobs.append((sheet, u, v, 30, 30, X - 5, Y - 5, 30, 30, 30 + l, 31 + l, 0, 0))
                jobs.append((sheet, u + 120, v, 30, 30, X - 5, Y - 5, 30, 30, dp + 1, dp + 10, 0, 0))

        mask = int(g) if g > 1 else 0
        repeat = TEXTURED.get(name.lower())
        if repeat:
            tex = self.assets.image(name + "Texture")
            if tex != BLANK:
                u, v = ((x + 1) % repeat * 20, (y + 1) % repeat * 20) if repeat > 1 else (0, 0)
                jobs.append((tex, u, v, 20, 20, X, Y, 20, 20, dp, dp + 1, 0, mask))
        if glass:
            self._glass(jobs, lv, x, y, l, mask, 20)

    @staticmethod
    def _corner(a, b, c, row):
        """Which part of a sheet a quarter of a cell uses. a, b, c: does the material go on beside, above or below, and in the corner."""
        if a and b:
            return (10, 2) if c else (8, row)
        if b:
            return 4, {6: 4, 8: 2}.get(row, row)
        if a:
            return 6, {4: 2, 8: 6}.get(row, row)
        return 2, row

    def _custom(self, jobs, lv, x, y, l, m):
        """A material from the material list."""
        g, name, dp, X, Y = int(lv.geo[x, y, l]), m["nm"], l * 10, x * 20, y * 20
        if any(m.get(part) for part in ("autofit", "pattern", "trash", "densepipelike", "pipelike")):
            self.missing.add(name)

        def slices(part, file, u, v, w, h, step, high, at, across, mask=0, wide=1):
            """high: how much further down the next slice is. across: how far to the right the colours are."""
            img, d, tags = self.assets.image(file, "Materials"), dp, part.get("tags") or []
            if img == BLANK:        # some materials come without pictures for slopes, floors or their texture
                if part is m.get("block"):
                    self.missing.add(name)
                return
            kind = "glow" if "effectColorA" in tags or "effectColorB" in tags else "paint" if "colored" in tags else None
            for i, n in enumerate(part.get("repeatl") or [1]):
                last = min(30, d + n)
                if d < last:
                    jobs.append((img, u, v + high * i, w, h, *at, w, h, d, last, 0, mask))
                    if kind:
                        colours = self.assets.strength(file, "Materials") if kind == "glow" else self.assets.tones(file, "Materials")
                        quad = [complex(at[0] + a, at[1] + b) for a, b in ((0, 0), (w, 0), (w, h), (0, h))]
                        getattr(jobs, kind).append(jobs.row(colours, (u + across, v + high * i, w, h), quad, d, last))
                d += n

        texture = m.get("texture")
        if isinstance(texture, dict) and (g < 6 or "textureOnFloor" in (texture.get("tags") or [])):
            tw, th = texture["sz"]
            slices(texture, name + "Texture", (x + 1) % tw * 20, (y + 1) % th * 20 + 1, 20, 10 if g == 6 else 20, 0, th * 20,
                   (X, Y), tw * 20, g if 1 < g < 6 else 0)

        part = m.get("block" if g == 1 else "floor" if g == 6 else "slope")
        if not isinstance(part, dict):
            return
        many = max(1, part.get("rnd", 1))
        if g == 1:
            for i, (sx, sy, row) in enumerate(((-1, -1, 2), (1, -1, 4), (1, 1, 6), (-1, 1, 8))):
                col, row = self._corner(self._open(lv, x + sx, y, l, name), self._open(lv, x, y + sy, l, name),
                                        self._open(lv, x + sx, y + sy, l, name), row)
                slices(part, name, col * 10 - 15 + 100 * (rnd(x, y, l, i, lv.seed) % many), row * 10 - 15, 20, 20, 0, 80,
                       (X + 5 * sx, Y + 5 * sy), 100 * many)
        elif g == 6:
            size = 20 + 40 * part.get("bftiles", 0)
            slices(part, name + "Floor", size * (rnd(x, y, l, lv.seed) % many), 1, size, size, 0, size,
                   (X + 10 - size // 2, Y + 10 - size // 2), size * many)
        else:
            for i, (dx, dy) in enumerate(SLOPE_SIDES[g]):
                u = 5 + 60 * i + 120 * (rnd(x, y, l, i, lv.seed) % many) + (30 if self._open(lv, x + dx, y + dy, l, name) else 0)
                slices(part, name + "Slopes", u, 5 + 30 * (g - 2), 30, 30, 0, 130, (X - 5, Y - 5), 120 * many)

    def _glass(self, jobs, lv, x, y, l, mask, high):
        """The window of stained glass, over the normal frame."""
        kind, first, second = "1", "A", "B"
        letters = {"EffectColor1": "A", "EffectColor2": "B", "None": "C"}
        for e in lv.effects:
            if e["name"] == "Stained Glass Properties" and e["matrix"].shape == lv.size and e["matrix"][x, y] >= 1:
                options = list(e["options"].values())[1:4]
                if len(options) == 3:
                    kind = options[0] if options[0] in ("1", "2", "3") else "1"
                    first, second = letters.get(options[1], "A"), letters.get(options[2], "B")
        X, Y, dp, image = x * 20, y * 20, l * 10, self.assets.image
        for img, colour, a, b in ((image("SG%sSocket" % kind), 2, 0, 2), (image("SG" + kind + first + second), 0, 1, 2)):
            jobs.append((img, 0, 0, 20, high, X, Y, 20, high, dp + a, dp + b, colour, mask))
        jobs.glow.append(jobs.row(self.assets.strength("SG%sGrad" % kind), (0, 0, 20, high),
                                  box(complex(X + 10, Y + high / 2), 10, high / 2), dp + 1))

    def _ceramic(self, jobs, lv, l, name, cells):
        """Ceramic tiles, which an effect can shake loose."""
        image, dp, tint, pxl = self.assets.image, l * 10, CERAMIC[name], self.assets.image("pxl")
        mess = np.zeros(lv.size)
        painted = 0
        for e in lv.effects:
            if e["name"] == "Ceramic Chaos" and e["matrix"].shape == lv.size:
                first, last = LAYERS.get(e["options"].get("Layers"), (0, 30))
                if first <= dp < last:
                    mess = np.maximum(mess, e["matrix"] * 0.01)
                    if "Colored" in list(e["options"].values())[1:2] and not tint:
                        painted = self.assets.tone((239, 234, 224))
        bright = tint or painted
        for x, y in cells:
            g = int(lv.geo[x, y, l])
            if not 1 <= g <= 6:
                continue
            random = Random(lv.seed + l + 1 + x + 1 + (y + 1) * lv.size[0])
            chaos, kind = float(mess[x, y]), ("", "", "NE", "NW", "SE", "SW", "FL")[g]
            lft, tp, rght, bttm = (int(not 1 <= self._geo(lv, x + a, y + b, l) <= 6) for a, b in ((-1, 0), (0, -1), (1, 0), (0, 1)))
            pos, cube, floor = complex(x * 20 + 10, y * 20 + 10), chaos ** 3, g == 6

            def put(img, x0, y0, x1, y1, first, last, colour):
                jobs.quad(img, None, [pos + complex(*c) for c in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], dp + first, dp + last, colour)

            put(pxl if g == 1 else image("ceramicTileSilhCP" + kind), -10 + lft, -10 + tp, 10 - rght,
                (10 - bttm) // 2 if floor else 10 - bttm, 1, 10, 2 if bright else 1)
            put(image("ceramicTileSocket" + kind), -8, -8, 8, 4 if floor else 8, 1, 2, 1 if bright else 2)
            low = 4 if floor else 9
            for is_open, shapes, side, edge in ((lft, (1, 2, 4, 6), (-11, -9, -9, low), (-11, -9, -9, -8)),
                                                (rght, (1, 3, 5, 6), (9, -9, 11, low), (9, -9, 11, -8)),
                                                (tp, (1, 4, 5, 6), (-9, -11, 9, -9), (-9, -11, -8, -9)),
                                                (bttm, (1, 2, 3), (-9, 9, 9, 11), (-9, 9, -8, 11))):
                if g in shapes and (random(120) > cube * 100) & is_open:
                    put(pxl, *side, 2, 9, tint or 2)
                    put(pxl, *edge, 2, 9, tint or 3)
                    if tint:
                        jobs.glow.append(jobs.row(pxl, None, [pos + complex(side[i], side[j]) for i, j in ((0, 1), (2, 1), (2, 3), (0, 3))],
                                                  dp + 2, dp + 9, 255))
            pos += complex(random(13) - 7, random(13) - 7) * cube * random(100) * 0.01
            if (random(300 - 298 * cube) > 1) | (chaos == 0):
                turn = 1
                if random(100) < chaos * 100:
                    turn = whole(random(1000 + 4000 * chaos) * chaos)
                    for _ in range(int((1.0 - chaos) * 4)):
                        turn = random(turn)
                        if turn == 1:
                            break
                quad = box(pos, 9, 9)
                if floor:
                    quad[2:] = [pos + 9 + 4j, pos - 9 + 4j]
                if turn > 1:
                    turn = (turn - 1) * (-1 if random(2) == 1 else 1)
                    quad = turned(pos if not floor else pos - 2.5j, 9, 6.5 if floor else 9, -90.05122 + turn * 0.01)
                shape = image("ceramicTileSilh" + kind)
                jobs.quad(shape if tint else image("ceramicTile" + kind), None, quad, dp, colour=tint)
                if tint:
                    jobs.glow.append(jobs.row(self.assets.strength("ceramicTileSilh2" + kind), None, quad, dp))
                elif painted:
                    jobs.paint.append(jobs.row(shape, None, quad, dp, colour=painted))

    def _shortcut(self, jobs, lv, x, y, l):
        w, h = lv.size

        def has(a, b):
            return 0 <= a < w and 0 <= b < h and lv.objects[a, b, l] & 32 and lv.geo[a, b, l] == 1

        name = "shortCutHorizontal" if has(x - 1, y) and has(x + 1, y) else \
            "shortCutVertical" if has(x, y - 1) and has(x, y + 1) else "shortCutTile"
        self._tile(jobs, lv, x, y, l, {"nm": name, "sz": (1, 1), "tp": "voxelStruct", "repeatl": [1, 9], "rnd": 1})

    @staticmethod
    def _trace(lv, x, y):
        return Renderer.follow(lv, x, y)[0]

    @staticmethod
    def follow(lv, x, y):
        """Follow the shortcut dots from an entrance. Gives what it leads to - "pipe", "exit" (another room), "hole"
        (den etc.) or "dead end" - and where that is."""
        w, h = lv.size
        pos, last = (x, y), None
        for _ in range(1000):
            steps = [(-1, 0), (0, -1), (1, 0), (0, 1)]
            if last:
                steps.remove(last)
                steps.insert(0, last)
                steps.remove((-last[0], -last[1]))
            for d in steps:
                a, b = pos[0] + d[0], pos[1] + d[1]
                if not (0 <= a < w and 0 <= b < h):
                    continue
                o = int(lv.objects[a, b, 0])
                if o & (ROOM_EXIT | DEN | SCAV_HOLE | WORM_HOLE):
                    return "exit" if o & ROOM_EXIT else "hole", (a, b)
                if o & 32 or lv.geo[a, b, 0] == 7:
                    pos, last = (a, b), d
                    break
            else:
                break
            if lv.geo[pos[0], pos[1], 0] == 7:
                return "pipe", pos
        return "dead end", pos

    def _entrance(self, jobs, lv, x, y):
        kind = {"exit": "shortCutDots", "hole": "shortCut"}.get(self._trace(lv, x, y), "shortCutArrows")
        self._tile(jobs, lv, x, y, 0, {"nm": kind, "sz": (3, 3), "tp": "voxelStruct", "repeatl": [1, 7, 12],
                                       "bftiles": 1, "rnd": -1})

    @staticmethod
    def _pipe_shape(lv, x, y):
        """Column of shortCutsGraf for this cell: straight, corner, junction..."""
        w, h = lv.size
        shape = ""
        for dx, dy in ((-1, 0), (0, -1), (1, 0), (0, 1)):
            a, b = x + dx, y + dy
            shape += "1" if 0 <= a < w - 1 and 0 <= b < h - 1 and int(lv.objects[a, b, 0]) & 48 else "0"
        return HOLE_SHAPES.index(shape) if shape in HOLE_SHAPES else None

    def _hole(self, jobs, lv, x, y):
        shape = self._pipe_shape(lv, x, y)
        if shape is None:
            return
        u, img = 20 * shape, self.assets.image("shortCutsGraf")
        for colour, offsets in ((1, ((-1, 0), (0, -1), (-1, -1), (-2, 0), (0, -2), (-2, -2))),
                                (3, ((1, 0), (0, 1), (1, 1), (2, 0), (0, 2), (2, 2))), (2, ((0, 0),))):
            for dx, dy in offsets:
                jobs.append((img, u, 1, 20, 20, x * 20 + dx, y * 20 + dy, 20, 20, 0, 1, colour, 9))

    # ---- props and effects ---------------------------------------------------------------------------------------

    def need(self, name):
        """Painted colours and effect colours take a lot of memory, so there is only room for them once something has them."""
        if getattr(self, name) is None:
            setattr(self, name, np.zeros(self.px.shape[:2] + (30,), np.uint8))
        return getattr(self, name)

    def need_tones(self):
        self.need("dc")

    def _trash(self, lv, clip):
        """The props that large trash is made of."""
        drawer = PropDrawer(self, lv, clip)
        for layer, (name, _, info, folder), quad, seed in self.trash:
            try:
                drawer.draw([-layer, name, None, [(c.real * 0.8, c.imag * 0.8) for c in quad], {"seed": seed}], info, folder)
            except (OSError, KeyError, IndexError, TypeError, ValueError, ZeroDivisionError):
                self.missing.add(name)
        drawer.flush()

    def _props(self, lv, clip, when):
        drawer = PropDrawer(self, lv, clip)
        for p in sorted(lv.props, key=lambda p: p[4].get("renderorder", 0)):
            if p[4].get("rendertime", 0) != when:
                continue
            info, folder = self._prop_info(p[1])
            if info is None:
                self.missing.add(p[1])
                continue
            b = self._prop_box(p)
            if b[0] * 20 >= clip[2] or b[1] * 20 >= clip[3] or b[2] * 20 <= clip[0] or b[3] * 20 <= clip[1]:
                continue
            try:
                if not drawer.draw(p, info, folder):
                    self.missing.add(p[1])
            except (OSError, KeyError, IndexError, TypeError, ValueError, ZeroDivisionError):
                self.missing.add(p[1])      # a prop that is set up in a way this doesn't know
        drawer.flush()

    def _prop_info(self, name):
        """(the prop's entry in the prop list, the folder with its picture), or (None, "") if it can't be drawn"""
        info = self.assets.props.get(name) or BUILT_IN.get(name.lower())
        if info:
            return info, "Props"
        t = self.assets.tiles.get(name)
        if not t or t.get("tp") == "box":
            return None, ""
        return self.assets.tile_prop(t), "Graphics"

    def _effects(self, lv, area, inner, clip):
        (w, h), solid, wanted = lv.size, self.solid.astype(np.int64), []
        self.goo[clip[1]:clip[3], clip[0]:clip[2]] = 0
        options = self.effects.now
        for i, e in enumerate(lv.effects):
            self._busy()
            m = e["matrix"]
            if m.shape != (w, h):
                continue
            if e["name"] in erosion.KINDS:
                around = tuple(max(0, min(v, limit)) for v, limit in zip((area[0] - 3, area[1] - 3, area[2] + 3, area[3] + 3), (w, h, w, h)))
                letter = options[i]["gdLayer"] if e["name"] == "Clovers" else options[i]["gdIndLayer"]
                if e["name"] in ("Clovers", "Colored Barnacles", "Sand") and letter in "AB":
                    self.need("fx" if letter == "A" else "fb")
                erosion.draw(self.px, *(K.NO_TONES if a is None else a for a in (self.dc, self.fx, self.fb)), e["name"], options[i],
                             self.assets, solid, lv.geo > 0, m, lingo.offset(lv.cameras[0]), around, clip)
            elif e["name"] in GOO:
                around = (max(0, area[0] - 2), max(0, area[1] - 2), min(w, area[2] + 2), min(h, area[3] + 2))
                holes = ((lv.objects[..., 0] & 0b110000) > 0) & (lv.geo[..., 1] == 1)
                erosion.draw_goo(self.px, self.goo, e["name"], options[i], self.assets, m, holes, around, clip)
            elif e["name"] not in ON_MATERIALS:
                read, different = self.effects.draw(i, inner, area)
                wanted += (read, area), (different, inner)
        self.missing |= {e["name"] for e in lv.effects if e["name"] in self.effects.broken}
        return wanted

    def _sheets(self, used):
        """What effects draw on: the room, painted colours, and how strong effect colours A and B are."""
        return (self.px, *(self.need(name) if i in used else K.NO_TONES for i, name in enumerate(("dc", "fx", "fb"), 1)))

    # ---- pipe lines and symbols, which the game draws on top of the room ---------------------------------------------

    @staticmethod
    def _on_screen(x, y, camera, depth):
        """Where the middle of a cell (in room pixels) appears for this camera, at a depth of -5 to 25."""
        k = 1 + 0.0025 * depth
        px, py = camera[0] + 700, camera[1] + 266
        return (x - px) / k + px, (y - py) / k + py

    def pipe_lines(self, camera):
        """Room pixels (xs, ys) of the dash the game lights up in every pipe cell, where nothing hides it."""
        lv, cam = self.level, self.level.cameras[camera]
        sheet = self.assets.images[self.assets.image("shortCutsGraf")]
        solid, dots = lv.geo == 1, (lv.objects[..., 0] & 32) > 0
        see = lv.geo[..., 0] == 0
        layer = np.where(solid[..., 0], 0, np.where(see & solid[..., 1], 1,
                                                    np.where(see & (lv.geo[..., 1] == 0) & solid[..., 2], 2, -1)))
        all_x, all_y = [], []
        for x, y in np.argwhere(dots & (layer >= 0)):
            shape = self._pipe_shape(lv, x, y)
            if shape is None:
                continue
            depth = int(layer[x, y]) * 10 - 5
            cx, cy = self._on_screen(x * 20 + 10, y * 20 + 10, cam, depth)
            ys, xs = np.nonzero(sheet[1:21, shape * 20:shape * 20 + 20])
            xs, ys = xs + round(cx - 10), ys + round(cy - 10)
            if depth > 0:
                hidden = np.zeros(len(xs), bool)
                for l in range(depth + 5):
                    a, b = self._from_screen(xs, ys, cam, l)
                    ok = (a >= 0) & (b >= 0) & (a < self.px.shape[1]) & (b < self.px.shape[0])
                    hidden[ok] |= self.px[b[ok], a[ok], l] > 0
                xs, ys = xs[~hidden], ys[~hidden]
            all_x.append(xs)
            all_y.append(ys)
        if not all_x:
            return np.zeros(0, int), np.zeros(0, int)
        return np.concatenate(all_x), np.concatenate(all_y)

    @staticmethod
    def _from_screen(xs, ys, camera, l):
        k = 1 + 0.0025 * (l - 5)
        px, py = camera[0] + 700, camera[1] + 266
        return np.floor((xs + 0.5 - px) * k + px).astype(int), np.floor((ys + 0.5 - py) * k + py).astype(int)

    def pipe_symbols(self, camera):
        """Room pixels (xs, ys) of the arrow or dots in each pipe entrance. Dens and dead ends have none in the game."""
        lv, all_x, all_y = self.level, [np.zeros(0, int)], [np.zeros(0, int)]
        for x, y in np.argwhere(lv.geo[..., 0] == 7):
            x, y = int(x), int(y)
            symbol = {"pipe": ARROW, "exit": DOTS}.get(self._trace(lv, x, y))
            if symbol is None:
                continue
            # the pipe opens towards the first side that isn't solid; the symbol points the other way
            turns = [((-1, 0), 3), ((0, 1), 0), ((1, 0), 1), ((0, -1), 2)]
            (dx, dy), turn = next((t for t in turns if self._geo(lv, x + t[0][0], y + t[0][1], 0) != 1), ((0, 0), 0))
            shape = np.rot90(symbol, turn)
            cx, cy = self._on_screen(x * 20 + 10 + dx * 15, y * 20 + 10 + dy * 15, lv.cameras[camera], -5)
            ys, xs = np.nonzero(shape)
            all_x.append(xs + round(cx - shape.shape[1] / 2))
            all_y.append(ys + round(cy - shape.shape[0] / 2))
        return np.concatenate(all_x), np.concatenate(all_y)

    # ---- picture -------------------------------------------------------------------------------------------------

    def tones(self, codes, left, top, camera):
        """The painted colours of a picture, 0 to 1, by their number.

        With one of the renderer's options on, which it is by default, the first colour that a render comes across, row
        by row, turns into the second one it finds. The game shows it like that, so this does too.
        """
        table = self.assets.tone_table
        if self.dc is None or not self.assets.swaps_first:
            return table
        x, y = (int(v) for v in self.level.cameras[camera])
        view = codes[y - top:y - top + 800, x - left:x - left + 1400]
        painted, numbers = (view >> 8 & 8 > 0) & (view != 0xffffff), 255 - (view >> 16 & 255)
        if not painted.any():
            return table
        table, first = table.copy(), numbers.flat[painted.argmax()]
        others = painted & (numbers != first)
        if others.any():
            table[first] = table[numbers.flat[others.argmax()]]
        else:       # there is no second one, so the game reads a normal pixel in its place
            code = int(view[0, 1])
            table[first] = (code & 255) / 255, (code >> 8 & 255) / 255, (code >> 16 & 255) / 255
        return table

    def picture(self, camera, lut, sky):
        """The whole room, seen from one camera. Returns (0xffRRGGBB array, left, top) in room pixels."""
        lv = self.level
        w, h = lv.size
        cx, cy = lv.cameras[camera]
        left, top = int(min(0, cx)), int(min(0, cy))
        right, bottom = int(max(w * 20, cx + 1400)), int(max(h * 20, cy + 800))
        out = np.empty((bottom - top, right - left), np.uint32)
        corners = np.zeros((4, 2))
        for i, (deg, strength) in enumerate(lv.camera_quads[camera]):
            rad = -2 * math.pi * (deg + 90) / 360
            corners[i] = (-math.cos(rad) * strength, math.sin(rad) * strength)
        K.compose(self.px, *(K.NO_TONES if a is None else a for a in (self.dc, self.fx, self.fx if self.fb is None else self.fb)), out, left, top, cx, cy, corners, *lingo.offset((cx, cy)), lut, np.uint32(sky))
        return out, left, top
