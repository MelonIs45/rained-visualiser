"""A room's game settings (<room>_settings.txt): where the file is, what applies, and saving changes to it."""
import glob
import os
import re
import time

from roomitems import SPOT, Effect, Sound, join, merge, split

# mods that come with the game; their rooms are never offered
BUILT_IN = {"devtools", "expedition", "jollycoop", "moreslugcats", "rwremix", "versioning", "watcher"}
ROOM_FOLDERS = ("world/*-rooms", "world/gates", "world/gates/gate_shelters", "levels")

# what the game uses when neither the room nor its region says otherwise
DEFAULTS = {
    "DangerType": "Rain", "CeilingDrips": 0.5, "RainIntensity": 1.0, "RumbleIntensity": 1.0,
    "Palette": 0, "EffectColorA": 0, "EffectColorB": 0, "Clouds": 0.0, "Grime": 0.5,
    "BkgDroneVolume": 0.3, "BkgDroneNoThreatVolume": 1.0,
    "WaveSpeed": 0.75, "WaveLength": 0.5, "WaveAmplitude": 0.0, "SecondWaveLength": 1 / 6, "SecondWaveAmplitude": 0.0,
    "WaterReflectionAlpha": 1.0, "RandomItemDensity": 0.5, "RandomItemSpearChance": 0.2,
    "TerrainLight": 0.5, "TerrainStainAmount": 0.0, "TerrainStainBrightness": 0.5, "TerrainStainHeight": 0.0,
    "TerrainWaves": 0.0, "TerrainEdgeRadius": 60.0, "TerrainGooHeight": 1.0, "TerrainGrain": 0.35,
    "TerrainDepth": -5.0, "TerrainSkyFade": 0.0, "TerrainPalette": "NO PALETTE"}
# screen-wide adjustments, which live inside the packed Effects line
SCREEN_EFFECTS = ("Darkness", "Brightness", "Contrast", "Desaturation", "Hue")
PACKED = ("Effects", "PlacedObjects", "AmbientSounds", "Triggers")
WORDS = {"PlacedObjects": "objects", "AmbientSounds": "sounds", "Effects": "effects"}   # what to call them to the user
# what stays with the room when it is saved as a template
ROOM_ONLY = ("Template", "PlacedObjects", "Triggers", "FadePalette", "TerrainFadePalette", "RoomSpecificScriptActive",
             "WetTerrain")


def mods_folder(game_dir):
    return os.path.join(game_dir, "RainWorld_Data", "StreamingAssets", "mods")


def find_game():
    """The Rain World folder, from Steam's list of libraries, or None."""
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam") as key:
            steam = winreg.QueryValueEx(key, "SteamPath")[0]
        with open(os.path.join(steam, "steamapps", "libraryfolders.vdf"), encoding="utf-8") as f:
            libraries = [p.replace("\\\\", "\\") for p in re.findall(r'"path"\s+"([^"]+)"', f.read())]
    except (ImportError, OSError):
        return None
    for library in [steam] + libraries:
        game = os.path.normpath(os.path.join(library, "steamapps", "common", "Rain World"))
        if os.path.isdir(mods_folder(game)):
            return game
    return None


def find_settings(game_dir, room):
    """Paths of the settings files for a room, one per mod that has the room. They may not exist yet."""
    if not game_dir or not room:
        return []
    found, name = [], glob.escape(room)
    for mod in sorted(glob.glob(os.path.join(glob.escape(mods_folder(game_dir)), "*"))):
        if os.path.basename(mod).lower() in BUILT_IN:
            continue
        for folder in ROOM_FOLDERS:
            for sub in ("", "newest"):
                for f in glob.glob(os.path.join(glob.escape(mod), sub, folder, name + ".txt")) + \
                        glob.glob(os.path.join(glob.escape(mod), sub, folder, name + "_settings.txt")):
                    path = os.path.join(os.path.dirname(f), room + "_settings.txt")
                    if path not in found:
                        found.append(path)
    return [os.path.normpath(p) for p in found]


def mod_name(game_dir, path):
    return os.path.relpath(path, mods_folder(game_dir)).split(os.sep)[0]


def find_asset(game_dir, *parts, first=None):
    """A file the game would load, looking in one mod first, then the others, then the game itself."""
    if not game_dir:
        return None
    base = os.path.dirname(mods_folder(game_dir))
    mods = sorted(glob.glob(os.path.join(glob.escape(mods_folder(game_dir)), "*")))
    if first:
        mods.sort(key=lambda m: os.path.basename(m) != first)
    # the game's own copy wins over mods made for other regions, unless it's the room's own mod
    order = [m for m in mods if first and os.path.basename(m) == first] + [base] + mods
    for folder in order:
        path = os.path.join(folder, *parts)
        if os.path.isfile(path):
            return path
    return None


