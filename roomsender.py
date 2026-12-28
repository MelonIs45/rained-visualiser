"""Renders a room with Rained and puts the result in a mod."""
import glob
import hashlib
import json
import os
import shutil
import subprocess
import threading
import time

import numpy as np
from PIL import Image

from level import LevelReader
from progress import TIMES, Progress, render
from roomlinks import file_exits
from roomsettings import BUILT_IN, mods_folder

NAME = "zz_rained_send_tmp"     # the render gets this name first, so the user's own renders aren't replaced


def region_of(room):
    return room.split("_")[0].lower() if "_" in room else ""


def mods_for(game_dir, region):
    """Folders of the mods that have something in a region, or all of the user's mods if none has."""
    mods = [m for m in sorted(glob.glob(os.path.join(glob.escape(mods_folder(game_dir)), "*")))
            if os.path.isdir(m) and os.path.basename(m).lower() not in BUILT_IN]
    there = [m for m in mods if os.path.isdir(os.path.join(m, "world", region + "-rooms"))
             or os.path.isdir(os.path.join(m, "world", region)) or os.path.isdir(os.path.join(m, "modify", "world", region))]
    return there or mods


def region_exists(game_dir, region):
    """Is there a region with this code, in the game or in any mod?"""
    base = os.path.dirname(mods_folder(game_dir))
    return bool(region) and any(os.path.isdir(p) for p in [os.path.join(base, "world", region)] + glob.glob(
        os.path.join(glob.escape(base), "mods", "*", "world", glob.escape(region))))


def clean(data_dir):
    for f in glob.glob(os.path.join(glob.escape(data_dir), "Levels", NAME + "*")):
        try:
            os.remove(f)
        except OSError:
            pass


def fingerprint(path):
    """Tells whether two copies of a level (its .txt, and the light in its .png) are the same."""
    with open(path, "rb") as f:
        found = hashlib.sha1(f.read().replace(b"\r", b"").rstrip())
    try:
        with Image.open(os.path.splitext(path)[0] + ".png") as im:
            found.update(np.packbits(np.array(im.convert("L")) > 128).tobytes())
    except FileNotFoundError:
        pass
    return found.hexdigest()


def saved_at(path):
    """When a level was last saved, as (time of the .txt, time of the .png)."""
    png = os.path.splitext(path)[0] + ".png"
    return os.stat(path).st_mtime_ns, os.stat(png).st_mtime_ns if os.path.isfile(png) else 0


class Project:
    """A level saved in Rained. state: "changed" since it was sent, "same", or "new" (not in a mod)"""

    def __init__(self, name, path, state):
        self.name, self.path, self.state = name, path, state


class Projects:
    """Compares the levels in a folder with the copies in the user's mods."""

    def __init__(self, record):
        self.record, self.levels, self.prints, self.regions = record, {}, {}, {}
        try:
            with open(record, encoding="utf-8") as f:
                self.sent = json.load(f)        # {mod folder|room: [time of the picture, fingerprint]}
        except (OSError, ValueError):
            self.sent = {}

    @staticmethod
    def _key(folder, name):
        return os.path.normcase(os.path.join(folder, name))

    def remember(self, folder, name, mark):
        """Note what was sent just now."""
        self.sent[self._key(folder, name)] = [os.stat(os.path.join(folder, name + "_1.png")).st_mtime_ns, mark]
        with open(self.record, "w", encoding="utf-8") as f:
            json.dump(self.sent, f, indent=1)

    def _is_level(self, entry):
        """Finished rooms are .txt files too, but only levels start with a bracket."""
        stamp = entry.stat().st_mtime_ns
        if self.levels.get(entry.path, (None,))[0] != stamp:
            with open(entry.path, "rb") as f:
                self.levels[entry.path] = stamp, f.read(4).lstrip(b"\xef\xbb\xbf").startswith(b"[")
        return self.levels[entry.path][1]

    def _region(self, game_dir, region):
        """(is there such a region, folders of the user's mods with its rooms), looked up again now and then"""
        now = time.time()
        if now - self.regions.get(region, (0,))[0] > 20:
            mods = [m for m in glob.glob(os.path.join(glob.escape(mods_folder(game_dir)), "*"))
                    if os.path.basename(m).lower() not in BUILT_IN]
            folders = [f for m in mods for sub in ("", "newest")
                       if os.path.isdir(f := os.path.join(m, sub, "world", region + "-rooms"))]
            self.regions[region] = now, region_exists(game_dir, region), folders
        return self.regions[region][1:]

    def _changed(self, path, copies):
        def made(folder):
            try:
                return os.stat(os.path.join(folder, name + "_1.png")).st_mtime_ns
            except OSError:
                return 0
        name = os.path.splitext(os.path.basename(path))[0]
        folder = max(copies, key=made)
        saved, when = saved_at(path), made(folder)
        if max(saved) <= when:
            return False
        sent = self.sent.get(self._key(folder, name))
        if not sent or sent[0] != when:
            return True                         # it wasn't sent from here, so the times are all there is to go by
        if self.prints.get(path, (None,))[0] != saved:
            self.prints[path] = saved, fingerprint(path)
        return self.prints[path][1] != sent[1]

    def look(self, folder, game_dir):
        """The levels in a folder that are, or could be, rooms in a mod."""
        found = []
        try:
            entries = [e for e in os.scandir(folder) if e.name.lower().endswith(".txt") and self._is_level(e)]
        except OSError:
            return found
        for e in entries:
            name = os.path.splitext(e.name)[0]
            known, folders = self._region(game_dir, region_of(name)) if region_of(name) else (False, [])
            copies = [f for f in folders if os.path.isfile(os.path.join(f, name + ".txt"))]
            if copies or known:
                try:
                    state = "new" if not copies else "changed" if self._changed(e.path, copies) else "same"
                except OSError:
                    continue                    # it is being saved right now
                found.append(Project(name, e.path, state))
        return found


