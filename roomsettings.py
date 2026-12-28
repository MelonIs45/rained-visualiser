"""A room's game settings (<room>_settings.txt): where the file is, what applies, and saving changes to it."""
import glob
import os
import re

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
DANGERS = ["Rain", "Flood", "FloodAndRain", "None", "Thunder", "AerieBlizzard"]
# screen-wide adjustments, which live inside the packed Effects line
SCREEN_EFFECTS = ("Darkness", "Brightness", "Contrast", "Desaturation", "Hue")
PACKED = ("Effects", "PlacedObjects", "AmbientSounds", "Triggers")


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


def write(path, changes):
    """Change only the given lines ({name: text, or None to remove}); the rest of the file stays exactly as it was."""
    try:
        with open(path, "rb") as f:
            old = f.read()
    except FileNotFoundError:
        old = b""
    newline = b"\r\n" if b"\r\n" in old or b"\n" not in old else b"\n"
    lines = old.splitlines(keepends=True)
    for name, value in changes.items():
        if name in SCREEN_EFFECTS:
            continue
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
    """The settings that apply to one room, plus changes that haven't been saved."""

    def __init__(self, game_dir, room, palette=None):
        self.game_dir, self.room, self.start_palette = game_dir, room, palette
        self.edits = {}             # name -> new value, or None to go back to the region's default
        self.path = None
        self.chosen = False         # the user has picked between several mods
        self.stamp = None
        self.reload()

    def reload(self):
        """Look at the files again. Unsaved changes are kept."""
        self.files = find_settings(self.game_dir, self.room)
        if self.path not in self.files:
            self.path, self.chosen = (self.files[0] if self.files else None), False
        self.file = read(self.path)
        mod = mod_name(self.game_dir, self.path) if self.path else None
        region = self.room.split("_")[0].lower()
        in_region = "_" in self.room and not (
            self.path and os.path.basename(os.path.dirname(self.path)).lower() == "levels")
        names = read(find_asset(self.game_dir, "world", region, "properties.txt", first=mod)) \
            .get("Room Setting Templates", "") if in_region else ""
        self.templates = {}
        for name in names.split(","):
            if name.strip():
                full = f"{region}_settingstemplate_{name.strip().lower()}"
                self.templates[full] = read(find_asset(self.game_dir, "world", region, full + ".txt", first=mod))
        for name in list(self.edits):       # drop changes that have since been made in the file
            self.set(name, self.edits[name])

    def refresh(self):
        """Reload if the file was changed by something else. Returns True if it was."""
        try:
            s = os.stat(self.path) if self.path else None
        except OSError:
            s = None
        stamp = (self.path, s and (s.st_mtime_ns, s.st_size))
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

    def saved(self, name):
        """What the room's own file says, or None."""
        return self._in(self.file, name)

    def own(self, name):
        """What the room itself sets, counting unsaved changes, or None."""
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
        text = self.own("FadePalette")
        try:
            parts = [p.strip() for p in text.split(",")]
            return int(parts[0]), [float(p) for p in parts[1:] if p]
        except (AttributeError, ValueError):
            return None

    # ---- changes ---------------------------------------------------------------------------------------------------

    def set(self, name, value):
        """Change a setting without saving. None goes back to the region's default."""
        saved = self.saved(name)
        same = value == saved or (isinstance(value, float) and isinstance(saved, float) and abs(value - saved) < 5e-5)
        if same:
            self.edits.pop(name, None)
        else:
            self.edits[name] = value

    def save(self):
        """Write the unsaved changes into self.path."""
        now, changes = read(self.path), {}
        effects = now.get("Effects")
        for name, value in self.edits.items():
            if name in SCREEN_EFFECTS:
                effects = change_effect(effects, name, value)
                changes["Effects"] = effects
            else:
                changes[name] = None if value is None else number(value)
        write(self.path, changes)
        self.edits = {}
        self.reload()