def parse(data):
    """{name: value} for each "Name: value" line, read the way the game does."""
    values = {}
    for line in data.decode("utf-8", "surrogateescape").lstrip("\ufeff").splitlines():
        parts = line.split(": ")
        if len(parts) == 2:
            values[parts[0]] = parts[1]
    return values


def read(path):
    try:
        with open(path, "rb") as f:
            return parse(f.read())
    except (OSError, TypeError):
        return {}


def effect_amount(line, name):
    for item in (line or "").split(","):
        parts = item.strip().split("-")
        if parts[0] == name and len(parts) > 1:
            try:
                return float(parts[1])
            except ValueError:
                return None
    return None


def change_effect(line, name, amount):
    """The Effects line with one amount changed, added, or removed (None). Everything else stays as it was."""
    items, done = [i for i in (line or "").split(", ") if i.strip()], False
    for i, item in enumerate(items):
        parts = item.split("-", 2)
        if parts[0].strip() == name:
            items[i] = None if amount is None else "-".join([parts[0], number(amount)] + parts[2:])
            done = True
    if not done and amount is not None:
        items.append(f"{name}-{number(amount)}-20-20")
    items = [i for i in items if i is not None]
    return "".join(i + ", " for i in items) or None


def number(value):
    return f"{round(value, 4):.4f}".rstrip("0").rstrip(".") if isinstance(value, float) else str(value)


def write(path, changes, start=None):
    """Change only the given lines ({name: text, or None to remove}); the rest of the file stays exactly as it was.

    A file that doesn't exist yet begins as a copy of `start`.
    """
    old = b""
    for source in (path, start):
        try:
            with open(source, "rb") as f:
                old = f.read()
            break
        except (FileNotFoundError, TypeError):
            pass
    newline = b"\r\n" if b"\r\n" in old or b"\n" not in old else b"\n"
    lines = old.splitlines(keepends=True)
    for name, value in changes.items():
        key = name.encode() + b": "
        found = [i for i, line in enumerate(lines) if line.lstrip(b"\xef\xbb\xbf").startswith(key)]
        if value is None:
            lines = [line for i, line in enumerate(lines) if i not in found]
            continue
        text = key + value.encode("utf-8", "surrogateescape")
        if found:
            for i in found:
                line = lines[i]
                lines[i] = text + line[len(line.rstrip(b"\r\n")):]
        else:
            if lines and not lines[-1].endswith((b"\n", b"\r")):
                lines[-1] += newline
            lines.append(text + (newline if lines else b""))
    new = b"".join(lines)
    if new == old and os.path.exists(path):
        return
    # write a new file first, so the settings can't be lost halfway
    temp = path + ".tmp"
    try:
        with open(temp, "wb") as f:
            f.write(new)
        os.replace(temp, path)
    finally:
        if os.path.exists(temp):
            os.remove(temp)


def slugcat_versions(path):
    """Settings files for single slugcats, which the game uses instead of the normal file."""
    return glob.glob(glob.escape(path[:-4]) + "-*.txt")


