"""Fast estimate of Rained's final render, following the same drawing rules for everything common."""
import math
import os

import numpy as np
from PIL import Image

import kernels as K
from level import parse_lingo, read_init
from propdraw import BUILT_IN, PropDrawer, reach

CODES = {(255, 255, 255): 0, (255, 0, 0): 1, (0, 255, 0): 2, (0, 0, 255): 3, (255, 0, 255): 4, (0, 255, 255): 5,
         (255, 150, 255): 6, (150, 255, 255): 7, (150, 0, 150): 8, (0, 150, 150): 9,
         (150, 0, 0): 1, (0, 150, 0): 2, (0, 0, 150): 3}
SHADE = [0, 0, 1, 2, 1, 1, 2, 2, 0, 0, 0, 0, 0, 0, 0, 0]      # colour code -> palette row

TEXTURED = {"concrete": 45, "rainstone": 6, "bricks": 1, "tiny signs": 10, "cliff": 45, "non-slip metal": 5,
            "bulkmetal": 5, "massivebulkmetal": 10, "asphalt": 45}
STONE = {"Chaotic Stone": ("Small Stone", "Square Stone"), "Tiled Stone": ("Small Stone", "Square Stone"),
         "Chaotic Stone 2": ("Small Stone", "Square Stone"), "3DBricks": ("3DBrick", None)}
SLIMES = {"Slime": 1, "SlimeX3": 1, "Fat Slime": 1}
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
        self.tiles = read_init(os.path.join(data_dir, "Graphics", "Init.txt"))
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
                self.swaps_first = "backgroundscenes fix : true" in f.read().lower()
        except OSError:
            self.swaps_first = False
        self.atlas = np.zeros(1 << 22, np.uint8)
        self.used = 0
        self.off, self.w, self.h = [], [], []
        self.arrays = None

    def image(self, name, folder="Graphics"):
        """Atlas id of an image, or BLANK if there is no such file."""
        key = (folder, name.lower())
        if key not in self.ids:
            path = self.cast.get(name.lower()) or os.path.join(self.data_dir, folder, name + ".png")
            self.ids[key] = self._add(path, name.lower() in self.cast) if os.path.isfile(path) else BLANK
        return self.ids[key]

    @staticmethod
    def _load(path, cast):
        """A picture as RGBA. A render cuts off white borders, except of the pictures that come with the renderer."""
        with Image.open(path) as im:
            a = np.array(im.convert("RGBA"))
        if not cast:
            full = (a[..., :3] != 255).any(-1)
            ys, xs = np.flatnonzero(full.any(1)), np.flatnonzero(full.any(0))
            if len(ys):
                a = a[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]
        return a

    def raw(self, name, folder):
        """The colours of a picture. See-through pixels count too, as they do in a render."""
        key = (folder, name.lower())
        if key not in self.raws:
            cast = self.cast.get(key[1])
            self.raws[key] = self._load(cast or os.path.join(self.data_dir, folder, name + ".png"), cast)[..., :3].copy()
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

    def _add(self, path, cast):
        a = self._load(path, cast)
        r, g, b, alpha = (a[..., i].astype(np.int32) for i in range(4))
        code = np.where((r > 200) & (g > 200) & (b > 200), 0,
                        np.where((b >= r) & (b >= g) & (b > 60), 3, np.where((g >= r) & (g > 60), 2, 1))).astype(np.uint8)
        packed = (r << 16) | (g << 8) | b
        for (cr, cg, cb), c in CODES.items():
            code[packed == ((cr << 16) | (cg << 8) | cb)] = c
        code[alpha == 0] = 0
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

    def lookup(self):
        if self.arrays is None:
            self.arrays = (np.array(self.off, np.int64), np.array(self.w, np.int64), np.array(self.h, np.int64))
        return (self.atlas,) + self.arrays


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
    return table


