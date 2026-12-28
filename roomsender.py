"""Renders a room with Rained and puts the result in a mod."""
import glob
import os
import shutil
import subprocess
import threading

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


class Sender(threading.Thread):
    """Renders every camera of a level, then copies it to folder as room. done(problem or None, exits)"""

    def __init__(self, rained_dir, data_dir, level, room, cameras, folder, keep, done):
        super().__init__(daemon=True)
        self.rained_dir, self.data_dir, self.level = rained_dir, data_dir, level
        self.room, self.cameras, self.folder, self.keep, self.done = room, cameras, folder, keep, done
        self.process, self.cancelled, self.lock = None, False, threading.Lock()

    def cancel(self):
        with self.lock:
            self.cancelled = True
            if self.process and self.process.poll() is None:
                subprocess.run(["taskkill", "/PID", str(self.process.pid), "/T", "/F"], capture_output=True,
                               creationflags=subprocess.CREATE_NO_WINDOW)

    def run(self):
        exits = None
        try:
            exits, problem = self._send(), None
        except (OSError, ValueError) as e:
            problem = str(e)
        clean(self.data_dir)
        self.done("Cancelled" if self.cancelled and problem else problem, exits)

    def _send(self):
        clean(self.data_dir)
        with self.lock:
            if self.cancelled:
                raise ValueError("Cancelled")
            self.process = subprocess.Popen(
                [os.path.join(self.rained_dir, "Rained.Console.exe"), "--no-autoloads", "--render", self.level],
                cwd=self.rained_dir, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                creationflags=subprocess.CREATE_NO_WINDOW | subprocess.BELOW_NORMAL_PRIORITY_CLASS)
        self.process.wait()
        made = os.path.join(self.data_dir, "Levels", NAME)
        files = {f"{made}_{i}.png": f"{self.room}_{i}.png" for i in range(1, self.cameras + 1)}
        files[made + ".txt"] = self.room + ".txt"           # last, so the game never sees it without its pictures
        exits = file_exits(made + ".txt")
        if self.process.returncode or exits is None or not all(os.path.isfile(f) for f in files):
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