class Sender(threading.Thread):
    """Renders every camera of a level, then copies it to folder as room. done(problem or None, exits)
    source: a saved level to copy to level first. cameras can be None then."""

    def __init__(self, rained_dir, data_dir, level, room, cameras, folder, keep, done, source=None,
                 times=TIMES):
        super().__init__(daemon=True)
        self.progress = Progress(times)
        self.source, self.taken, self.mark = source, time.time_ns(), None
        self.rained_dir, self.data_dir, self.level = rained_dir, data_dir, level
        self.room, self.cameras, self.folder, self.keep, self.done = room, cameras, folder, keep, done
        self.process, self.cancelled, self.lock = None, False, threading.Lock()

    def cancel(self):
        with self.lock:
            self.cancelled = True
            if self.process and self.process.poll() is None:
                subprocess.run(["taskkill", "/PID", str(self.process.pid), "/T", "/F"], capture_output=True,
                               creationflags=subprocess.CREATE_NO_WINDOW)

    def _rendering(self, process):
        with self.lock:
            self.process, late = process, self.cancelled
        if late:
            self.cancel()

    def run(self):
        exits = None
        try:
            exits, problem = self._send(), None
        except Exception as e:              # whatever happens, the window has to hear that it is over
            problem = str(e) or type(e).__name__
        clean(self.data_dir)
        self.done("Cancelled" if self.cancelled and problem else problem, exits)

    def _fetch(self):
        """Copy a saved level, unless it is just being saved."""
        for _ in range(20):
            try:
                before = saved_at(self.source)
                self.taken = time.time_ns()
                shutil.copyfile(self.source, self.level)
                png, copy = (os.path.splitext(p)[0] + ".png" for p in (self.source, self.level))
                if os.path.isfile(copy):
                    os.remove(copy)
                if before[1]:
                    shutil.copyfile(png, copy)
                    with Image.open(copy) as im:
                        im.load()
                if before == saved_at(self.source):
                    self.cameras = len(LevelReader().read(self.level, copy).cameras)
                    return
            except (OSError, ValueError, IndexError, SyntaxError):
                pass
            time.sleep(0.25)
        raise ValueError("Couldn't read the saved level.")

    def _send(self):
        clean(self.data_dir)
        if self.source:
            self._fetch()
        self.mark = fingerprint(self.level)
        self.progress.start(self.cameras)
        code = render([os.path.join(self.rained_dir, "Rained.Console.exe"), "--no-autoloads", "--render", self.level],
                      self.rained_dir, self.progress, self._rendering)
        made = os.path.join(self.data_dir, "Levels", NAME)
        files = {f"{made}_{i}.png": f"{self.room}_{i}.png" for i in range(1, self.cameras + 1)}
        files[made + ".txt"] = self.room + ".txt"           # last, so the game never sees it without its pictures
        exits = file_exits(made + ".txt")
        if code or exits is None or not all(os.path.isfile(f) for f in files):
            raise ValueError("Rained couldn't render the room. Try rendering it in Rained itself to see why.")
        with open(made + ".txt", "rb") as f:
            text = f.read()
        with open(made + ".txt", "wb") as f:                # the first line is the room's name
            f.write(self.room.encode() + text[len(text.splitlines()[0]):])
        with self.lock:
            if self.cancelled:
                raise ValueError("Cancelled")
            os.makedirs(self.folder, exist_ok=True)
            self._keep_old()
            ready = []
            try:
                for source, name in files.items():          # copy everything first, then swap it all in
                    target = os.path.join(self.folder, name)
                    ready.append((target + ".tmp", target))
                    shutil.copyfile(source, target + ".tmp")
                    if name.endswith(".png"):       # changes saved while it was rendering are newer than this
                        os.utime(target + ".tmp", ns=(self.taken, self.taken))
                for temp, target in ready:
                    os.replace(temp, target)
            finally:
                for temp, _ in ready:
                    if os.path.exists(temp):
                        os.remove(temp)
        return len(exits)

    def _keep_old(self):
        """Keep the version being replaced, in case the new one was a mistake."""
        name = glob.escape(os.path.join(self.folder, self.room))
        old = glob.glob(name + ".txt") + glob.glob(name + "_[0-9]*.png")
        if old:
            shutil.rmtree(self.keep, ignore_errors=True)
            os.makedirs(self.keep)
            for f in old:
                shutil.copy2(f, self.keep)
