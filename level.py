"""Reads Rain World level projects (.txt + light .png), and the asset lists that use the same format."""
import json
import re

import numpy as np

TOKEN = re.compile(r'\s*(?:(#\w+|[a-z]\w*)\s*:|"((?:[^"])*)"|(-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?)|(\w+)\s*(\()|([\[\](),])|(#?\w+))')


def parse_lingo(text):
    """Turn one Lingo value into Python: [#a: 1] -> dict (lower-case keys), [1, 2] -> list, point()/rect() -> tuple."""
    tokens = TOKEN.finditer(text)
    # each stack entry is [container, close character, pending key]
    root = []
    stack = [[root, None, None]]

    def put(value):
        top = stack[-1]
        if top[2] is not None:
            if isinstance(top[0], list):
                top[0] = {}
            top[0][top[2]] = value
            top[2] = None
        elif isinstance(top[0], list):
            top[0].append(value)

    for m in tokens:
        key, string, number, func, _, punct, word = m.groups()
        if key is not None:
            stack[-1][2] = key.lstrip("#").lower()      # Rained's own prop list leaves out some of the #
        elif string is not None:
            put(string)
        elif number is not None:
            put(float(number) if ("." in number or "e" in number or "E" in number) else int(number))
        elif func is not None:
            stack.append([[], ")", None])
        elif punct == "[":
            stack.append([[], "]", None])
        elif punct in ("]", ")"):
            if len(stack) == 1:
                break
            done = stack.pop()
            put(tuple(done[0]) if done[1] == ")" else done[0])
        elif word is not None:
            put(word)
    return root[0] if root else None


CELL = re.compile(
    r'#tp:\s*"(\w+)",\s*#data:\s*(?:"([^"]*)"|\[point\(\s*(-?\d+),\s*(-?\d+)\),\s*(?:"([^"]*)"|(-?\d+))'
    r'(?:,\s*(?:point\(\s*(-?\d+),\s*(-?\d+)\)|[^\]]*))?\]|[^\]]*)\]', re.I)
DEFAULT_MATERIAL = re.compile(r'#defaultMaterial:\s*"([^"]*)"', re.I)


class Level:
    """geo/objects/material/head are arrays indexed [x, y, layer]."""

    def __init__(self):
        self.name = ""
        self.names = []          # material names used by `material` (index 0 = "")
        self.name_ids = {}
        self.tiles = []          # tile names used by `head` (index 0 = "")
        self.tile_ids = {}
        self.name_id("")
        self.tile_id("")

    def name_id(self, name):
        if name not in self.name_ids:
            self.name_ids[name] = len(self.names)
            self.names.append(name)
        return self.name_ids[name]

    def tile_id(self, name):
        if name not in self.tile_ids:
            self.tile_ids[name] = len(self.tiles)
            self.tiles.append(name)
        return self.tile_ids[name]

    @property
    def size(self):
        return self.geo.shape[0], self.geo.shape[1]

    def set_cell(self, x, y, l, geo, objects, material, tile, is_body):
        """Apply one live cell change from the Rained script. l counts from 0."""
        self.geo[x, y, l] = geo
        bits = 0
        for o in objects:
            bits |= 1 << o
        self.objects[x, y, l] = bits
        self.head[x, y, l] = self.tile_id(tile) if tile else 0
        self.material[x, y, l] = -1 if (tile or is_body) else self.name_id(material or self.default_material)