class RoomSettings:
    """The settings that apply to one room, plus changes that haven't been saved.

    With a timeline, these are the settings one slugcat uses instead, from a file of its own.
    """

    def __init__(self, game_dir, room, palette=None, timeline=None):
        self.game_dir, self.room, self.start_palette, self.timeline = game_dir, room, palette, timeline
        self.edits = {}             # name -> new value, or None to go back to the region's default
        self.base = {}              # for the packed lines in edits: what the file said when they were changed
        self.undo, self.redo = [], []
        self.step, self.step_time = None, 0
        self.main = self.path = None
        self.chosen = False         # the user has picked between several mods
        self.stamp = None
        self.reload()

    def choose(self, file):
        """Use the copy of the room in another mod."""
        self.main, self.chosen = file, True
        self.reload()

    def reload(self):
        """Look at the files again. Unsaved changes are kept."""
        self.files = find_settings(self.game_dir, self.room)
        if self.main not in self.files:
            self.main, self.chosen = (self.files[0] if self.files else None), False
        self.path = self.main
        if self.timeline and self.main:
            self.path = f"{self.main[:-4]}-{self.timeline}.txt"
        self.file = read(self._source())
        mod = mod_name(self.game_dir, self.main) if self.main else None
        region = self.room.split("_")[0].lower()
        in_region = "_" in self.room and not (
            self.main and os.path.basename(os.path.dirname(self.main)).lower() == "levels")
        names = read(find_asset(self.game_dir, "world", region, "properties.txt", first=mod)) \
            .get("Room Setting Templates", "") if in_region else ""
        self.templates, self.template_files = {}, {}
        for name in names.split(","):
            if name.strip():
                full = f"{region}_settingstemplate_{name.strip().lower()}"
                self.template_files[full] = find_asset(self.game_dir, "world", region, full + ".txt", first=mod)
                self.templates[full] = read(self.template_files[full])
        self._tidy()

    def _source(self):
        """The file the game would read: a slugcat without a file of its own uses the normal one."""
        return self.path if self.path and os.path.exists(self.path) else self.main

    def _tidy(self):
        """Bring the unsaved changes in line with the file, and drop those that have since been made there."""
        for name in list(self.edits):
            if name in PACKED and self.file.get(name) != self.base.get(name):
                self.edits[name] = merge(self.base.get(name), self.edits[name], self.file.get(name))
                self.base[name] = self.file.get(name)
            self._put(name, self.edits[name])

    def refresh(self):
        """Reload if the file was changed by something else. Returns True if it was."""
        source = self._source()
        try:
            s = os.stat(source) if source else None
        except OSError:
            s = None
        stamp = (source, s and (s.st_mtime_ns, s.st_size))
        if stamp == self.stamp and self.path:
            return False
        before = (self.file, self.path)
        self.reload()
        self.stamp = stamp
        return (self.file, self.path) != before

    # ---- values ----------------------------------------------------------------------------------------------------

    def _convert(self, name, text):
        if text is None:
            return None
        default = DEFAULTS.get(name)
        try:
            if isinstance(default, int):
                return int(float(text))
            if isinstance(default, float):
                return float(text)
        except ValueError:
            return None
        return text

    def _in(self, values, name):
        if name in SCREEN_EFFECTS:
            return effect_amount(values.get("Effects"), name)
        return self._convert(name, values.get(name))

    def is_changed(self, name):
        """Whether a setting has an unsaved change."""
        if name in SCREEN_EFFECTS:
            return "Effects" in self.edits and self.own(name) != self.saved(name)
        return name in self.edits

    def saved(self, name):
        """What the room's own file says, or None."""
        return self._in(self.file, name)

    def own(self, name):
        """What the room itself sets, counting unsaved changes, or None."""
        if name in SCREEN_EFFECTS:
            return effect_amount(self.own("Effects"), name)
        return self.edits[name] if name in self.edits else self.saved(name)

    def template(self):
        """Name of the region template this room builds on, or None."""
        name = self.own("Template")
        if name is None:
            return next(iter(self.templates), None)
        return name.lower() if name.lower() in self.templates else None

    def inherited(self, name):
        value = self._in(self.templates.get(self.template(), {}), name)
        if value is None and name == "Palette" and self.start_palette is not None and not self.files:
            return self.start_palette
        return DEFAULTS.get(name, 0.0 if name in SCREEN_EFFECTS else None) if value is None else value

    def get(self, name):
        value = self.own(name)
        return self.inherited(name) if value is None else value

    def fade(self):
        """(palette, [amount per camera]) or None."""
        fade = self.terrain_fade("FadePalette")
        try:
            return int(fade[0]), fade[1]
        except (TypeError, ValueError):
            return None

    def terrain_fade(self, name="TerrainFadePalette"):
        """(name of the palette, [amount per camera]) or None."""
        try:
            parts = [p.strip() for p in self.own(name).split(",")]
            return parts[0], [float(p) for p in parts[1:] if p]
        except (AttributeError, ValueError):
            return None

    # ---- effects, objects and sounds ---------------------------------------------------------------------------------

    def items(self, name):
        """The room's own items in a packed line, as text."""
        return split(self.own(name))

    def set_items(self, name, items, step=None):
        self.set(name, join(items), step)

    def effects(self):
        """[(effect, where it comes from)]: "own", "override" (the region's is replaced) or "region"."""
        theirs = {}
        for text in split(self.templates.get(self.template(), {}).get("Effects")):
            effect = Effect(text)
            theirs.setdefault(effect.name, effect)
        own = [Effect(text) for text in self.items("Effects")]
        names = {e.name for e in own}
        return [(e, "override" if e.name in theirs else "own") for e in own] + \
            [(e, "region") for name, e in theirs.items() if name not in names]

    def sounds(self):
        """[(sound, where it comes from)], like effects(). Sounds from one spot always belong to the room itself."""
        theirs = {}
        for text in split(self.templates.get(self.template(), {}).get("AmbientSounds")):
            sound = Sound(text)
            theirs.setdefault(sound.key, sound)
        own = [Sound(text) for text in self.items("AmbientSounds")]
        keys = {s.key for s in own}
        return [(s, "override" if s.type != SPOT and s.key in theirs else "own") for s in own] + \
            [(s, "region") for key, s in theirs.items() if key not in keys]

    # ---- changes ---------------------------------------------------------------------------------------------------

    def set(self, name, value, step=None):
        """Change a setting without saving. None goes back to the region's default.

        Changes with the same step that follow each other quickly, such as dragging something, are undone together.
        """
        now = time.monotonic()
        if step is None or step != self.step or now - self.step_time > 2:
            self.undo.append((dict(self.edits), dict(self.base)))
            del self.undo[:-200]
        self.redo.clear()
        self.step, self.step_time = step, now
        self._put(name, value)

    def _put(self, name, value):
        if name in SCREEN_EFFECTS:
            name, value = "Effects", change_effect(self.own("Effects"), name, value)
        saved = self.saved(name)
        same = value == saved or (isinstance(value, float) and isinstance(saved, float) and abs(value - saved) < 5e-5) \
            or name in PACKED and split(value) == split(saved)
        if same:
            self.edits.pop(name, None)
            self.base.pop(name, None)
        else:
            if name in PACKED and name not in self.edits:
                self.base[name] = saved
            self.edits[name] = value

    def step_back(self, forward=False):
        """Undo or redo one change. Returns False if there is none."""
        here, there = (self.redo, self.undo) if forward else (self.undo, self.redo)
        if not here:
            return False
        there.append((self.edits, self.base))
        self.edits, self.base = here.pop()
        self.step = None
        self._tidy()
        return True

    def discard(self):
        """Forget every unsaved change. This can be undone too."""
        self.undo.append((dict(self.edits), dict(self.base)))
        self.redo.clear()
        self.edits, self.base, self.step = {}, {}, None

    def changed_words(self):
        """What the unsaved changes are, for showing to the user."""
        return [WORDS.get(name, name) for name in self.edits]

    def save(self):
        """Write the unsaved changes into self.path."""
        self.reload()
        write(self.path, {name: None if value is None else number(value) for name, value in self.edits.items()}, self.main)
        self.edits, self.base = {}, {}
        self.undo.clear()
        self.redo.clear()
        self.reload()

    # ---- templates -------------------------------------------------------------------------------------------------

    def template_path(self, name):
        """Where a region template belongs in the mod that has the room."""
        folder = os.path.dirname(self.main)
        region = self.room.split("_")[0].lower()
        world = folder
        while os.path.basename(world).lower() != "world" and os.path.dirname(world) != world:
            world = os.path.dirname(world)
        return os.path.join(world, region, name + ".txt")

    def save_template(self, name):
        """Put the room's settings into a region template in the mod, and let the room take them from there.

        Objects, sounds from one spot, fade palettes and the like stay with the room. The room itself isn't saved.
        """
        path, source, now = self.template_path(name), self.template_files.get(name), self.template()
        old = self.templates.get(name, {})
        names = [n for n in list(self.file) + list(self.edits) if n not in ROOM_ONLY]
        if now != name:             # what comes from another template has to come along
            names += [n for n in self.templates.get(now, {}) if n in DEFAULTS]
        own = {n for n in names if self.own(n) is not None}
        changes = {n: number(self.get(n)) for n in dict.fromkeys(names) if n not in PACKED and self.get(n) is not None}
        mine = [e for e, source_of in self.effects() if source_of != "region" or now != name]
        rest = [t for t in split(old.get("Effects")) if Effect(t).name not in {e.name for e in mine}]
        if mine:
            changes["Effects"] = join([e.text for e in mine] + rest)
        sounds = [x for x, source_of in self.sounds() if source_of != "region" or now != name]
        shared = [x for x in sounds if x.type != SPOT]
        rest = [t for t in split(old.get("AmbientSounds")) if Sound(t).key not in {x.key for x in shared}]
        if shared:
            changes["AmbientSounds"] = join([x.text for x in shared] + rest)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        write(path, changes, source)
        self.reload()
        self.set("Template", None if name == next(iter(self.templates), None) else name, "template")
        for n in changes.keys() & (own | {"Effects", "AmbientSounds"}):
            left = [x.text for x in sounds if x.type == SPOT] if n == "AmbientSounds" else []
            self.set(n, join(left), "template")