class Renderer:
    def __init__(self, assets):
        self.assets = assets
        self.px = self.goo = self.dc = None        # dc: colours painted on by decals
        self.level = None
        self.missing = set()

    # ---- what changed ----------------------------------------------------------------------------------------

    def update(self, lv):
        """Redraw whatever differs from the last level. Returns the redrawn cell area, or None if nothing changed."""
        old, (w, h) = self.level, lv.size
        area = None
        if old is None or old.size != lv.size or old.seed != lv.seed or old.default_material != lv.default_material:
            self.px = np.zeros((h * 20, w * 20, 33), np.uint8)
            self.goo = np.zeros((h * 20, w * 20), np.uint8)
            self.dc = None
            area = (0, 0, w, h)
        else:
            boxes = self._changes(old, lv)
            if boxes:
                area = (max(0, min(b[0] for b in boxes) - 4), max(0, min(b[1] for b in boxes) - 4),
                        min(w, max(b[2] for b in boxes) + 4), min(h, max(b[3] for b in boxes) + 4))
                area = self._with_whole_props(lv, area)
        relight = area is not None or old is None or old.sunlight != lv.sunlight or old.light_angle != lv.light_angle \
            or old.flatness != lv.flatness or not np.array_equal(old.light_image, lv.light_image)
        self.level = lv
        if area:
            self._draw(lv, area)
        if relight:
            if lv.sunlight:
                rad = -2 * math.pi * (lv.light_angle + 90) / 360
                reach = np.empty(lv.light_image.shape, np.int8)
                K.light(self.px, lv.light_image, self.goo, reach, -math.cos(rad), math.sin(rad), lv.flatness)
            else:
                K.unlight(self.px)
        return area or ((0, 0, 0, 0) if relight else None)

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

    def _changes(self, old, lv):
        boxes = []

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

        if repr(old.props) != repr(lv.props):
            a, b = [repr(p) for p in old.props], [repr(p) for p in lv.props]
            sa, sb = set(a), set(b)
            for props, keys, other in ((old.props, a, sb), (lv.props, b, sa)):
                for p, key in zip(props, keys):
                    if key not in other:
                        boxes.append(self._prop_box(p))

        ea, eb = old.effects, lv.effects
        if [(e["name"], e["options"]) for e in ea] != [(e["name"], e["options"]) for e in eb]:
            boxes.append((0, 0) + lv.size)
        else:
            for p, q in zip(ea, eb):
                if p["matrix"].shape == q["matrix"].shape and p["matrix"] is not q["matrix"]:
                    cells(p["matrix"] != q["matrix"])
        return boxes

    @staticmethod
    def _tile_box(t, x, y):
        (sw, sh), bf = t["sz"], t.get("bftiles", 0)
        left, top = x - (sw + 1) // 2 + 1 - bf, y - (sh + 1) // 2 + 1 - bf
        return left, top, left + sw + 2 * bf, top + sh + 2 * bf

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
        w, h = lv.size
        ax0, ay0, ax1, ay1 = area
        clip = (ax0 * 20, ay0 * 20, ax1 * 20, ay1 * 20)
        self.missing = set()
        self.default_open = lv.default_material
        K.clear(self.px, *clip)
        if self.dc is not None:
            K.clear(self.dc, *clip)
        x0, y0, x1, y1 = max(0, ax0 - 1), max(0, ay0 - 1), min(w, ax1 + 1), min(h, ay1 + 1)

        heads = []
        for x, y, l in np.argwhere(lv.head > 0):
            t = self.assets.tiles.get(lv.tiles[lv.head[x, y, l]])
            if t is None:
                self.missing.add(lv.tiles[lv.head[x, y, l]])
                continue
            b = self._tile_box(t, x, y)
            if b[2] >= ax0 and b[0] <= ax1 and b[3] >= ay0 and b[1] <= ay1:
                heads.append((rnd(x, y, l, lv.seed), int(x), int(y), int(l), t))
        heads.sort(key=lambda a: a[:4])

        jobs, poles, holes = [], [], []
        pxl = self.assets.image("pxl")
        for l in (2, 1, 0):
            late = []
            for _, x, y, tl, t in heads:
                if tl == l and lv.geo[x, y, 0] != 7:
                    if "drawLast" in (t.get("tags") or []):
                        late.append((x, y, t))
                    else:
                        self._tile(jobs, lv, x, y, l, t)
            stones = {}
            sub_geo, sub_mat = lv.geo[x0:x1, y0:y1, l], lv.material[x0:x1, y0:y1, l]
            for x, y in np.argwhere((sub_geo > 0) & (sub_mat > 0)):
                x, y = int(x) + x0, int(y) + y0
                if l == 0 and lv.geo[x, y, 0] == 7:
                    continue
                name = lv.names[lv.material[x, y, l]]
                if name in STONE and lv.geo[x, y, l] == 1:
                    stones[(x, y)] = name
                else:
                    self._material(jobs, lv, x, y, l, name)
            self._stones(jobs, lv, l, stones)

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
        self._run(jobs, clip)
        K.merge_front(self.px, *clip)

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

        self._props(lv, clip, 0)
        self._effects(lv, area, clip)
        self._props(lv, clip, 1)

        for x, y in np.argwhere(((lv.objects[x0:x1, y0:y1, 0] & 32) > 0) & (lv.geo[x0:x1, y0:y1, 0] == 1)):
            self._hole(holes, lv, int(x) + x0, int(y) + y0)
        self._run(holes, clip)

    def _tile(self, jobs, lv, x, y, l, t):
        (sw, sh), bf, tp = t["sz"], t.get("bftiles", 0), t.get("tp")
        img = self.assets.image(t["nm"])
        if img == BLANK:
            self.missing.add(t["nm"])
            return
        dp = l * 10
        left, top = (x - (sw + 1) // 2 + 1 - bf) * 20, (y - (sh + 1) // 2 + 1 - bf) * 20
        w, h = (sw + 2 * bf) * 20, (sh + 2 * bf) * 20
        r = t.get("rnd", 1)
        if r == -1:
            var = 0
            for dx, dy in ((-1, 0), (0, -1), (1, 0), (0, 1)):
                if self._geo(lv, x + dx, y + dy, 0) in (0, 6):
                    break
                var += 1
        else:
            var = rnd(x, y, l, lv.seed) % max(1, r)
        if "ramp" in (t.get("tags") or []):
            var = 0 if self._geo(lv, x, y, 0) == 3 else 1

        if tp == "box":
            n = sw * sh
            jobs.append((img, w * var, n * 20, w, h, left, top, w, h, 30 + l, 31 + l, 0, 0))
            k = 0
            for cx in range(sw):
                for cy in range(sh):
                    gx, gy = left + (cx + bf) * 20, top + (cy + bf) * 20
                    for q in range(1, 11):
                        d = dp + 10 - q
                        jobs.append((img, 40 - q, k * 20, 1, 20, gx + 15, gy, 5, 20, d, d + 1, 0, 0))
                        jobs.append((img, 20 + q, k * 20, 1, 20, gx, gy, 5, 20, d, d + 1, 0, 0))
                        jobs.append((img, 0, k * 20 + 20 - q, 20, 1, gx, gy + 15, 20, 5, d, d + 1, 0, 0))
                        jobs.append((img, 0, k * 20 + q, 20, 1, gx, gy, 20, 5, d, d + 1, 0, 0))
                    k += 1
        elif tp == "voxelStructRockType":
            end = min(30, dp + (20 if t.get("specs2") else 10))
            for d in range(dp, end, 4):
                v = rnd(x, y, l, d, lv.seed) % max(1, r)
                jobs.append((img, w * v, 1, w, h, left, top, w, h, d, min(end, d + 4), 0, 0))
        else:
            jobs.append((img, w * var, 1, w, h, left, top, w, h, 30 + l, 31 + l, 0, 0))
            d = dp
            for i, n in enumerate(t.get("repeatl") or [10]):
                if d >= 30:
                    break
                jobs.append((img, w * var, h * i + 1, w, h, left, top, w, h, d, min(30, d + n), 0, 0))
                d += n

    @staticmethod
    def _geo(lv, x, y, l):
        w, h = lv.size
        return lv.geo[x, y, l] if 0 <= x < w and 0 <= y < h else 1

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
        sheet_name = "tileSet" + ("ScaffoldingDR" if name == "Scaffolding" else name)
        sheet = self.assets.image(sheet_name)
        if sheet == BLANK:
            if not custom:
                self.missing.add(name)
            sheet_name = "tileSetStandard"
            sheet = self.assets.image(sheet_name)
        dp, X, Y = l * 10, x * 20, y * 20

        if g == 6:
            floor = self.assets.image(sheet_name + "Floor")
            if floor != BLANK:
                self._tile(jobs, lv, x, y, l, {"nm": sheet_name + "Floor", "sz": (1, 1), "tp": "voxelStruct",
                                               "repeatl": [6, 1, 1, 1, 1], "bftiles": 1, "rnd": 1})
            return

        if g == 1:
            for sx, sy, row in ((-1, -1, 2), (1, -1, 4), (1, 1, 6), (-1, 1, 8)):
                a, b = self._open(lv, x + sx, y, l, name), self._open(lv, x, y + sy, l, name)
                if a and b:
                    if self._open(lv, x + sx, y + sy, l, name):
                        col, row = 10, 2
                    else:
                        col = 8
                elif b:
                    col = 4
                    row = {6: 4, 8: 2}.get(row, row)
                elif a:
                    col = 6
                    row = {4: 2, 8: 6}.get(row, row)
                else:
                    col = 2
                u, v = (col - 1) * 10 - 5, (row - 1) * 10 - 5
                qx, qy = X + (5 if sx > 0 else -5), Y + (5 if sy > 0 else -5)
                jobs.append((sheet, u, v, 20, 20, qx, qy, 20, 20, 30 + l, 31 + l, 0, 0))
                jobs.append((sheet, u + 120, v, 20, 20, qx, qy, 20, 20, dp + 1, dp + 10, 0, 0))
        else:
            sides = {2: ((-1, 0), (0, 1)), 3: ((0, 1), (1, 0)), 4: ((-1, 0), (0, -1)), 5: ((0, -1), (1, 0))}[int(g)]
            for i, (dx, dy) in enumerate(sides):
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
        elif custom and isinstance(custom.get("texture"), dict):
            tex = self.assets.image(name + "Texture", "Materials")
            if tex != BLANK:
                tw, th = custom["texture"]["sz"]
                d = dp
                for i, n in enumerate(custom["texture"].get("repeatl") or [1]):
                    jobs.append((tex, x % tw * 20, (y % th + th * i) * 20, 20, 20, X, Y, 20, 20,
                                 d, min(dp + 10, d + n), 0, mask))
                    d += n

    def _stones(self, jobs, lv, l, cells):
        left = dict(cells)
        for (x, y), name in sorted(cells.items(), key=lambda c: rnd(c[0][0], c[0][1], l, lv.seed)):
            if (x, y) not in left:
                continue
            small, big = STONE[name]
            block = [(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)]
            use = small
            if big and all(left.get(c) == name for c in block):
                use = big
            for c in block if use == big else [(x, y)]:
                left.pop(c, None)
            if use in self.assets.tiles:
                self._tile(jobs, lv, x, y, l, self.assets.tiles[use])

    def _shortcut(self, jobs, lv, x, y, l):
        w, h = lv.size

        def has(a, b):
            return 0 <= a < w and 0 <= b < h and lv.objects[a, b, l] & 32 and lv.geo[a, b, l] == 1

        name = "shortCutHorizontal" if has(x - 1, y) and has(x + 1, y) else \
            "shortCutVertical" if has(x, y - 1) and has(x, y + 1) else "shortCutTile"
        self._tile(jobs, lv, x, y, l, {"nm": name, "sz": (1, 1), "tp": "voxelStruct", "repeatl": [1, 9]})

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

    def need_tones(self):
        """Painted colours take a lot of memory, so there is only room for them once something has them."""
        if self.dc is None:
            self.dc = np.zeros(self.px.shape[:2] + (30,), np.uint8)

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
        bf = t.get("bftiles", 0)
        return {"tp": "variedStandard" if t.get("rnd", 1) > 1 else "standard", "colortreatment": "standard",
                "sz": (t["sz"][0] + 2 * bf, t["sz"][1] + 2 * bf), "repeatl": t.get("repeatl") or [10],
                "vars": t.get("rnd", 1), "tags": t.get("tags") or []}, "Graphics"

    def _effects(self, lv, area, clip):
        w, h = lv.size
        solid = ((lv.geo == 1) & ((lv.objects & (1 << 11)) == 0)).astype(np.float32)
        self.goo[clip[1]:clip[3], clip[0]:clip[2]] = 0
        for e in lv.effects:
            m = e["matrix"]
            if m.shape != (w, h):
                continue
            la, lb = {"1": (0, 10), "2": (10, 20), "3": (20, 30), "1:st and 2:nd": (0, 20),
                      "2:nd and 3:rd": (10, 30)}.get(e["options"].get("Layers"), (0, 30))
            around = (max(0, area[0] - 1), max(0, area[1] - 3), min(w, area[2] + 1), min(h, area[3] + 1))
            if e["name"] in SLIMES:
                K.slime(self.px, m, solid, e["open"], e["repeats"] or 130.0, la, lb, lv.seed, *around, *clip)
            elif e["name"] == "DarkSlime":
                K.dark_slime(self.px, m, solid, la, lb, lv.seed, *around, *clip)
            elif e["name"] in ("BlackGoo", "Super BlackGoo"):
                K.black_goo(self.px, self.goo, m, 0, lv.seed, *clip)
            elif m.any():
                self.missing.add(e["name"])

    # ---- pipe lines and symbols, which the game draws on top of the room ---------------------------------------------

    @staticmethod
    def _on_screen(x, y, camera, depth):
        """Where the middle of a cell (in room pixels) appears for this camera, at a depth of -5 to 25."""
        k = 1 + 0.0025 * depth
        px, py = camera[0] + 700, camera[1] + 800 / 3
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
        px, py = camera[0] + 700, camera[1] + 800 / 3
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
        K.compose(self.px, K.NO_TONES if self.dc is None else self.dc, out, left, top, cx, cy, corners, lut, np.uint32(sky))
        return out, left, top