class LevelReader:
    """Parses levels, remembering lines that did not change since last time."""

    def __init__(self):
        self.cache = {}

    def _line(self, key, text, parse):
        old = self.cache.get(key)
        if old is None or old[0] != text:
            old = self.cache[key] = (text, parse(text))
        return old[1]

    def read(self, txt_path, png_path=None):
        with open(txt_path, encoding="utf-8", errors="replace", newline="") as f:
            lines = f.read().replace("\r\n", "\n").replace("\r", "\n").split("\n")
        if len(lines) < 7 or not lines[0].startswith("[[["):
            raise ValueError("this is not a level project (rendered rooms use the same .txt name)")

        lv = Level()
        geo, objects = self._line("geo", lines[0], self._parse_geo)
        lv.geo, lv.objects = geo.copy(), objects.copy()
        w, h = lv.size

        cells, lv.default_material = self._line("tiles", lines[1], self._parse_tiles)
        lv.material = np.zeros((w, h, 3), np.int32)
        lv.head = np.zeros((w, h, 3), np.int32)
        if len(cells) != w * h * 3:
            raise ValueError("the tile data does not match the level size")
        default = lv.name_id(lv.default_material)
        mat, head = lv.material.reshape(-1), lv.head.reshape(-1)
        mat[:] = default
        lv.chains = {}       # where the chain of a chain holder ends
        for i, (tp, name, _, _, tile, _, a, b) in enumerate(cells):
            if tp == "default":
                continue
            if tp == "material":
                mat[i] = lv.name_id(name)
            elif tp == "tileHead":
                mat[i] = -1
                head[i] = lv.tile_id(tile)
                if a:
                    lv.chains[i // 3 // h, i // 3 % h, i % 3] = int(a) - 1, int(b) - 1
            elif tp == "tileBody":
                mat[i] = -1

        lv.effects = self._line("effects", lines[2], self._parse_effects)
        light = self._line("light", lines[3], parse_lingo)
        lv.light_angle = float(light.get("lightangle", 180))
        lv.flatness = max(1, int(light.get("flatness", 1)))
        info = self._line("info", lines[5], parse_lingo)
        lv.seed = int(info.get("tileseed", 0))
        lv.sunlight = bool(info.get("light", 1))
        lv.border = info.get("extratiles", [0, 0, 0, 0])
        cams = self._line("cameras", lines[6], parse_lingo)
        lv.cameras = [(float(c[0]), float(c[1])) for c in cams.get("cameras", [])] or [(0.0, 0.0)]
        quads = cams.get("quads") or []
        lv.camera_quads = [quads[i] if i < len(quads) else [[0, 0]] * 4 for i in range(len(lv.cameras))]
        water = self._line("water", lines[7], parse_lingo) if len(lines) > 7 and lines[7].startswith("[") else {}
        lv.water = int(water.get("waterlevel", -1))
        lv.water_in_front = bool(water.get("waterinfront", 1))
        props = self._line("props", lines[8], parse_lingo) if len(lines) > 8 and lines[8].startswith("[") else {}
        # each is [depth, name, place in the list, corners, everything else]
        lv.props = [[*p[:4], {**p[4].get("settings", {}), **p[4]} if len(p) > 4 and isinstance(p[4], dict) else {}]
                    for p in (props.get("props") or [] if isinstance(props, dict) else [])]

        lv.light_image = self._read_light(png_path, w, h)
        return lv

    @staticmethod
    def _parse_geo(text):
        try:
            data = json.loads(text)
        except ValueError:
            data = parse_lingo(text)
        w, h = len(data), len(data[0])
        geo = np.zeros((w, h, 3), np.uint8)
        objects = np.zeros((w, h, 3), np.uint32)
        for x, col in enumerate(data):
            for y, cell in enumerate(col):
                for l in range(3):
                    g, objs = cell[l][0], cell[l][1]
                    if g:
                        geo[x, y, l] = g
                    if objs:
                        bits = 0
                        for o in objs:
                            bits |= 1 << int(o)
                        objects[x, y, l] = bits
        return geo, objects

    @staticmethod
    def _parse_tiles(text):
        m = DEFAULT_MATERIAL.search(text)
        return CELL.findall(text), (m.group(1) if m else "Concrete")

    @staticmethod
    def _parse_effects(text):
        out = []
        for e in (parse_lingo(text) or {}).get("effects", []):
            options = {o[0]: o[2] for o in e.get("options", []) if isinstance(o, list) and len(o) > 2}
            out.append({"name": e.get("nm", ""), "matrix": np.array(e["mtrx"], np.float32), "options": options,
                        "repeats": float(e.get("repeats", 0)), "open": float(e.get("affectopenareas", 0))})
        return out

    @staticmethod
    def _read_light(path, w, h):
        """White = lit. Has a 150 pixel margin on every side."""
        from PIL import Image
        shape = (h * 20 + 300, w * 20 + 300)
        try:
            with Image.open(path) as im:
                a = np.array(im.convert("L"))
        except Exception:
            return np.ones(shape, np.uint8)
        out = np.zeros(shape, np.uint8)
        hh, ww = min(shape[0], a.shape[0]), min(shape[1], a.shape[1])
        out[:hh, :ww] = a[:hh, :ww] > 128
        return out


def read_tiles(path):
    """Read a tile list into [category, its tiles], in the order they are in."""
    out = [("", [])]
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f.read().replace("\r", "\n").split("\n"):
            line = line.strip()
            try:
                if line.startswith("-["):
                    out.append((parse_lingo(line[1:])[0], []))
                elif line.startswith("["):
                    t = parse_lingo(line)
                    if "nm" in t and "sz" in t:
                        out[-1][1].append(t)
            except Exception:
                pass
    return out


def read_init(path):
    """Read a Graphics/Props/Materials Init.txt into {name: dict}."""
    out = {}
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.strip()
            if line.startswith("["):
                try:
                    d = parse_lingo(line)
                    out[d["nm"]] = d
                except Exception:
                    pass        # one broken entry should not lose the rest
    return out
