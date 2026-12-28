"""Links between rooms (world_<region>.txt): which exit of a room leads to which other room.

A room's line lists where each exit goes, in order. The game numbers exits by where the pipe ends: from the top of the
room down, then left to right. Every exit has to be listed, with DISCONNECTED for closed ones.
"""
import glob
import os
import re

import numpy as np

from roomsettings import mods_folder

CLOSED = "DISCONNECTED"
NEAR = 8        # tiles a pipe may have moved and still count as the same one
AIR, SOLID, SLOPE, WALL, POLE, PIPE = range(6)      # what file_map tells apart


class Exit:
    """One exit of a room, in tiles of the finished room, counted from its top left corner."""

    def __init__(self, end, mouth, size):
        self.end, self.mouth, self.size = end, mouth, size      # mouth: where it opens into the room, or None

    @property
    def spot(self):
        return self.mouth or self.end

    def side(self):
        """Roughly where it is, in words."""
        (x, y), (w, h) = self.spot, self.size
        across = "left" if x < w / 3 else "right" if x >= w * 2 / 3 else ""
        down = "top" if y < h / 3 else "bottom" if y >= h * 2 / 3 else ""
        return " ".join(p for p in (down, across) if p) or "middle"


def level_exits(lv, follow):
    """Exits of a room that is open in Rained. follow(lv, x, y) traces a pipe: (kind, end)."""
    left, top, right, bottom = lv.border
    size = lv.size[0] - left - right, lv.size[1] - top - bottom
    mouths = {}
    for x, y in zip(*(lv.geo[..., 0] == 7).nonzero()):
        kind, end = follow(lv, int(x), int(y))
        if kind == "exit":
            mouths.setdefault(end, (int(x) - left, int(y) - top))
    found = []
    for x, y in zip(*(lv.objects[..., 0] & 64).nonzero()):
        end = int(x) - left, int(y) - top
        if 0 <= end[0] < size[0] and 0 <= end[1] < size[1]:       # the border isn't part of the finished room
            found.append(Exit(end, mouths.get((int(x), int(y))), size))
    return sorted(found, key=lambda e: (e.end[1], e.end[0]))


def level_map(lv):
    """The same as file_map, for a room that is open in Rained."""
    left, top, right, bottom = lv.border
    part = slice(left, lv.size[0] - right), slice(top, lv.size[1] - bottom)
    geo, things = lv.geo[part][..., 0], lv.objects[part][..., 0]
    out = np.where(lv.geo[part][..., 1] == 1, WALL, AIR).astype(np.uint8)
    out[(things & (1 << 1 | 1 << 2)) != 0] = POLE
    out[(geo >= 2) & (geo <= 6)] = SLOPE
    out[geo == 1] = SOLID
    out[(geo == 7) | ((things & (1 << 5 | 1 << 6)) != 0)] = PIPE
    return out.T


def _file_tiles(path):
    """{(x, y): [terrain, extras...]} and the size of a finished room file, or None if it isn't one."""
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            lines = f.read().replace("\r", "").split("\n")
        w, h = map(int, lines[1].split("|")[0].split("*"))
        return {(i // h, i % h): t.split(",") for i, t in enumerate(lines[11].split("|")[:w * h])}, (w, h)
    except (OSError, ValueError, IndexError):
        return None


def file_map(path):
    """What is where in a finished room file, as an array of rows, or None if it isn't one."""
    found = _file_tiles(path)
    if not found:
        return None
    tiles, (w, h) = found
    out = np.full((h, w), SOLID, np.uint8)
    for (x, y), (terrain, *extras) in tiles.items():
        out[y, x] = PIPE if terrain == "4" or "3" in extras or "4" in extras else SOLID if terrain == "1" else \
            SLOPE if terrain in "23" else POLE if "1" in extras or "2" in extras else WALL if "6" in extras else AIR
    return out


def file_exits(path):
    """Exits of a finished room file, or None if it isn't one."""
    found = _file_tiles(path)
    if not found:
        return None
    tiles, (w, h) = found
    ends = sorted((p for p, t in tiles.items() if "4" in t[1:]), key=lambda p: (p[1], p[0]))
    return [Exit(end, _mouth(tiles, end), (w, h)) for end in ends]


def _mouth(tiles, end):
    """Follow a pipe back from where it ends to where it opens into the room."""
    here, step, seen = end, None, {end}
    while tiles[here][0] != "4":
        ways = [(d, p) for d in ((-1, 0), (0, -1), (1, 0), (0, 1)) if (p := (here[0] + d[0], here[1] + d[1])) in tiles
                and p not in seen and (tiles[p][0] == "4" or "3" in tiles[p][1:])]
        if not ways:
            return None
        step, here = next((w for w in ways if w[0] == step), ways[0])       # straight on if it can
        seen.add(here)
    return here


def parse(text):
    """{room: [where each exit goes]} from the ROOMS part of a world file."""
    found, inside = {}, False
    for line in text.lstrip("\ufeff").splitlines():
        line = line.strip()
        if line in ("ROOMS", "END ROOMS"):
            inside = line == "ROOMS"
        elif inside and " : " in line + " ":
            parts = (line + " ").split(" : ")
            found[parts[0].strip().upper()] = [e.strip().upper() for e in parts[1].split(",") if e.strip()]
    return found


def read(path):
    try:
        with open(path, encoding="utf-8-sig", errors="surrogateescape", newline="") as f:
            return f.read()
    except OSError:
        return ""


def merged(old, new):
    """What the game makes of one of its own rooms' lines (old) when a mod has a line for it too (new)."""
    old, out, i, j = list(old), [], 0, 0
    while j < len(new) or i < len(old):
        if j >= len(new):
            if old[i] != CLOSED and old[i] not in out:
                out.append(old[i])
            i += 1
        elif i >= len(old):
            if new[j] != CLOSED and new[j] not in out:
                out.append(new[j])
            j += 1
        elif old[i] == new[j] and old[i] not in out:
            out.append(old[i])
            i, j = i + 1, j + 1
        elif old[i] == CLOSED and new[j] in old:
            out.append(old[i])
            i += 1
        elif new[j] != CLOSED and new[j] in old and new[j] not in out:
            out.append(new[j])
            j += 1
        else:
            if new[j] == CLOSED or new[j] not in out:
                if CLOSED in out:
                    out[out.index(CLOSED)] = new[j]
                elif CLOSED in old[i:]:
                    k = old.index(CLOSED, i)
                    old[k] = new[j]
                    if k == i:
                        out.append(new[j])
                else:
                    out.append(new[j])
            i, j = i + 1, j + 1
    return out


def changed_text(text, lines):
    """The world file with these rooms' lines set ({room: [exits] or None to remove}). The rest stays as it was."""
    newline = "\r\n" if "\r\n" in text or "\n" not in text else "\n"
    if not re.search(r"^\s*ROOMS\s*$", text, re.M):
        if text.strip():
            raise ValueError("The world file has no ROOMS section.")
        text = newline.join(["[MERGE]", "ROOMS", "END ROOMS", "[ENDMERGE]", ""])
    out, inside, left = [], False, dict(lines)
    for line in text.splitlines(keepends=True):
        bare = line.strip()
        if bare == "ROOMS":
            inside = True
        elif bare == "END ROOMS" and inside:
            inside = False
            out += [f"{name} : {', '.join(exits)}{newline}" for name, exits in left.items() if exits is not None]
            left = {}
        elif inside and " : " in line:
            parts = line.rstrip("\r\n").split(" : ")
            name = parts[0].strip().upper()
            if name in lines:
                left.pop(name, None)
                if lines[name] is None:
                    continue
                if parse("ROOMS\n" + line)[name] != lines[name]:
                    parts[1] = ", ".join(lines[name])
                    line = " : ".join(parts) + line[len(line.rstrip("\r\n")):]
        out.append(line)
    if left:
        raise ValueError("The ROOMS section of the world file has no end.")
    return "".join(out)


class Link:
    """A link the shown room has: the pipe it uses, and the room and exit at the other end."""

    def __init__(self, room, number, spot, index):
        self.room, self.number, self.spot, self.index = room, number, spot, index


class RoomLinks:
    """The links of one region in one mod, plus changes that haven't been saved."""

    def __init__(self, game_dir, mod, region):
        self.game_dir, self.region = game_dir, region.lower()
        self.mod = os.path.join(mods_folder(game_dir), mod)
        self.game = os.path.dirname(mods_folder(game_dir))
        name = f"world_{self.region}.txt"
        whole = os.path.join(self.mod, "world", self.region, name)
        extra = os.path.join(self.mod, "modify", "world", self.region, name)
        self.path = whole if os.path.isfile(whole) and not os.path.isfile(extra) else extra
        self.map_path = os.path.join(self.mod, "modify", "world", self.region, f"map_{self.region}.txt")
        self.base = {} if self.path == whole else parse(read(os.path.join(self.game, "world", self.region, name)))
        self.counts, self.maps = {}, {}
        self.seen = {}          # {room: (exits, map)} for rooms that have been open in Rained, which may be newer
        self.reload()

    def _stamp(self):
        try:
            s = os.stat(self.path)
            return s.st_mtime_ns, s.st_size
        except OSError:
            return None

    def reload(self):
        """Read the file again and drop unsaved changes."""
        self.stamp = self._stamp()
        self.saved = parse(read(self.path))
        self.links = {n: list(e) for n, e in {**self.base, **self.saved}.items()}
        self.start = {n: list(e) for n, e in self.links.items()}
        self.fitted, self.touched, self.lost = {}, False, {}
        self.find_rooms()

    def find_rooms(self):
        """Look at which rooms the mod has, and give new ones an empty line."""
        folder = os.path.join(self.mod, "world", self.region + "-rooms")
        self.mine = sorted(n.upper() for f in glob.glob(os.path.join(glob.escape(folder), "*.txt"))
                           if "_settings" not in (n := os.path.splitext(os.path.basename(f))[0]).lower())
        for n in self.mine:
            now = self.links.get(n)
            if n not in self.saved and n not in self.fitted and (now is None or not any(e != CLOSED for e in now)):
                self.links[n] = [CLOSED] * len(self.exits_in_file(n) or [])
                self.start[n] = list(self.links[n])

    def changed_outside(self):
        return self._stamp() != self.stamp

    def refresh(self):
        """Reload if something else changed the file. Unsaved changes are kept. Returns True if it was reloaded."""
        if self.touched or not self.changed_outside():
            self.find_rooms()
            return False
        self.reload()
        return True

    def _from_file(self, name, cache, look):
        """look(path) for the copy of a room the game would load, or None. Remembered until the file changes."""
        name = name.lower()
        paths = [os.path.join(self.mod, "world", self.region + "-rooms", name + ".txt"),
                 os.path.join(self.game, "world", self.region + "-rooms", name + ".txt")]
        if name.startswith("gate"):
            paths += [os.path.join(p, "world", "gates", name + ".txt") for p in (self.mod, self.game)]
        path = next((p for p in paths if os.path.isfile(p)), None)
        if not path:
            return None
        stamp = os.stat(path).st_mtime_ns
        if cache.get(name, (None,))[0] != (path, stamp):
            cache[name] = (path, stamp), look(path)
        return cache[name][1]

    def exits_in_file(self, name):
        return self._from_file(name, self.counts, file_exits)

    def saw(self, name, exits, tiles):
        """Remember a room as it is in Rained."""
        self.seen[name.upper()] = exits, tiles

    def layout(self, name):
        """(exits, map) of another room, matching the exits its links are for, or None if neither copy does."""
        n = len(self.links.get(name, []))
        if name in self.seen and len(self.seen[name][0]) == n:
            return self.seen[name]
        exits = self.exits_in_file(name)
        return (exits, self._from_file(name, self.maps, file_map)) if exits is not None and len(exits) == n else None

    def picture(self, name):
        """(exits, map, do they match its links) of any room of the region, or None if it has no file."""
        found = self.layout(name)
        if found:
            return *found, True
        exits = self.exits_in_file(name)
        return None if exits is None else (exits, self._from_file(name, self.maps, file_map), False)

    def _mouths(self, name, height):
        """{other room: where the pipe to it opens} for a room, as noted on the in-game map."""
        try:
            if os.path.getmtime(self.map_path) < os.path.getmtime(self.path):
                return {}               # the links have changed since the map was made
        except OSError:
            return {}
        found = {}
        for line in read(self.map_path).splitlines():
            p = line[12:].split(",") if line.startswith("Connection: ") else []
            if len(p) == 8 and name in (p[0].upper(), p[1].upper()):
                first = p[0].upper() == name
                x, y = (p[2], p[3]) if first else (p[4], p[5])
                found[p[1 if first else 0].upper()] = int(x), height - 1 - int(y)
        return found

    # ---- the room being shown ----------------------------------------------------------------------------------------

    def fit(self, name, exits):
        """Line the room's links up with the exits it has now, which may have been added, moved or removed."""
        name = name.upper()
        if name not in self.fitted:
            mouths = self._mouths(name, exits[0].size[1]) if exits else {}
            self.fitted[name] = [Link(o, self.links[o].index(name) if name in self.links.get(o, []) else None,
                                      mouths.get(o), i)
                                 for i, o in enumerate(self.links.get(name, [])) if o != CLOSED]
        links, slots = list(self.fitted[name]), [None] * len(exits)

        def give(link, i):
            slots[i], link.spot, link.index = link, exits[i].spot, i
            links.remove(link)

        for link in list(links):                            # pipes that haven't moved
            i = next((i for i, e in enumerate(exits) if slots[i] is None and link.spot == e.spot), None)
            if i is not None:
                give(link, i)
        pairs = sorted(((abs(l.spot[0] - e.spot[0]) + abs(l.spot[1] - e.spot[1]), n, i)
                        for n, l in enumerate(links) if l.spot for i, e in enumerate(exits)))
        moved = list(links)
        for distance, n, i in pairs:                        # pipes that moved a little
            if distance <= NEAR and slots[i] is None and moved[n] in links:
                give(moved[n], i)
        for link in list(links):                            # nothing known but the order
            if link.spot is None and link.index < len(exits) and slots[link.index] is None:
                give(link, link.index)
        self.links[name] = [l.room if l else CLOSED for l in slots]
        self.lost[name] = [l.room for l in links]
        for link in self.fitted[name]:                      # keep the other end in step
            theirs = self.links.get(link.room)
            if theirs and link.number is not None and link.number < len(theirs):
                if link in links and theirs[link.number] == name:
                    theirs[link.number] = CLOSED
                elif link not in links and theirs[link.number] == CLOSED:
                    theirs[link.number] = name

    def choices(self, name, index):
        """[(room, exit number)] an exit could lead to: free ones in this mod's rooms, then in the game's own."""
        name, now = name.upper(), self.links[name.upper()][index]
        found = []
        used = set(self.links[name]) - {CLOSED, now}        # two pipes between the same rooms would confuse the game
        for other in self.mine + [n for n in self.links if n not in self.mine]:
            theirs = self.links.get(other, [])
            if other == name or other in used or other.startswith("GATE") or not (CLOSED in theirs or other == now):
                continue
            if other not in self.fitted and not self.layout(other):
                continue                                    # its line doesn't match the room, so the numbers mean nothing
            for i, e in enumerate(theirs):
                if e == CLOSED and other in self.base:
                    want = theirs[:i] + [name] + theirs[i + 1:]
                    if merged(self.base[other], want) != want:
                        continue
                if e == CLOSED or (other == now and e == name):
                    found.append((other, i))
        return found

    def target(self, name, index):
        """(room, exit number or None) an exit leads to, or None if it's closed."""
        other = self.links[name.upper()][index]
        if other == CLOSED:
            return None
        theirs = self.links.get(other, [])
        return other, theirs.index(name.upper()) if name.upper() in theirs else None

    def set(self, name, index, target, exits):
        """Lead an exit to (room, exit number), or close it with None. Both rooms change together."""
        name = name.upper()
        links = self.fitted[name]
        for link in [l for l in links if l.index == index and self.links[name][index] == l.room] + \
                [l for l in links if target and l.room == target[0]]:
            theirs = self.links.get(link.room, [])
            if name in theirs:
                theirs[theirs.index(name)] = CLOSED
            if link in links:
                links.remove(link)
        if target:
            links.append(Link(target[0], target[1], exits[index].spot, index))
            self.links[target[0]][target[1]] = name
            self.fitted.pop(target[0], None)                # its own list is worked out again when it's shown
        self.touched = True
        self.fit(name, exits)

    # ---- saving ------------------------------------------------------------------------------------------------------

    def changes(self):
        """{room: exits, or None to drop the line} that differ from the file."""
        found = {}
        for name, exits in self.links.items():
            if name in self.base and exits == self.base[name]:
                if name in self.saved and self.saved[name] != exits:
                    found[name] = None                      # back to the game's own line
            elif exits != self.saved.get(name, self.start.get(name)) or \
                    (name not in self.saved and name not in self.base and any(e != CLOSED for e in exits)):
                found[name] = exits
        return found

    def problems(self, name=None):
        """What would go wrong in the game, in plain words. name: the room being shown, whose exits are known."""
        found, name = [], (name or "").upper()
        for room in dict.fromkeys([name] * (name in self.links) + self.mine):
            exits, ready = self.links.get(room, []), self.exits_in_file(room)
            if room == name:
                for other in self.lost.get(room, []):
                    found.append(f"The pipe to {other} is gone, so that link will be closed.")
            if ready is None:
                found.append(f"{room} isn't in your mod yet. Open it in Rained and click Send to mod.")
            elif any(e != CLOSED for e in exits) and len(ready) != len(exits):
                found.append(f"The copy of {room} in your mod has {count(len(ready))}, but this links "
                             f"{count(len(exits))}. " + ("Click Send to mod before you play."
                                                         if room in self.fitted else "Open it in Rained to fix that."))
            for other in exits:
                if other != CLOSED and room not in self.links.get(other, []):
                    found.append(f"{room} leads to {other}, but {other} doesn't lead back.")
        return found

    def save(self):
        """Write the changes. Returns the rooms whose lines changed."""
        changes = self.changes()
        for name, exits in changes.items():
            if exits and name in self.base and merged(self.base[name], exits) != exits:
                raise ValueError(f"The game would mix up the exits of {name}, so this link can't be made.")
        if changes:
            text = changed_text(read(self.path), changes)
            os.makedirs(os.path.dirname(self.path), exist_ok=True)
            temp = self.path + ".tmp"
            try:
                with open(temp, "w", encoding="utf-8", errors="surrogateescape", newline="") as f:
                    f.write(text)
                os.replace(temp, self.path)
            finally:
                if os.path.exists(temp):
                    os.remove(temp)
        self.reload()
        return list(changes)

    def map_script(self):
        """The mod's own script that puts its rooms on the in-game map, or None."""
        path = os.path.join(self.mod, "make_map.py")
        return path if "Adds this mod's rooms to the in-game map" in read(path)[:200] else None


def count(n):
    return "1 exit" if n == 1 else f"{n} exits"
