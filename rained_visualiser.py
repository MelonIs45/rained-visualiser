"""Live preview window for Rained: shows roughly what the room you are editing will look like in the game.

    python rained_visualiser.py                 follow whatever is open in Rained
    python rained_visualiser.py path/to/room.txt    show one level file, and refresh when it is saved
"""
import copy
import ctypes
import glob
import json
import math
import os
import queue
import re
import shutil
import subprocess
import sys
import threading
import time
import traceback
from concurrent.futures import ThreadPoolExecutor

if len(sys.argv) == 3 and sys.argv[1] == "--run-script":
    # the .exe has no separate Python, so it runs a mod's map script itself
    from runscript import run
    sys.exit(run(sys.argv[2]))

import numpy as np
from PIL import Image

import roomlinks
import roomsender
import roomsettings
from water import TICK, Settings, Waves, find_falls

PROGRAM = os.path.dirname(os.path.abspath(__file__))
FROZEN = getattr(sys, "frozen", False)          # running as the downloaded .exe
HERE = os.path.dirname(sys.executable) if FROZEN else PROGRAM       # settings and the live link's files go here
if FROZEN:
    # numba keeps the compiled drawing code per working folder, so always use the same one
    sys.argv[1:] = [os.path.abspath(a) for a in sys.argv[1:]]
    os.chdir(HERE)
VENV_PYTHON = os.path.join(HERE, ".venv", "Scripts", "python.exe")
try:
    from PyQt6.QtCore import QPointF, QRect, Qt, QTimer
    from PyQt6.QtGui import QColor, QImage, QKeySequence, QPainter, QRegion, QShortcut
    from PyQt6.QtWidgets import (QApplication, QCheckBox, QComboBox, QFileDialog, QHBoxLayout, QInputDialog, QLabel,
                                 QMainWindow, QMessageBox, QPushButton, QSpinBox, QVBoxLayout, QWidget)
except ImportError:
    # Qt lives in this project's own environment; hop over to it when started with the normal Python
    if __name__ != "__main__" or os.path.normcase(sys.executable) == os.path.normcase(VENV_PYTHON) \
            or not os.path.isfile(VENV_PYTHON):
        raise
    sys.exit(subprocess.call([VENV_PYTHON, os.path.abspath(__file__)] + sys.argv[1:]))

from controls import PLAYER_NAMES  # noqa: E402  (needs Qt)
from linkspanel import LinksPanel, MapMaker  # noqa: E402
from progress import TIMES, Progress, ProgressLine, render  # noqa: E402
from regionmap import RegionWindow  # noqa: E402
from roommap import draw_spot  # noqa: E402
from senddialog import SendDialog  # noqa: E402
from settingspanel import SettingsPanel  # noqa: E402
from undokeys import UndoKeys  # noqa: E402

LIVE = os.path.join(HERE, "live")
SETTINGS = os.path.join(HERE, "settings.json")
SENT = os.path.join(HERE, "sent.json")         # what was last sent to a mod, to tell which rooms have changed
RENDER_NAME = "zz_rained_visualiser_tmp"       # name used for the real renders this window asks for
CAMERA_W, CAMERA_H = 1400, 800
LINK_VERSION = 2        # VERSION in plugin/live-preview.lua
SAVE_SETTLE = 0.15      # seconds a level's files must stay the same before they are read
SAVE_TIMEOUT = 5        # seconds a level's file may be missing before moving on to another level

DEFAULTS = {"rained_dir": "", "palette": 0, "real_render": True,
            "real_render_delay": 2.5, "on_top": False, "view": 0, "pipes": True, "moving": True, "gpu": True, "game_dir": "", "panel": False,
            "links_panel": False, "render_times": TIMES}


def load_settings():
    s = dict(DEFAULTS)
    try:
        with open(SETTINGS, encoding="utf-8") as f:
            s.update(json.load(f))
    except (OSError, ValueError):
        pass
    return s


def rained_preferences(rained_dir):
    try:
        with open(os.path.join(rained_dir, "config", "preferences.json"), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def editor_canvas_size(rained_dir):
    """Size of Rained's level view, from its saved window layout."""
    try:
        with open(os.path.join(rained_dir, "config", "imgui.ini"), encoding="utf-8") as f:
            m = re.search(r"\[Window\]\[Level\][^\[]*?Size=(\d+),(\d+)", f.read())
        return int(m.group(1)) - 16, int(m.group(2)) - 80
    except (OSError, AttributeError):
        return 1600, 900


def install_script(rained_dir):
    """Put the live link in Rained's autoload folder. Returns True if it was added or changed."""
    with open(os.path.join(PROGRAM, "plugin", "live-preview.lua"), encoding="utf-8") as f:
        text = f.read().replace("@LIVE_DIR@", LIVE.replace("\\", "/") + "/")
    target = os.path.join(rained_dir, "scripts", "autoload", "live-preview.lua")
    try:
        with open(target, encoding="utf-8") as f:
            if f.read() == text:
                return False
    except OSError:
        pass
    with open(target, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    return True


def read_text(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


class Look:
    """The room settings that change the picture."""

    def __init__(self, room=None, palette=0):
        get = room.get if room else lambda name: {"Palette": palette}.get(name, 0)
        self.palette, self.fade = get("Palette"), room.fade() if room else None
        self.colours = get("EffectColorA"), get("EffectColorB")
        self.clouds, self.grime = get("Clouds"), get("Grime")
        self.darkness, self.brightness, self.contrast, self.desaturation, self.hue = (
            get(n) for n in roomsettings.SCREEN_EFFECTS)
        self.mod = roomsettings.mod_name(room.game_dir, room.path) if room and room.path else None

    def __eq__(self, other):
        return isinstance(other, Look) and self.__dict__ == other.__dict__


def palette_path(rained_dir, game_dir, number, mod=None):
    path = roomsettings.find_asset(game_dir, "palettes", f"palette{number}.png", first=mod) \
        or os.path.join(rained_dir, "assets", "palettes", f"palette{number}.png")
    return path if os.path.isfile(path) else None


def png_complete(path):
    """False while a PNG is missing or only partly written."""
    try:
        with open(path, "rb") as f:
            f.seek(-12, os.SEEK_END)
            return f.read()[4:8] == b"IEND"
    except OSError:
        return False


class Worker(threading.Thread):
    """Watches for changes, redraws the estimate, and starts real renders when things go quiet."""

    def __init__(self, settings, level_path=None):
        super().__init__(daemon=True)
        self.settings, self.fixed_path = settings, level_path
        self.out = queue.Queue()        # (kind, value) messages for the window
        self.stop = threading.Event()
        self.look = Look(palette=settings["palette"])
        self.pictures = {}              # small image files that have been read
        self.pipes = settings["pipes"]
        self.real_on = settings["real_render"]
        self.sending = False            # a room is being rendered for the mod, so leave the processor to that
        self.centre = None              # middle of the view, used to choose the camera
        self.live = False
        self.link_stopped = False       # the script in Rained reported an error
        self.link_old = False           # Rained still runs an earlier version of the script
        self.seconds = 0
        self.version = 0
        self.level = self.source = None
        self.level_path = None                      # where the level is saved, even while showing unsaved edits
        self.snap = None                # id of the snapshot the level came from
        self.delta_pos = 0
        self.file_path = self.file_time = None      # the saved file being shown, and its state when it was read
        self.file_seen = (None, 0)                  # latest state of the file, and when it became so
        self.file_gone = None                       # when that file went missing
        self.last_change = 0
        self.real_done = None
        self.real_proc = None
        self.real_thread = None

    def run(self):
        try:
            self._run()
        except Exception:
            traceback.print_exc()
            self.out.put(("status", "Stopped: " + traceback.format_exc().strip().splitlines()[-1]))

    def _run(self):
        self.out.put(("status", "Starting (the very first start takes a few minutes)..."))
        import level
        import renderer
        rained = self.settings["rained_dir"]
        self.data_dir = rained_preferences(rained).get("dataPath") or os.path.join(rained, "Data")
        self.code_table, self.pipe_colours = renderer.code_table(), renderer.pipe_colours
        self.renderer = renderer.Renderer(renderer.Assets(rained, self.data_dir))
        self.reader = level.LevelReader()
        self._warm_up()

        os.makedirs(LIVE, exist_ok=True)
        for pattern in ("snap_*", "delta_*", "latest.txt", "view.txt", "error.txt", "refresh.txt"):
            for f in glob.glob(os.path.join(LIVE, pattern)):
                try:
                    os.remove(f)
                except OSError:
                    pass
        self._clean_levels()            # in case an earlier run was killed halfway
        roomsender.clean(self.data_dir)
        session, beat, shown_view, shown, shown_look, drawn = int(time.time() * 1000), 0, "", None, None, None
        fine = 0        # how many times a rough picture has been made right

        while not self.stop.is_set():
            now = time.time()
            if now - beat > 1 and not self.fixed_path:
                beat = now
                with open(os.path.join(LIVE, "viewer.on"), "w") as f:
                    f.write(f"{int(now)} {session}")
            try:
                changed = (not self.fixed_path and self._read_live()) or (not self.live and self._read_file())
            except (OSError, ValueError, IndexError, KeyError) as e:
                changed = False
                if isinstance(e, ValueError) and not self.live:
                    self.out.put(("status", f"Can't show this level: {e}"))
            if self.live:
                try:
                    text = read_text(os.path.join(LIVE, "view.txt"))
                    if text.endswith("END\n") and text != shown_view:
                        shown_view = text
                        self.out.put(("view", [float(v) for v in text.split()[:3]]))
                        old = f" v{LINK_VERSION} END" not in text
                        if old != self.link_old:
                            self.link_old = old
                            self._status()
                except (OSError, ValueError):
                    pass
            if self.level is None:
                time.sleep(0.05)
                continue
            if changed:
                self.version += 1
                self.last_change = now
                self._stop_real()
                self.renderer.update(self.level)
            elif self.renderer.rough and now - self.last_change > 1 and self.renderer.refine(self._waiting):
                fine += 1
            camera = self._camera()
            look, pipes = self.look, self.pipes
            if (self.version, fine, camera) != drawn:
                drawn = (self.version, fine, camera)
                codes, left, top = self.renderer.picture(camera, self.code_table, 0xffffff)
                tones = self.renderer.tones(codes, left, top, camera)
                lines, symbols = self.renderer.pipe_lines(camera), self.renderer.pipe_symbols(camera)
            key = drawn + (pipes,)
            if key != shown or look != shown_look:
                shown, shown_look = key, look
                corner = self.level.cameras[camera]
                out, pipe_colours, water = self._shade(codes, left - corner[0], top - corner[1], look, camera, tones)
                if pipes:
                    self._draw_pipes(out, water, left, top, lines, pipe_colours[0])
                    self._draw_pipes(out, water, left, top, symbols, pipe_colours[1])
                self.out.put(("picture", {"pixels": out, "left": left, "top": top, "level": self.level,
                                           "camera": corner, "index": camera, "version": self.version, "water": water}))
                self._emit_real(camera)
                self._status(time.time() - now)
            self._maybe_real(camera)
            time.sleep(0.008)
        self._stop_real()

    def _warm_up(self):
        """Load the compiled drawing code now, so the first edit isn't the slow one."""
        import kernels as k
        import renderer
        i32, area = np.zeros((2, 2), np.uint32), (0, 0, 20, 20)
        px, goo = np.zeros((20, 20, 33), np.uint8), np.zeros((20, 20), np.uint8)
        k.clear(px, *area)
        k.blit(px, np.zeros((1, k.JOB), np.int64), *self.renderer.assets.lookup(), *area) \
            if self.renderer.assets.image("pxl") >= 0 else None
        k.merge_front(px, 0, *area)
        lamp = np.zeros((320, 320), np.uint8)
        k.light(px, lamp, goo, np.empty(lamp.shape, np.int8), 0.0, 1.0, 1)
        k.unlight(px)
        quad = np.array([0, 0, 2, 0, 2, 2, 0, 2], np.float64)
        k.stretch(px, np.zeros((1, k.QUAD)), *self.renderer.assets.lookup(), *area) \
            if self.renderer.assets.image("pxl") >= 0 else None
        sheet, rgb = k.place(quad, 0.0, 0.0, 2.0, 2.0, 2, 2), np.zeros((4, 3), np.uint8)
        k.soft(px, *sheet, rgb, 0, 1, np.zeros(7), np.zeros(3, np.int64), k.NO_TONES, rgb[0, :1], 0, *area)
        k.carve(px, *sheet, rgb, 0, 1, *area)
        k.compose(px, k.NO_TONES, k.NO_TONES, k.NO_TONES, i32.copy(), 0, 0, 0.0, 0.0, np.zeros((4, 2)), 0, 0, np.zeros((30, 2, 16), np.uint32), np.uint32(0))
        k.shade(i32, i32.copy(), 0.0, 0.0, np.zeros((8, 32, 3)), np.zeros((256, 3)), np.zeros((64, 64)),
                1.0, 0.0, 1.0, 0.0, 1.0, 1.0, 0.0)
        flat = np.empty((2, 2), np.uint32)
        picture = i32, i32, 0, 0, i32, i32, 0, 0, False, i32.copy(), np.zeros(4), np.zeros(2), np.zeros(2), \
            np.zeros((2, 3)), np.zeros((2, 3)), 1.0
        k.flatten(flat, 0, 0, *picture)
        k.flatten_part(flat, 0, 0, 0, 0, 2, 2, *picture)
        k.scale(np.empty((2, 2), np.uint32), flat, np.zeros((2, 2), np.int64), np.zeros((2, 2), np.int64), 0, 0, 2, 2)
        k.soak(i32, i32.copy(), 0.0, 0.0, np.zeros(3), np.zeros(3), np.zeros((64, 64)), 0.0)
        k.pour(i32.copy(), i32, 0, 0, i32, 0, 0, False, 0, 0.0, 2, 2.0, 1.0, 0.0, 0.0, 0.0, np.zeros(3), np.zeros(3),
               np.zeros((64, 64)))
        k.along(2, np.zeros(2), np.zeros(2), np.zeros(2))
        renderer.warm_up(self.renderer.assets)

    def _image(self, path):
        if path not in self.pictures:
            with Image.open(path) as im:
                self.pictures[path] = np.array(im.convert("RGB"))
        return self.pictures[path]

    def _palette_image(self, number, look):
        """A palette with the room's effect colours filled in, as the game does."""
        rained, game = self.settings["rained_dir"], self.settings["game_dir"]
        path = palette_path(rained, game, number, look.mod) or palette_path(rained, game, 0)
        pal = self._image(path)[:8].copy()
        colours = roomsettings.find_asset(game, "palettes", "effectcolors.png", first=look.mod)
        if colours:
            sheet = self._image(colours)
            for row, c in ((2, look.colours[0]), (4, look.colours[1])):
                if 0 <= c * 2 < sheet.shape[1] - 1:
                    pal[row:row + 2, 30:32] = sheet[0:2, c * 2:c * 2 + 2]
        return pal

    def _shade(self, codes, ox, oy, look, camera, decals=None):
        """Colour a picture with the room's settings.

        Returns it, the colours for pipe lines and symbols, and what is needed to draw water in it.
        """
        import kernels
        pal = self._palette_image(look.palette, look).astype(np.float64)
        if look.fade and camera < len(look.fade[1]):
            amount = min(1.0, max(0.0, look.fade[1][camera]))
            pal += (self._palette_image(look.fade[0], look) - pal) * amount
        noise = roomsettings.find_asset(self.settings["game_dir"], "palettes", "noise.png")
        if noise:
            noise = self._image(noise)[::-1, :, 0] / 255.0
        else:
            noise = np.random.default_rng(1).random((64, 64)) * 0.6 + 0.2
        out = np.empty(codes.shape, np.uint32)
        kernels.shade(codes, out, float(ox), float(oy), pal / 255, np.zeros((256, 3)) if decals is None else decals,
                      np.ascontiguousarray(noise), 1.0 - 2 * look.clouds if look.clouds else 1.0, float(look.grime),
                      1.0 - look.darkness, float(look.brightness), 1.0 + 2 * look.contrast, 1.0 - look.desaturation,
                      2 * math.pi * look.hue)
        noise, level, corner = np.ascontiguousarray(noise), self.level, self.level.cameras[camera]
        water = {"near": pal[0, 5].copy(), "far": pal[0, 4].copy(), "noise": noise, "wet": np.zeros((1, 1), np.uint32),
                 "surface": (pal[0, 6], pal[0, 7], pal[0, 8], 1 - pal[0, 9, 0] / 255)}      # see water.py
        if level.water >= 0:
            water["wet"] = np.zeros(codes.shape, np.uint32)
            kernels.soak(codes, water["wet"], float(ox), float(oy), water["near"], water["far"], noise,
                         float((level.size[1] - level.water - level.border[3]) * 20 - 10 - corner[1] - oy))
        return out, self.pipe_colours(pal), water

    def _draw_pipes(self, out, water, left, top, pixels, colour):
        """Draw pipe lines or symbols, above and below the water."""
        self._paint(out, left, top, pixels, colour)
        if water["wet"].shape == out.shape:
            mix = [(int(colour) >> 16 - 8 * n & 255) + int(water["far"][n]) >> 1 for n in range(3)]
            self._paint(water["wet"], left, top, pixels, mix[0] << 16 | mix[1] << 8 | mix[2])

    @staticmethod
    def _paint(out, left, top, pixels, colour):
        """Colour some room pixels in a picture whose corner is at left, top."""
        xs, ys = pixels[0] - left, pixels[1] - top
        ok = (xs >= 0) & (ys >= 0) & (xs < out.shape[1]) & (ys < out.shape[0])
        ys, xs = ys[ok], xs[ok]
        out[ys, xs] = out[ys, xs] & 0xff000000 | colour & 0xffffff      # keeps the mark for the front faces

    def _camera(self):
        cams = self.level.cameras
        if self.centre is None or len(cams) == 1:
            return 0
        return min(range(len(cams)), key=lambda i: (cams[i][0] + CAMERA_W / 2 - self.centre[0]) ** 2
                   + (cams[i][1] + CAMERA_H / 2 - self.centre[1]) ** 2)

    # ---- input ---------------------------------------------------------------------------------------------------

    def _read_live(self):
        """Snapshots and cell changes sent by the script inside Rained."""
        changed = False
        stopped = os.path.exists(os.path.join(LIVE, "error.txt"))
        if stopped:
            if not self.link_stopped:
                self.live, self.link_stopped, self.file_time = False, True, None    # go back to the saved file
            return False
        self.link_stopped = False
        try:
            text = read_text(os.path.join(LIVE, "latest.txt"))
        except OSError:
            return False
        parts = text.rstrip("\n").split("\t")
        if parts[-1] == "END" and parts[0] != self.snap:
            base = os.path.join(LIVE, "snap_" + parts[0])
            lv = self.reader.read(base + ".txt", base + ".png")
            lv.name = parts[1]
            self.level, self.source, self.level_path = lv, base + ".txt", parts[2]
            self.snap, self.delta_pos, self.live, changed = parts[0], 0, True, True
        if not self.live:
            return changed
        try:
            with open(os.path.join(LIVE, f"delta_{self.snap}.txt"), "rb") as f:
                f.seek(self.delta_pos)
                data = f.read()
        except OSError:
            return changed
        data = data[:data.rfind(b"\n") + 1]
        if data:
            self.delta_pos += len(data)
            lv = copy.copy(self.level)
            for name in ("geo", "objects", "material", "head"):
                setattr(lv, name, getattr(lv, name).copy())
            w, h = lv.size
            for line in data.decode("utf-8", "replace").splitlines():
                p = line.split("\t")
                if len(p) != 11 or p[-1] != "END":
                    continue
                x, y, l = int(p[0]), int(p[1]), int(p[2]) - 1
                if x < w and y < h:
                    objects = [int(o) for o in p[4].split(",") if o]
                    lv.set_cell(x, y, l, int(p[3]), objects, p[5], p[6], int(float(p[7])) >= 0)
            self.level, self.source, changed = lv, None, True
        return changed

    def _waiting(self):
        """Has something changed that hasn't been read yet?"""
        if self.stop.is_set():
            return True
        if not self.live:
            return False
        try:
            text = read_text(os.path.join(LIVE, "latest.txt"))
            if text.endswith("END\n") and text.split("\t")[0] != self.snap:
                return True
            return os.path.getsize(os.path.join(LIVE, f"delta_{self.snap}.txt")) > self.delta_pos
        except OSError:
            return False

    def _read_file(self):
        """Without the live link: show the given (or most recent) level, refreshed whenever it is saved."""
        path, now = self.fixed_path, time.time()
        if not path:
            recent = rained_preferences(self.settings["rained_dir"]).get("recentFiles") or []
            for path in reversed(recent):
                if os.path.isfile(path):
                    break
                if path == self.file_path:
                    # Rained renames the old file before it writes the new one, so it is probably being saved
                    self.file_gone = self.file_gone or now
                    if now - self.file_gone < SAVE_TIMEOUT:
                        return False
            else:
                return False
        if path == self.file_path:
            self.file_gone = None
        png = os.path.splitext(path)[0] + ".png"
        stamp = [path]
        for f in (path, png):
            try:
                s = os.stat(f)
                stamp += [s.st_mtime_ns, s.st_size]
            except FileNotFoundError:
                if f == path:
                    return False
                stamp += [0, 0]
        if stamp == self.file_time:
            return False
        if stamp != self.file_seen[0]:
            self.file_seen = (stamp, now)
        # wait while it is being written; the light image also goes missing for a moment during a save
        waited = now - self.file_seen[1]
        if self.file_path is not None and waited < SAVE_SETTLE:
            return False
        had_light = self.file_time and path == self.file_path and self.file_time[3]
        if (had_light or stamp[3]) and waited < SAVE_TIMEOUT and not png_complete(png):
            return False
        self.file_path, self.file_time, self.file_gone = path, stamp, None
        try:
            lv = self.reader.read(path, png)
        except OSError:
            self.file_time, self.file_seen = None, (None, 0)        # still locked: try again shortly
            raise
        lv.name = os.path.splitext(os.path.basename(path))[0]
        self.level, self.source, self.level_path = lv, path, path
        return True

    def _status(self, seconds=None):
        self.seconds = seconds = self.seconds if seconds is None else seconds
        if self.level is None:
            return
        link = "live, but Rained has an old script - click Tools > Reload Scripts there" if self.live and self.link_old else \
            "live" if self.live else "file" if self.fixed_path else \
            "live link stopped, showing the saved file - click Tools > Reload Scripts in Rained" if self.link_stopped else \
            "saved file - to go live, click Tools > Reload Scripts in Rained"
        text = f"{self.level.name}  |  {link}  |  {seconds * 1000:.0f} ms"
        if self.renderer.missing:
            names = sorted(self.renderer.missing)
            text += "  |  not in the estimate: " + ", ".join(names[:4]) + ("..." if len(names) > 4 else "")
        self.out.put(("status", text))

    # ---- real render -----------------------------------------------------------------------------------------------

    def _maybe_real(self, camera):
        want = (self.version, camera)
        if not self.real_on or self.sending or self.source is None or time.time() - self.last_change < self.settings["real_render_delay"]:
            return
        if self.real_thread and self.real_thread.is_alive():
            return
        if self.real_done and self.real_done[0] == want:
            return
        try:
            folder = os.path.join(LIVE, "real")
            os.makedirs(folder, exist_ok=True)
            target = os.path.join(folder, RENDER_NAME + ".txt")
            with open(self.source, encoding="utf-8", newline="") as f:
                text = f.read()
            newline = "\r\n" if "\r\n" in text else ("\r" if "\r" in text else "\n")
            lines = text.split(newline)
            # only the camera being looked at, so rooms with many cameras don't take many times longer
            x, y = self.level.cameras[camera]
            quads = ", ".join(f"[{q[0]}, {q[1]}]" for q in self.level.camera_quads[camera])
            lines[6] = (f"[#cameras: [point({x:g}, {y:g})], #selectedCamera: 0, #quads: [[{quads}]], "
                        "#Keys: [#n: 0, #d: 0, #e: 0, #p: 0], #lastKeys: [#n: 0, #d: 0, #e: 0, #p: 0]]")
            with open(target, "w", encoding="utf-8", newline="") as f:
                f.write(newline.join(lines))
            light = self.level.light_image
            Image.fromarray(light * 255).convert("RGBA").save(target[:-4] + ".png")
        except OSError:
            return
        self.real_done = (want, None)
        self.real_thread = threading.Thread(target=self._real, args=(want, target), daemon=True)
        self.real_thread.start()

    def _real(self, want, target):
        rained = self.settings["rained_dir"]
        levels = os.path.join(self.data_dir, "Levels")
        try:
            progress = Progress(self.settings["render_times"])      # not shown, but it times this PC
            progress.start(1)
            render([os.path.join(rained, "Rained.Console.exe"), "--no-autoloads", "--render", target], rained, progress,
                   lambda process: setattr(self, "real_proc", process))
            with Image.open(os.path.join(levels, RENDER_NAME + "_1.png")) as im:
                raw = np.array(im.convert("RGB"))
            self.real_done, self.settings["render_times"] = (want, raw), progress.times
            self._emit_real(want[1])
        except OSError:
            pass
        finally:
            self._clean_levels()

    def _clean_levels(self):
        for name in (RENDER_NAME + ".txt", RENDER_NAME + "_1.png"):
            try:
                os.remove(os.path.join(self.data_dir, "Levels", name))
            except OSError:
                pass

    def _stop_real(self):
        """The level changed, so a running render is already out of date."""
        p = self.real_proc
        if p and p.poll() is None:
            subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"], capture_output=True,
                           creationflags=subprocess.CREATE_NO_WINDOW)

    def _emit_real(self, camera):
        done = self.real_done
        if not done or done[1] is None or done[0] != (self.version, camera):
            return
        raw = done[1]
        codes = raw[..., 0].astype(np.uint32) | raw[..., 1].astype(np.uint32) << 8 | raw[..., 2].astype(np.uint32) << 16
        out, pipe_colours, water = self._shade(codes, 0, 0, self.look, camera, raw[0, :256] / 255.0)
        corner = self.level.cameras[camera]
        if self.pipes:
            # Rained marks the pixels the game lights up
            lit = np.nonzero((raw[..., 1] >= 8) & (raw[..., 1] <= 10) & (raw[..., 2] == 0))
            self._draw_pipes(out, water, 0, 0, lit[::-1], pipe_colours[0])
            self._draw_pipes(out, water, int(corner[0]), int(corner[1]), self.renderer.pipe_symbols(camera), pipe_colours[1])
        self.out.put(("real", {"pixels": out, "camera": corner, "version": self.version, "water": water}))


class Canvas(QWidget):
    """Shows the picture. Drag to move, scroll to zoom."""
    FOLLOW, CAMERA, FREE = range(3)

    def __init__(self, rained_dir, on_moved, on_free, on_badge):
        super().__init__()
        self.setMinimumSize(320, 180)
        self.setAttribute(Qt.WidgetAttribute.WA_OpaquePaintEvent)
        self.on_moved, self.on_free, self.on_badge = on_moved, on_free, on_badge
        self.setMouseTracking(True)
        self.editor_size = editor_canvas_size(rained_dir)
        self.mode = self.FOLLOW
        self.info = self.real = self.editor = self.free = self.drag = None
        self.badges = []        # (room pixel x, y, text, has a link, is chosen) for each numbered exit
        self.overlay = None     # the tab of the settings panel that draws on the picture and can be dragged there
        self.grabbed = False
        self.waves, self.water = None, Settings()       # the moving surface, and the room's settings for it
        self.falls, self.falls_of = [], None            # the waterfalls, and the level and settings they come from
        self.helpers = ThreadPoolExecutor(3, "water")
        self.over = None                # a picture of the room with only the falling water in it
        self.edges = None               # the surface now
        self.flat = self.flat_of = None         # the picture at the room's size with the water in it, and what it was made from
        self.corner = 0, 0              # room pixel of its first pixel
        self.frame = self.frame_of = None       # the image in the window, and the picture and place it shows
        self.parts, self.stale = {}, {}     # where moving water is in the room, and which parts the window has yet to show
        self.wave_time = self.wave_drawn = self.wave_cost = self.find_cost = self.fall_time = 0.0
        self.drawn = 0                  # how many times the picture was drawn
        self.gpu = self.marks = None            # when the graphics card draws: its widget, and the one for what lies on top
        self.on_gpu_failed = lambda reason: None
        self.edges_then = self.edges_now = self.edges_of = None         # for the card: the surface one step ago and now
        self.between = 1.0              # how far the time is from the one to the other
        self.wave_timer = QTimer(self)
        self.wave_timer.setTimerType(Qt.TimerType.PreciseTimer)
        self.wave_timer.timeout.connect(self._move_water)
        self.setFocusPolicy(Qt.FocusPolicy.ClickFocus)

    def set_moving(self, on):
        """Let the water move, or freeze it where it is."""
        if on:
            # don't catch up on the time it stood still
            self.wave_time = time.time() - (self.between * TICK if self.by_gpu() else 0)
            pause = TICK
            if self.by_gpu():
                pause = 1 / min(240, max(40, self.screen().refreshRate() or 60))        # the card draws every picture the screen can show
            self.wave_timer.start(int(pause * 1000 + 0.01))
        else:
            self.wave_timer.stop()

    def by_gpu(self):
        """Does the graphics card draw the picture?"""
        return bool(self.gpu) and not self.gpu.isHidden()

    def use_gpu(self, on):
        """Let the graphics card draw, or the processor. Returns why the card can't, or None."""
        if on == self.by_gpu():
            return None
        if on:
            import gpuscreen
            if not self.gpu:
                reason = gpuscreen.problem()
                if reason:
                    return reason
                self.gpu, self.marks = gpuscreen.GpuScreen(self), gpuscreen.Marks(self)
            for part in (self.gpu, self.marks):
                part.setGeometry(self.rect())
                part.show()
                part.raise_()
        else:
            self.gpu.hide()
            self.marks.hide()
        # the two keep different things, so start afresh. The waves themselves go on
        self.over = self.flat = self.flat_of = self.frame = self.frame_of = self.edges_of = None
        self.parts, self.stale, self.between = {}, {}, 1.0
        if self.wave_timer.isActive():
            self.set_moving(True)
        self.update()
        return None

    def gpu_failed(self, reason):
        """The card stopped working. This comes while it is drawing, so wait until that is over."""
        def change():
            self.use_gpu(False)
            self.gpu.deleteLater()
            self.marks.deleteLater()
            self.gpu = self.marks = None
            self.on_gpu_failed(reason)
        QTimer.singleShot(0, change)

    def update(self, *area):
        if self.by_gpu():
            self.gpu.update()
            self.marks.update()
        else:
            super().update(*area)

    def resizeEvent(self, e):
        for part in (self.gpu, self.marks):
            if part:
                part.setGeometry(self.rect())
        super().resizeEvent(e)

    def set_water(self, settings):
        """Use the room's settings for water. While it moves it shows them by itself."""
        self.water = settings
        if not self.wave_timer.isActive():
            self.update()

    def set_mode(self, mode):
        if mode == self.FREE and self.mode != self.FREE:
            self.free = self.placement()
        self.mode = mode
        self._moved()

    def region(self):
        """x, y, width, height of the part of the room to show, in room pixels."""
        if self.mode == self.FREE and self.free:
            x, y, s = self.free
            return x, y, self.width() / s, self.height() / s
        if self.mode == self.FOLLOW and self.editor:
            x, y, zoom = self.editor
            return x, y, self.editor_size[0] / zoom, self.editor_size[1] / zoom
        x, y = self.info["camera"] if self.info else (0, 0)
        return x, y, CAMERA_W, CAMERA_H

    def placement(self):
        """Room pixel in the window's top left corner, and the scale."""
        x, y, w, h = self.region()
        s = min(self.width() / w, self.height() / h)
        return x - (self.width() / s - w) / 2, y - (self.height() / s - h) / 2, s

    def pictures(self):
        """The estimate and the real render, in the order the drawing code wants them."""
        real, info = self.real, self.info
        use = bool(real and real["version"] == info["version"] and real["camera"] == info["camera"])
        pixels, wet, corner = (real["pixels"], real["water"]["wet"], real["camera"]) if use else \
            (info["pixels"][:1], info["water"]["wet"][:1], (0, 0))
        return info["pixels"], info["water"]["wet"], info["left"], info["top"], pixels, wet, int(corner[0]), int(corner[1]), use

    def _find_falls(self):
        """Look for the waterfalls again if the room or its settings changed. Returns whether they are different now."""
        level = self.info["level"]
        if self.falls_of and self.falls_of[0] is level and self.falls_of[1] is self.water:
            return False
        self.falls_of = level, self.water
        found = find_falls(level, self.water)
        if found == self.falls:
            return False
        self.falls = found
        return True

    def _find_waves(self):
        """Have waves for this room, if it has water."""
        level = self.info["level"]
        if level.water < 0:
            self.waves = None
        elif not self.waves or self.waves.level is not level:
            old, self.waves = self.waves, Waves(level)
            if old and len(old.at) == len(self.waves.at):       # the same room after an edit, so carry on
                for name in ("height", "last", "turn", "glitter", "random", "fresh", "splash"):
                    setattr(self.waves, name, getattr(old, name))
        if self.waves:
            self.waves.settle(self.water)

    def _surface(self):
        """Where the surface is now and its colours, or None without water."""
        return self.waves and self.waves.edges(self.water, self.info["camera"], self.info["level"].size[0] * 20,
                                               self.info["water"]["surface"])

    def _step(self):
        """Move the water on by one of the game's steps."""
        self.fall_time += TICK
        if self.waves:
            self.waves.step(self.water, [f for f in self.falls if f[1] < self.waves.y])

    def _steps(self, now):
        """How many steps the water is behind. Not more than 8: after a long pause it just goes on."""
        steps = int((now - self.wave_time) / TICK)
        self.wave_time = now if steps > 8 else self.wave_time + steps * TICK
        return min(steps, 8)

    def move_on(self):
        """For the graphics card: bring the water to this moment, which lies between its last two steps."""
        self._find_falls()
        self._find_waves()
        moving = self.wave_timer.isActive()
        now_of = self.info, None if moving else self.water
        if not self.edges_of or any(a is not b for a, b in zip(now_of, self.edges_of)):
            self.edges_of = now_of
            self.edges_then = self.edges_now = self._surface()
        if not moving:
            return
        now = time.time()
        steps = self._steps(now)
        for left in range(steps, 0, -1):
            if left == 1:
                self.edges_then = self.edges_now if steps == 1 else self._surface()
            self._step()
        if steps:
            self.edges_now = self._surface()
        self.between = min(1.0, max(0.0, (now - self.wave_time) / TICK))

    def fall_now(self):
        """The time the waterfalls are at, for the graphics card."""
        return self.fall_time + (self.between - 1) * TICK

    def _find_water(self):
        """Work out where the moving water is now: the surface, the waterfalls, and the parts of the room they are in."""
        import kernels
        level, water = self.info["level"], self.info["water"]
        changed = self._find_falls()
        shape = (level.size[1] * 20, level.size[0] * 20) if self.falls else (1, 1)
        if changed or self.over is None or self.over.shape != shape:
            self.over = np.zeros(shape, np.uint32)
        groups = []         # falls that touch, with the part of the room they cover: those are quicker to draw together
        for x, y, width, bottom, flow in sorted(self.falls):
            part = x, math.floor(y), x + width, math.ceil(bottom)
            if groups and x <= groups[-1][0][2]:
                old, falls = groups[-1]
                groups[-1] = (*map(min, part[:2], old[:2]), *map(max, part[2:], old[2:])), falls + [(x, y, width, bottom, flow)]
            else:
                groups.append((part, [(x, y, width, bottom, flow)]))
        self.parts = {i: part for i, (part, _) in enumerate(groups)}
        back, _, bl, bt, real, _, rl, rt, use = self.pictures()
        cx, cy = map(float, self.info["camera"])

        def draw(group):
            (x0, y0, x1, y1), falls = group
            self.over[max(0, y0):max(0, y1), max(0, x0):max(0, x1)] = 0
            for fall in falls:
                kernels.pour(self.over, back, bl, bt, real, rl, rt, use, *fall, self.fall_time, cx, cy,
                             water["near"], water["far"], water["noise"])
        # the drawing code lets other threads run, so several groups can be drawn at once
        for _ in self.helpers.map(draw, groups) if len(groups) > 1 else map(draw, groups):
            pass
        self._find_waves()
        if not self.waves:
            self.edges = np.zeros(0), np.zeros(0), np.zeros((0, 3)), np.zeros((0, 3))
            return
        front, back, *colours = self._surface()
        self.edges = front, back, *colours
        self.parts["surface"] = 0, math.floor(min(front.min(), back.min())), level.size[0] * 20, math.ceil(front.max()) + 1

    def _flat_key(self):
        """What the picture of the room depends on, apart from water that moves by itself."""
        frozen = None if self.wave_timer.isActive() else self.water        # then new settings need a whole new picture
        return self.info, self.real if self.pictures()[-1] else None, frozen, self.clip(), self.dry()

    def clip(self):
        """The part of the room that may be shown: left, top, right, bottom."""
        if self.mode != self.CAMERA:
            return -1e9, -1e9, 1e9, 1e9
        x, y, w, h = self.region()
        return x, y, x + w, y + h

    def dry(self):
        """The first depth that is under water."""
        return self.water.depth * 31 if self.water.depth is not None else 0 if self.info["level"].water_in_front else 1

    def _is_flat(self):
        """Is the picture of the room up to date?"""
        now, old = self._flat_key(), self.flat_of
        return bool(old) and all(a is b for a, b in zip(now[:3], old)) and now[3:] == old[3:]

    def _layers(self):
        """What kernels.flatten makes the picture of the room from."""
        return *self.pictures(), self.over, np.array(self.clip(), float), *self.edges, float(self.dry())

    def _flatten(self):
        """Make the picture of the room. Moving the view doesn't need a new one."""
        import kernels
        self._find_water()
        back, _, left, top, real, _, rl, rt, use = self.pictures()
        right, bottom = left + back.shape[1], top + back.shape[0]
        if use:
            left, top = min(left, rl), min(top, rt)
            right, bottom = max(right, rl + real.shape[1]), max(bottom, rt + real.shape[0])
        # one more pixel on every side for what lies outside
        self.corner = left - 1, top - 1
        self.flat = np.empty((bottom - top + 2, right - left + 2), np.uint32)
        kernels.flatten(self.flat, *self.corner, *self._layers())
        self.flat_of, self.frame_of = self._flat_key(), None

    def _samples(self, start, count, s, first, size):
        """For each pixel of the window in one direction, which pixels of the picture of the room to mix."""
        n = 1 if abs(s - round(s)) < 0.01 else 2
        at = np.floor(start + (np.arange(count)[:, None] + (np.arange(n) + 0.5) / n) / s).astype(np.int64) - first
        return np.clip(at, 0, size - 1)

    def _moving(self):
        """The parts to show again, as left, top, right, bottom in whole pixels of the image."""
        ratio = self.devicePixelRatioF()
        w, h = round(self.width() * ratio), round(self.height() * ratio)
        x, y, s = self.placement()
        s *= ratio
        for a, b, c, d in self.stale.values():
            a, b = max(0, math.floor((a - x) * s) - 1), max(0, math.floor((b - y) * s) - 1)
            c, d = min(w, math.ceil((c - x) * s) + 1), min(h, math.ceil((d - y) * s) + 1)
            if a < c and b < d:
                yield a, b, c, d

    def _move_water(self):
        """Move the water on, and draw the parts it is in again."""
        now = time.time()
        if not self.info or not (self.waves or self.falls) or not self.isVisible() or self.window().isMinimized():
            self.wave_time = now
            return
        if self.by_gpu():
            self.gpu.update()       # it calls move_on
            return
        steps = self._steps(now)
        if not steps:
            return
        for _ in range(steps):
            self._step()
        if now - self.wave_drawn < self.wave_cost * 1.5:
            return      # a lot of moving water can take long to draw, so then show it less often
        self.wave_drawn = now
        if not self._is_flat():
            self.update()
            return
        import kernels
        began, ratio = time.perf_counter(), self.devicePixelRatioF()
        before = self.parts
        self._find_water()
        layers = self._layers()
        jobs = []
        for key in {**before, **self.parts}:
            both = [p[key] for p in (before, self.parts) if key in p]
            part = *map(min, *(p[:2] for p in both * 2)), *map(max, *(p[2:] for p in both * 2))
            jobs.append(part)
            old = self.stale.get(key, part)
            self.stale[key] = *map(min, part[:2], old[:2]), *map(max, part[2:], old[2:])
        for _ in self.helpers.map(lambda part: kernels.flatten_part(self.flat, *self.corner, *part, *layers), jobs):
            pass
        self.find_cost = time.perf_counter() - began
        area = QRegion()
        for a, b, c, d in self._moving():
            x, y = math.floor(a / ratio), math.floor(b / ratio)
            area += QRect(x, y, math.ceil(c / ratio) - x, math.ceil(d / ratio) - y)
        if area.isEmpty():
            self.stale = {}
        else:
            self.update(area)

    def paintEvent(self, _):
        painter = QPainter(self)
        if not self.info or self.by_gpu():
            painter.fillRect(self.rect(), Qt.GlobalColor.black)
            return
        import kernels
        began = time.perf_counter()
        self.drawn += 1
        # draw in real screen pixels, so it stays sharp when Windows scales the display
        ratio = self.devicePixelRatioF()
        w, h = max(1, round(self.width() * ratio)), max(1, round(self.height() * ratio))
        x, y, s = self.placement()
        if not self._is_flat():
            self._flatten()
        now = x, y, s, w, h
        same = self.frame_of == now
        if not same:
            if self.frame is None or self.frame.shape != (h, w):
                self.frame = np.empty((h, w), np.uint32)
            self.frame_of = now
            self.samples = (self._samples(x, w, s * ratio, self.corner[0], self.flat.shape[1]),
                            self._samples(y, h, s * ratio, self.corner[1], self.flat.shape[0]))
        for part in self._moving() if same else [(0, 0, w, h)]:
            kernels.scale(self.frame, self.flat, *self.samples, *part)
        self.stale = {}
        image = QImage(self.frame.data, w, h, w * 4, QImage.Format.Format_RGB32)
        image.setDevicePixelRatio(ratio)
        painter.drawImage(0, 0, image)
        if same:
            self.wave_cost = self.find_cost + time.perf_counter() - began
        self.draw_marks(painter)

    def draw_marks(self, painter):
        """Draw what lies on top of the picture: the numbered exits, and the open tab's objects."""
        x, y, s = self.placement()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        font = painter.font()
        font.setBold(True)
        painter.setFont(font)
        for bx, by, text, linked, chosen in self.badges:
            draw_spot(painter, QPointF((bx - x) * s, (by - y) * s), text,
                      QColor(255, 210, 60) if linked else QColor(190, 190, 190), ring=chosen)
        if self.overlay:
            self.overlay.draw(painter, self.to_window)

    # the game counts from the bottom left of the room without its border, with y going up

    def to_window(self, x, y):
        """Point of the window for a place in the game's coordinates."""
        level, (left, top, s) = self.info["level"], self.placement()
        return QPointF((x + level.border[0] * 20 - left) * s, ((level.size[1] - level.border[3]) * 20 - y - top) * s)

    def to_game(self, point):
        level, (left, top, s) = self.info["level"], self.placement()
        return point.x() / s + left - level.border[0] * 20, (level.size[1] - level.border[3]) * 20 - point.y() / s - top

    def middle(self):
        """The middle of the picture in the game's coordinates, kept inside the room."""
        if not self.info:
            return 0.0, 0.0
        level = self.info["level"]
        x, y = self.to_game(QPointF(self.width() / 2, self.height() / 2))
        w = (level.size[0] - level.border[0] - level.border[2]) * 20
        h = (level.size[1] - level.border[1] - level.border[3]) * 20
        return float(round(max(0, min(w, x)))), float(round(max(0, min(h, y))))

    def look_at(self, x, y):
        """Move a place in the game's coordinates to the middle of the window."""
        if self.info:
            self._go_free()
            p, s = self.to_window(x, y), self.free[2]
            self.free = self.free[0] + (p.x() - self.width() / 2) / s, self.free[1] + (p.y() - self.height() / 2) / s, s
            self._moved()

    def keyPressEvent(self, e):
        step = 20 if e.modifiers() & Qt.KeyboardModifier.ShiftModifier else 1
        keys = {Qt.Key.Key_Delete: ("delete", 0, 0), Qt.Key.Key_Left: ("move", -step, 0), Qt.Key.Key_Right: ("move", step, 0),
                Qt.Key.Key_Up: ("move", 0, step), Qt.Key.Key_Down: ("move", 0, -step)}
        if not (self.overlay and self.info and e.key() in keys and self.overlay.key(*keys[e.key()])):
            super().keyPressEvent(e)

    def _badge_at(self, place):
        """The numbered exit under the mouse, or None."""
        if not self.badges or not self.info:
            return None
        x, y, s = self.placement()
        distance, i = min((math.hypot((b[0] - x) * s - place.x(), (b[1] - y) * s - place.y()), i)
                          for i, b in enumerate(self.badges))
        return i if distance <= 13 else None

    def _go_free(self):
        if self.mode != self.FREE:
            self.set_mode(self.FREE)
            self.on_free()

    def mousePressEvent(self, e):
        badge = self._badge_at(e.position())
        if self.overlay and self.info and e.button() == Qt.MouseButton.LeftButton and \
                self.overlay.press(e.position(), self.to_window, self.to_game):
            self.grabbed = True
        elif badge is None:
            self.drag = e.position()
        elif e.button() == Qt.MouseButton.LeftButton:
            self.on_badge(badge)

    def mouseReleaseEvent(self, _):
        self.drag = None
        if self.grabbed:
            self.grabbed = False
            self.overlay and self.overlay.release()

    def mouseMoveEvent(self, e):
        if self.drag is None and self.overlay and self.info:
            held = e.modifiers()
            on = self.overlay.move(e.position(), self.to_window, self.to_game,
                                   bool(held & Qt.KeyboardModifier.ShiftModifier), bool(held & Qt.KeyboardModifier.ControlModifier))
            self.setCursor(Qt.CursorShape.SizeAllCursor if on else Qt.CursorShape.ArrowCursor)
            return
        if self.drag is None:
            self.setCursor(Qt.CursorShape.ArrowCursor if self._badge_at(e.position()) is None
                           else Qt.CursorShape.PointingHandCursor)
            return
        self._go_free()
        d, self.drag = e.position() - self.drag, e.position()
        x, y, s = self.free
        self.free = (x - d.x() / s, y - d.y() / s, s)
        self._moved()

    def wheelEvent(self, e):
        self._go_free()
        x, y, s = self.free
        new = min(8.0, max(0.1, s * 1.2 ** (e.angleDelta().y() / 120)))
        m = e.position()
        self.free = (x + m.x() / s - m.x() / new, y + m.y() / s - m.y() / new, new)
        self._moved()

    def _moved(self):
        x, y, w, h = self.region()
        self.on_moved((x + w / 2, y + h / 2))
        self.update()


class NumberBox(QSpinBox):
    """Ignores the scroll wheel until it is clicked, so scrolling past can't change the number."""

    def __init__(self):
        super().__init__()
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

    def wheelEvent(self, e):
        if self.hasFocus():
            super().wheelEvent(e)
        else:
            e.ignore()


class Window(QMainWindow):
    def __init__(self, settings, level_path=None):
        super().__init__()
        self.settings = settings
        self.setWindowTitle("Rained visualiser")
        self.resize(1120, 700)
        self.worker = Worker(settings, level_path)
        self.mode = QComboBox()
        self.mode.addItems(["Follow Rained's view", "Game camera", "Free (drag and scroll)"])
        self.palette_box = NumberBox()
        self.palette_box.setRange(0, 999999)
        self.palette_box.setPrefix("Palette ")
        self.palette_box.setValue(settings["palette"])
        self.real_box = QCheckBox("Real render when idle")
        self.real_box.setChecked(settings["real_render"])
        self.panel_button = QPushButton("Room settings")
        self.panel_button.setCheckable(True)
        self.save_button = QPushButton("Save to room")
        self.links_button = QPushButton("Room links")
        self.links_button.setCheckable(True)
        self.send_button = QPushButton("Send to mod")
        self.send_button.setToolTip("Render the room as it is in the editor now, and put it in your mod")
        self.region_button = QPushButton("Region map")
        self.region_button.setToolTip("Show every room of the region and how they are linked")
        self.region_window = None
        self.batch_button = QPushButton("Send changed")
        self.batch_button.setToolTip("Choose several saved rooms to render and put in your mod")
        self.sender, self.send_wait, self.send_start = None, 0, 0
        self.projects, self.projects_checked = roomsender.Projects(SENT), 0
        self.batch, self.batch_total, self.batch_done, self.batch_failed = [], 0, [], {}
        self.map_queue = []
        self.line = ProgressLine()
        self.links = {}                             # (mod, region) -> its links, with unsaved changes
        self.links_version = None
        self.room, self.rooms = None, {}            # settings of the room being shown, and of every (room, slugcat) so far
        self.timelines = {}                         # room -> the slugcat whose own settings are being edited
        self.room_checked = 0
        self.worker_status, self.note = "", 0       # note: until when to keep a message in the status bar
        if not os.path.isdir(roomsettings.mods_folder(settings["game_dir"] or ".")):
            settings["game_dir"] = roomsettings.find_game() or ""
        self.pipe_box = QCheckBox("Pipe lines")
        self.pipe_box.setChecked(settings["pipes"])
        self.move_box = QCheckBox("Moving water")
        self.move_box.setToolTip("Untick to freeze waves and waterfalls where they are.")
        self.move_box.setChecked(settings["moving"])
        self.gpu_box = QCheckBox("Graphics card")
        self.top_box = QCheckBox("Stay on top")
        self.top_box.setChecked(settings["on_top"])
        self.status = QLabel()
        self.status.setMinimumWidth(50)
        self.fps = QLabel("0 fps")
        self.fps.setToolTip("How many pictures were drawn in the last second. The picture is only drawn when something in it\n"
                            "changes. Moving water goes up to 40, as in the game, and slows down to stay easy on the processor.")
        self.fps.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.fps.setMinimumWidth(self.fps.fontMetrics().horizontalAdvance("000 fps"))
        self.fps_seen = 0, time.perf_counter()
        self.fps_timer = QTimer(self)
        self.fps_timer.timeout.connect(self._count_fps)
        self.fps_timer.start(1000)
        self.canvas = Canvas(settings["rained_dir"], lambda c: setattr(self.worker, "centre", c),
                             lambda: self.mode.setCurrentIndex(Canvas.FREE), lambda i: self.links_panel.choose(i))
        self.canvas.set_moving(settings["moving"])
        self.canvas.on_gpu_failed = self._gpu_failed
        self.gpu_mark = os.path.join(LIVE, "graphics card.trying")      # is there until the card has drawn something
        self.gpu_box.setToolTip(self.GPU_TIP)
        if settings["gpu"]:
            if os.path.exists(self.gpu_mark):
                settings["gpu"] = False
                self._gpu_failed("the program stopped the last time it started to use it")
            else:
                self._use_gpu(True)     # before the window shows, or Windows has to make the window again
        self.gpu_box.toggled.connect(self._gpu)

        rows = []
        for widgets in ((self.mode, self.palette_box, self.panel_button, self.save_button, self.pipe_box),
                        (self.links_button, self.region_button, self.send_button, self.batch_button, self.real_box)):
            row = QHBoxLayout()
            row.setContentsMargins(8, 4, 8, 0)
            row.setSpacing(12)
            for w in widgets:
                row.addWidget(w)
            row.addStretch(1)
            rows.append(row)
        self.status.setContentsMargins(10, 3, 8, 5)
        box = QVBoxLayout()
        box.setContentsMargins(0, 0, 0, 0)
        box.setSpacing(0)
        box.addWidget(self.canvas, 1)
        box.addWidget(self.line)
        for row in rows:
            box.addLayout(row)
        low = QHBoxLayout()
        low.setContentsMargins(0, 0, 8, 0)
        low.addWidget(self.status, 1)
        low.addWidget(self.fps)
        low.addSpacing(12)
        low.addWidget(self.move_box)
        low.addWidget(self.gpu_box)
        low.addWidget(self.top_box)
        box.addLayout(low)
        body = QWidget()
        body.setLayout(box)
        self.setCentralWidget(body)
        self.panel = SettingsPanel(self)
        self.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self.panel)
        self.panel.setVisible(settings["panel"])
        self.panel_button.setChecked(settings["panel"])
        self.links_panel = LinksPanel(self)
        self.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self.links_panel)
        show_links = settings["links_panel"] and not settings["panel"]
        self.links_panel.setVisible(show_links)
        self.links_button.setChecked(show_links)
        self.map_maker = MapMaker(self)
        self.map_was, self.map_first = None, ""

        view = settings["view"] if settings["view"] in (Canvas.FOLLOW, Canvas.CAMERA) else Canvas.FOLLOW
        self.mode.setCurrentIndex(view)
        self.canvas.mode = view
        self.mode.currentIndexChanged.connect(self.canvas.set_mode)
        self.palette_box.valueChanged.connect(self._palette)
        self.real_box.toggled.connect(self._real)
        self.panel_button.toggled.connect(lambda on: self._open_panel(self.panel, on))
        self.links_button.toggled.connect(lambda on: self._open_panel(self.links_panel, on))
        self.panel.visibilityChanged.connect(self._panel_shown)
        self.links_panel.visibilityChanged.connect(self._panel_shown)
        self.links_panel.changed.connect(self._links_changed)
        self.links_panel.save.connect(self._save_links)
        self.links_panel.update_map.connect(self._update_map)
        self.map_maker.done.connect(self._map_done)
        self.panel.changed.connect(self._room_changed)
        self.panel.save.connect(self._save_room)
        self.panel.timeline_picked.connect(self._pick_timeline)
        self.panel.template_picked.connect(self._save_template)
        self.panel.message.connect(self._say)
        self.panel.tab_changed.connect(self._overlay)
        self.panel.objects.level = lambda: self.canvas.info and self.canvas.info["level"]
        for tab in (self.panel.objects, self.panel.sounds):
            tab.centre = self.canvas.middle
            tab.redraw.connect(self.canvas.update)
            tab.show_place.connect(self.canvas.look_at)
        for keys, forward in (("Ctrl+Z", False), ("Ctrl+Y", True), ("Ctrl+Shift+Z", True)):
            QShortcut(QKeySequence(keys), self).activated.connect(lambda f=forward: self._step_back(f))
        self.save_button.clicked.connect(self._save_room)
        self.send_button.clicked.connect(self._send)
        self.batch_button.clicked.connect(self._send_batch)
        self.region_button.clicked.connect(self._open_region)
        self.pipe_box.toggled.connect(self._pipes)
        self.move_box.toggled.connect(self._move)
        self.top_box.toggled.connect(self._on_top)
        self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, settings["on_top"])

        self.undo_keys, self.undo_checked = None if level_path else UndoKeys(settings["rained_dir"]), 0
        self.undo_ask = False
        self.timer = QTimer(self)
        self.timer.setTimerType(Qt.TimerType.PreciseTimer)
        self.timer.timeout.connect(self._tick)
        self.timer.start(8)
        self.worker.start()

    def _tick(self):
        """Pick up whatever the worker has produced."""
        self._check_undo()
        self._send_tick()
        self._show_progress()
        if time.time() - self.projects_checked > 3 and not self.sender:
            self._count_changed()
        if time.time() - self.room_checked > 2:
            self.room_checked = time.time()
            if self.room and self.room.refresh():
                self._room_changed()
            if self.links_button.isChecked():
                self._show_links()          # the mod's files may have changed
            self._show_region()
        if self.note and time.time() > self.note:
            self.note = 0
            self.status.setText(self.worker_status)
            self.status.setToolTip(self.worker_status)
        while True:
            try:
                kind, value = self.worker.out.get_nowait()
            except queue.Empty:
                return
            if kind == "status":
                self.worker_status = value
                if not self.note:
                    self.status.setText(value)
                    self.status.setToolTip(value)
            elif kind == "picture":
                self.canvas.info = value
                self.canvas.update()
                if not self.room or value["level"].name != self.room.room:
                    self._new_room(value["level"].name)
                if (value["index"], len(value["level"].cameras)) != (self.panel.camera, self.panel.cameras):
                    self.panel.show_room(self.room, value["index"], len(value["level"].cameras))
                if self.links_button.isChecked() and (value["level"].name, value["version"]) != self.links_version:
                    self._show_links()
            elif kind == "sent":
                self._sent(*value)
            elif kind == "real":
                self.canvas.real = value
                self.canvas.update()
            elif kind == "view":
                self.canvas.editor = value
                if self.canvas.mode == Canvas.FOLLOW:
                    self.canvas._moved()

    def _check_undo(self):
        """After an undo or redo in Rained, ask the script there for a fresh copy of the level."""
        now = time.time()
        if not self.undo_keys or now - self.undo_checked < 0.015:
            return
        self.undo_checked = now
        self.undo_ask = self.undo_keys.check(now) or self.undo_ask
        if self.undo_ask:
            try:
                with open(os.path.join(LIVE, "refresh.txt"), "w") as f:
                    f.write(f"{now:.3f} END")
                self.undo_ask = False
            except OSError:
                pass        # the script is reading it right now, so try again next time

    def _palette(self, value):
        if self.room:
            self.room.set("Palette", value)
            self._room_changed()
        else:
            self.settings["palette"] = value
            self.worker.look = Look(palette=value)

    def _panel_shown(self, _):
        # also called when the window is minimised, so ask whether the panel itself was closed
        self.panel_button.setChecked(not self.panel.isHidden())
        self.links_button.setChecked(not self.links_panel.isHidden())
        self._overlay()

    def _overlay(self):
        """Let the open tab of the settings panel draw on the picture."""
        self.canvas.overlay = None if self.panel.isHidden() else self.panel.overlay()
        self.canvas.grabbed = False
        self.canvas.update()

    def _step_back(self, forward):
        if self.room and not self.panel.isHidden() and self.room.step_back(forward):
            self._room_changed()

    def _open_panel(self, panel, on):
        """Open or close a panel. Only one is open at a time."""
        if on:
            (self.links_panel if panel is self.panel else self.panel).hide()
        panel.setVisible(on)
        if panel is self.links_panel:
            if on:
                self._show_links()
            else:
                self._links_changed()

    # ---- links between rooms ---------------------------------------------------------------------------------------

    def _say(self, text, tip=""):
        """Show a message in the status bar for a few seconds."""
        self.note = time.time() + 8
        self.status.setText(text)
        self.status.setToolTip(tip or text)

    def _show_links(self):
        """Bring the links panel in line with the room as it is now."""
        info = self.canvas.info
        if not info or not self.room:
            return
        level = info["level"]
        self.links_version = level.name, info["version"]
        links, exits = self._links_of_room()
        self.links_panel.show_room(links, level.name, exits)
        self._links_changed()

    def _links_of_room(self):
        """(links of the open room's region or None if no mod has the room, exits of the room as it is now)"""
        level, room, links = self.canvas.info["level"], self.room, None
        exits = roomlinks.level_exits(level, self.worker.renderer.follow)
        folder = os.path.basename(os.path.dirname(room.path)).lower() if room.path else ""
        if folder.endswith("-rooms"):
            key = roomsettings.mod_name(room.game_dir, room.path), folder[:-len("-rooms")]
            if key not in self.links:
                self.links[key] = roomlinks.RoomLinks(room.game_dir, *key)
            links = self.links[key]
            links.refresh()
            links.saw(level.name, exits, roomlinks.level_map(level))
            links.fit(level.name, exits)
        return links, exits

    def _open_region(self):
        if not self.region_window:
            self.region_window = RegionWindow()
        self.region_window.show()
        self.region_window.raise_()
        self.region_window.activateWindow()
        self._show_region()

    def _show_region(self):
        """Keep the region map up to date while it is open."""
        if not self.region_window or not self.region_window.isVisible() or not self.canvas.info or not self.room:
            return
        name, game = self.canvas.info["level"].name, self.settings["game_dir"]
        links, text = self._links_of_room()[0], ""
        if not links:           # the room isn't in a mod yet, but the rest of its region can be shown
            region = roomsender.region_of(name)
            if not game:
                text = "Rain World wasn't found. Click Save to room to choose its folder first."
            elif not roomsender.region_exists(game, region):
                text = f"{name} isn't named after a region, like su_fan1 is for Outskirts, so there's no map to show."
            else:
                mods = roomsender.mods_for(game, region)
                key = os.path.basename(mods[0]) if mods else "", region
                if key not in self.links:
                    self.links[key] = roomlinks.RoomLinks(game, *key)
                links = self.links[key]
                links.refresh()
        self.region_window.show_region(links, name, text)

    def _links_changed(self):
        """Put the exit numbers on the picture while the panel is open."""
        p, badges = self.links_panel, []
        if self.links_button.isChecked() and self.canvas.info:
            left, top = self.canvas.info["level"].border[:2]
            for i, e in enumerate(p.exits):
                x, y = e.spot
                badges.append(((x + left) * 20 + 10, (y + top) * 20 + 10, str(i + 1),
                               bool(p.links and p.links.target(p.room, i)), bool(p.links) and i == p.active))
        self._show_region()
        if badges != self.canvas.badges:
            self.canvas.badges = badges
            self.canvas.update()

    def _save_links(self, links=None):
        """Write the links to the mod's world file, then update the in-game map. Returns True if that worked."""
        links, title, b = links or self.links_panel.links, "Save room links", QMessageBox.StandardButton
        if links.changed_outside() and QMessageBox.question(
                self, title, f"Something else has changed {links.path} since you started.\n\nSave your links into it "
                             "anyway?", b.Yes | b.No, b.No) != b.Yes:
            return False
        problems = links.problems(self.links_panel.room if links is self.links_panel.links else None)
        if problems and QMessageBox.question(
                self, title, "Save these links? Until this is sorted out, the game may not load these rooms:\n\n"
                             + "\n".join("- " + p for p in problems), b.Yes | b.No, b.Yes) != b.Yes:
            return False
        try:
            names = links.save()
        except (OSError, ValueError) as e:
            QMessageBox.warning(self, title, f"Couldn't save the links:\n\n{e}")
            return False
        self._show_links()
        self._say("Saved the links of " + ", ".join(names) + ". Turn the mod off and on in Remix to use them.", links.path)
        if links.map_script():
            if problems:
                self._say("Saved the links, but not the in-game map: sort out the warnings first, then click Update "
                          "in-game map.")
            else:
                self._update_map(links)
        return True

    @staticmethod
    def _map_files(links):
        found = {}
        for f in glob.glob(os.path.join(glob.escape(os.path.dirname(links.map_path)), "*")):
            if os.path.basename(f).startswith(("map_", "new_rooms_")):
                with open(f, "rb") as file:
                    found[f] = file.read()
        return found

    def _update_map(self, links=None, first=""):
        """first: what to say before the result"""
        links = links or self.links_panel.links
        script = links.map_script() if links else None
        if script:
            self.map_was, self.map_first = (links, self._map_files(links)), first
            self._say(first + "Updating the in-game map...")
            self.map_maker.run([sys.executable, "--run-script", script] if FROZEN else
                               [sys.executable, "-X", "utf8", script], links.mod)

    def _map_done(self, worked, text):
        links, files = self.map_was
        if worked and self.map_first and self._map_files(links) == files:
            self._say(self.map_first + "Load the room again in the game to see it.", text)
        elif worked:
            self._say(self.map_first + "Updated the in-game map. Turn the mod off and on in Remix to use it.", text)
        else:
            QMessageBox.warning(self, "In-game map", "Everything else is saved, but make_map.py couldn't update the "
                                                     f"in-game map:\n\n{text}")
        if self.links_button.isChecked():
            self._show_links()
        if self.map_queue:
            self._update_map(*self.map_queue.pop(0))

    def _new_room(self, name):
        """Start from the settings the room has in the game. Unsaved changes to other rooms are remembered."""
        key = name, self.timelines.get(name)
        if key not in self.rooms:
            self.rooms[key] = roomsettings.RoomSettings(self.settings["game_dir"], name, self.settings["palette"], key[1])
        self.room = self.rooms[key]
        self.room.refresh()
        self._room_changed()
        self._overlay()

    def _reload_settings(self, name):
        """Read a room's settings again, for every slugcat that was looked at."""
        for (room, _), settings in self.rooms.items():
            if room == name:
                settings.reload()

    def _pick_timeline(self, name):
        """Edit the settings for one slugcat, or the normal ones."""
        self.timelines[self.room.room] = name
        self._new_room(self.room.room)

    def _save_template(self, name):
        """Put the room's settings into a region template in the mod."""
        room, title, b = self.room, "Save as template", QMessageBox.StandardButton
        path, short = room.template_path(name), name.split("_settingstemplate_")[-1].capitalize()
        region = room.room.split("_")[0].upper()
        if QMessageBox.question(
                self, title, f"Change the {short} template of {region}?\n\nEvery room in {region} that builds on it will change, "
                             "including the game's own rooms while your mod is on. Objects, sounds from one spot and fade "
                             f"palettes stay with this room.\n\nFile in your mod: {path}", b.Yes | b.No, b.No) != b.Yes:
            return
        try:
            room.save_template(name)
        except OSError as e:
            QMessageBox.warning(self, title, f"Couldn't save the template:\n\n{e}")
            return
        for other in self.rooms.values():
            other.reload()
        self._room_changed()
        self._say(f"Saved the {short} template of {region}. Click Save to room so that this room takes its settings from it.",
                  path)

    def _room_changed(self):
        """Show the room's settings everywhere."""
        room = self.room
        self.palette_box.blockSignals(True)
        self.palette_box.setValue(room.get("Palette"))
        self.palette_box.blockSignals(False)
        self.settings["palette"] = room.get("Palette")
        self.worker.look = Look(room)
        self.canvas.set_water(Settings(room))
        n = len(room.edits)
        for button in (self.save_button, self.panel.save_button):
            button.setEnabled(n > 0)
            button.setText(f"Save to room ({n})" if n else "Save to room")
            button.setToolTip("Unsaved: " + ", ".join(room.changed_words()) if n else "No unsaved changes")
        self.panel.show_room(room, self.panel.camera, self.panel.cameras)

    def _save_room(self):
        """Write the changes to the room's settings file in the mod. Returns True if that worked."""
        room, title = self.room, "Save room settings"
        if not self.settings["game_dir"]:
            folder = QFileDialog.getExistingDirectory(self, "Choose the Rain World folder")
            if not folder:
                return False
            if not os.path.isdir(roomsettings.mods_folder(folder)):
                QMessageBox.warning(self, title, "That isn't the Rain World folder: it has no mods folder inside.")
                return False
            self.settings["game_dir"] = os.path.normpath(folder)
            for r in self.rooms.values():
                r.game_dir = self.settings["game_dir"]
        room.reload()
        if not room.files:
            QMessageBox.information(self, title, f"No mod has a room called {room.room} yet.\n\nRender the room and copy "
                                                 "it into your mod first, then save its settings.")
            return False
        if len(room.files) > 1 and not room.chosen:
            names = [f"{roomsettings.mod_name(room.game_dir, f)}:  {f}" for f in room.files]
            choice, ok = QInputDialog.getItem(self, title, f"More than one mod has {room.room}. Save to:", names, 0, False)
            if not ok:
                return False
            room.choose(room.files[names.index(choice)])
        yes, no = QMessageBox.StandardButton.Yes, QMessageBox.StandardButton.No
        palette = room.edits.get("Palette")
        if palette is not None and not palette_path(self.settings["rained_dir"], room.game_dir, palette) \
                and QMessageBox.question(self, title, f"There is no palette {palette}, so the preview is showing palette 0 "
                                                      f"instead.\n\nSave {palette} anyway?", yes | no, no) != yes:
            return False
        who = PLAYER_NAMES.get(room.timeline, room.timeline)
        for_one = f" for {who}" if who else ""
        if not os.path.exists(room.path) and QMessageBox.question(
                self, title, f"{room.room} has no settings file{for_one} yet. Create this one?\n\n{room.path}",
                yes | no, yes) != yes:
            return False
        names, was = room.changed_words(), room.saved("Palette")
        try:
            room.save()
        except OSError as e:
            QMessageBox.warning(self, title, f"Couldn't save the settings:\n\n{e}")
            return False
        text = f"Saved to {room.room}{for_one}: " + ", ".join(
            f"palette {palette}" + (f" (was {was})" if was is not None else "") if n == "Palette" and palette is not None
            else n for n in names)
        others = [] if room.timeline else roomsettings.slugcat_versions(room.main)
        if others:
            text += ". Some slugcats use their own file instead: " + ", ".join(os.path.basename(f) for f in others)
        self.note = time.time() + 8
        self.status.setText(text)
        self.status.setToolTip(room.path)
        self._room_changed()
        return True

    # ---- sending the room to the mod ---------------------------------------------------------------------------------

    def _send_folder(self, name, room, agreed=False):
        """Where the room belongs, or None. Asks when it isn't in a mod yet, unless the user has agreed to that."""
        title, b = "Send to mod", QMessageBox.StandardButton
        game = self.settings["game_dir"]
        if not game:
            QMessageBox.information(self, title, "Rain World wasn't found. Click Save to room to choose its folder first.")
            return None
        room.reload()
        done = [f for f in room.files if os.path.isfile(f[:-len("_settings.txt")] + ".txt")]
        if done:
            if len(done) > 1 and not room.chosen:
                names = [f"{roomsettings.mod_name(game, f)}:  {os.path.dirname(f)}" for f in done]
                choice, ok = QInputDialog.getItem(self, title, f"More than one mod has {name}. Send to:", names, 0, False)
                if not ok:
                    return None
                room.choose(done[names.index(choice)])
            path = room.main if room.main in done else done[0]
            if roomlinks.file_exits(path[:-len("_settings.txt")] + ".txt") is None:
                QMessageBox.warning(self, title, f"The {name}.txt in your mod isn't a rendered room. It may be a Rained "
                                                 "project, so it won't be replaced. Move it somewhere else first:\n\n"
                                                 f"{os.path.dirname(path)}")
                return None
            return os.path.dirname(path)
        region = roomsender.region_of(name)
        if not roomsender.region_exists(game, region):
            QMessageBox.information(self, title, f"A room's name has to start with its region's code, like su_fan1 for "
                                                 f"Outskirts. There is no region for {name}, so save the level under "
                                                 "another name in Rained first.")
            return None
        mods = roomsender.mods_for(game, region)
        if not mods:
            QMessageBox.information(self, title, "You have no mod to put the room in yet.")
            return None
        mod = mods[0]
        if len(mods) > 1:
            names = [os.path.basename(m) for m in mods]
            choice, ok = QInputDialog.getItem(self, title, f"{name} is new. Which mod should it go in?", names, 0, False)
            if not ok:
                return None
            mod = mods[names.index(choice)]
        elif not agreed and QMessageBox.question(self, title, f"{name} is new. Add it to {os.path.basename(mod)}?", b.Yes | b.No,
                                  b.Yes) != b.Yes:
            return None
        return os.path.join(mod, "world", region + "-rooms")

    def _send(self):
        if self.sender:
            self.batch.clear()
            self.sender.cancel()
        elif self.send_wait:
            self._send_over()
        elif self.canvas.info and self.room:
            name = self.canvas.info["level"].name
            folder = self._send_folder(name, self.room)
            if folder:
                self.send_wait, self.send_what = time.time(), (name, folder)

    def _send_tick(self):
        if self.sender:
            place = f" {self.batch_total - len(self.batch)}/{self.batch_total}" if self.batch_total else ""
            self.send_button.setText(f"Cancel sending{place} ({time.time() - self.send_start:.0f} s)")
        elif self.send_wait:
            self._send_begin()

    def _show_progress(self):
        """Keep the green line up to date while rooms are being sent."""
        if self.sender:
            part, what = self.sender.progress.part(), f"Rendering {self.sender.room} for your mod"
            if self.batch_total:
                part = (self.batch_total - len(self.batch) - 1 + part) / self.batch_total
                what = f"Sending {self.batch_total} rooms"
        else:
            part, what = None, ""
        self.line.show_part(part, what)

    def _send_begin(self):
        """Start once the latest edits have arrived as a full copy of the level."""
        worker, (name, folder) = self.worker, self.send_what
        level, source = worker.level, worker.source
        if level.name != name:
            self._send_over("Not sent: another room was opened.")
            return
        problem = "Rained is still busy with the level"
        if source and time.time() - max(self.send_wait, worker.last_change) > 0.3:
            target = os.path.join(LIVE, "send", roomsender.NAME)
            try:
                os.makedirs(os.path.dirname(target), exist_ok=True)
                shutil.copyfile(source, target + ".txt")
                Image.fromarray(level.light_image * 255).convert("RGBA").save(target + ".png")
            except OSError as e:
                problem = e
            else:
                worker.sending = True
                worker._stop_real()
                self.batch_button.hide()
                self.send_start = time.time()
                mod = roomsettings.mod_name(self.settings["game_dir"], folder)
                self.sender = roomsender.Sender(
                    self.settings["rained_dir"], worker.data_dir, target + ".txt", name, len(level.cameras), folder,
                    os.path.join(HERE, "previous", mod, name), lambda *result: worker.out.put(("sent", result)),
                    times=self.settings["render_times"])
                self.sender.start()
                self._say(f"Rendering {name} for {mod}...")
                return
        if time.time() - self.send_wait > 10:
            self._send_over(f"Not sent: {problem}. Try again.")

    def _projects(self):
        """The saved levels next to the one that is open."""
        path, game = self.worker.level_path, self.settings["game_dir"]
        self.projects_checked = time.time()
        return self.projects.look(os.path.dirname(path), game) if path and game else []

    def _count_changed(self):
        n = sum(r.state == "changed" for r in self._projects())
        self.batch_button.setText(f"Send changed ({n})" if n else "Send changed")

    def _send_batch(self):
        """Let the user pick from the saved levels, then send them one by one."""
        title, rooms = "Send rooms to mod", self._projects()
        if self.sender or self.send_wait:
            return
        if not rooms:
            QMessageBox.information(self, title, "There are no saved rooms to send. This looks in the folder of the level "
                                                 "that is open in Rained, for rooms named after a region, like su_fan1.")
            return
        dialog = SendDialog(self, rooms)
        if dialog.exec() != SendDialog.DialogCode.Accepted:
            return
        self.batch, self.batch_done, self.batch_failed = [], [], {}
        for project in dialog.chosen():
            room = self.rooms.get((project.name, None)) or roomsettings.RoomSettings(self.settings["game_dir"], project.name)
            folder = self._send_folder(project.name, room, True)
            if folder:
                self.batch.append((project, folder))
        self.batch_total = len(self.batch)
        if self.batch:
            self.worker.sending = True
            self.worker._stop_real()
            self.batch_button.hide()
            self._send_next()

    def _send_next(self):
        project, folder = self.batch.pop(0)
        target = os.path.join(LIVE, "send", roomsender.NAME) + ".txt"
        os.makedirs(os.path.dirname(target), exist_ok=True)
        mod = roomsettings.mod_name(self.settings["game_dir"], folder)
        self.send_start = time.time()
        self.sender = roomsender.Sender(
            self.settings["rained_dir"], self.worker.data_dir, target, project.name, None, folder,
            os.path.join(HERE, "previous", mod, project.name), lambda *result: self.worker.out.put(("sent", result)),
            project.path, self.settings["render_times"])
        self.sender.start()
        self._say(f"Rendering {project.name} for {mod}...")

    def _batch_sent(self, problem):
        """One of several rooms is in the mod, or failed. Go on with the next, or sum up."""
        name, folder = self.sender.room, self.sender.folder
        if not problem:
            self.batch_done.append((name, folder))
            self._reload_settings(name)
        elif problem != "Cancelled":
            self.batch_failed[name] = problem
        if self.batch:
            self._send_next()
            return
        done, failed, total = self.batch_done, self.batch_failed, self.batch_total
        self.batch_total = 0
        names = ", ".join(n for n, _ in done)
        first = f"Sent {names}. " if done else ""
        if len(done) + len(failed) < total:
            first = f"Cancelled. {first or 'Nothing in the mod was changed. '}"
        self._send_over(first + "Load the rooms again in the game to see them." if done else first or "Not sent.")
        notes = [f"{n} wasn't sent, and the copy in your mod is as it was. {p}" for n, p in failed.items()]
        self.map_queue = []
        for folder in dict.fromkeys(f for _, f in done):
            region = os.path.basename(folder).lower()
            if not region.endswith("-rooms"):
                continue
            key = roomsettings.mod_name(self.settings["game_dir"], folder), region[:-len("-rooms")]
            if key not in self.links:
                self.links[key] = roomlinks.RoomLinks(self.settings["game_dir"], *key)
            links = self.links[key]
            links.refresh()
            loose = [n for n, f in done if f == folder and not any(
                e != roomlinks.CLOSED for e in links.links.get(n.upper(), [])) and links.exits_in_file(n)]
            notes += [f"{n} isn't linked to any room yet. Open it in Rained, then use Room links." for n in loose]
            problems = links.problems()
            notes += problems
            if links.changes():
                notes.append("There are unsaved links. Click Save links in Room links.")
            elif not problems and links.map_script():
                self.map_queue.append((links, first))
        if self.canvas.info and self.room:
            self._room_changed()
            self._show_links()
        if self.map_queue:
            self._update_map(*self.map_queue.pop(0))
        if notes:
            QMessageBox.warning(self, "Send rooms to mod", (first + "\n\n" if first else "") + "\n".join(
                "- " + n for n in notes))

    def _send_over(self, text="Cancelled. Nothing in the mod was changed."):
        self.sender, self.send_wait, self.worker.sending = None, 0, False
        self.worker.real_done = None
        self.send_button.setText("Send to mod")
        self.batch_button.show()
        self._count_changed()
        self._say(text)

    def _sent(self, problem, exits):
        """The render is in the mod, or it failed."""
        if not self.sender:
            return
        name, folder = self.sender.room, self.sender.folder
        if not problem:
            self.settings["render_times"] = self.sender.progress.times
            if not self.batch:
                self.line.finish()
            try:
                self.projects.remember(folder, name, self.sender.mark)
            except OSError:
                pass                # then it goes by the time it was saved
        if self.batch_total:
            self._batch_sent(problem)
            return
        if problem:
            self._send_over()
            if problem != "Cancelled":
                self._say("Not sent.")
                QMessageBox.warning(self, "Send to mod", f"{name} wasn't sent, and your mod is as it was.\n\n{problem}")
            return
        first = f"Sent {name} to {roomsettings.mod_name(self.settings['game_dir'], folder)}. "
        self._send_over(first + "Load the room again in the game to see it.")
        self._reload_settings(name)
        if not self.room or self.room.room != name:
            return
        self._room_changed()
        self._show_links()
        links = self.links_panel.links
        if not links:
            return
        entry = links.links.get(name.upper(), [])
        if links.changes() or links.problems(name):
            self.links_button.setChecked(True)
            self._say(first + "Its links need another look: check them and click Save links.")
        elif not any(e != roomlinks.CLOSED for e in entry):
            if entry:
                self.links_button.setChecked(True)
                self._say(first + "It isn't linked to any room yet. Choose where its exits lead, then save.")
        else:
            self._update_map(links, first)

    def _pipes(self, on):
        self.settings["pipes"] = self.worker.pipes = on

    def _count_fps(self):
        drawn, now = self.canvas.drawn, time.perf_counter()
        before, then = self.fps_seen
        self.fps_seen = drawn, now
        self.fps.setText(f"{round((drawn - before) / (now - then))} fps")
        if self.canvas.by_gpu() and os.path.exists(self.gpu_mark):
            if self.canvas.gpu.frames > 2:
                self._forget_trying()
            else:
                self.canvas.update()        # the first room can take minutes, so find out now whether the card works

    def _move(self, on):
        self.settings["moving"] = on
        self.canvas.set_moving(on)

    GPU_TIP = "Let the graphics card draw the picture. Water then moves as smoothly as your screen can show it."

    def _gpu(self, on):
        self.settings["gpu"] = on
        self._use_gpu(on)

    def _use_gpu(self, on):
        if on:
            os.makedirs(LIVE, exist_ok=True)
            open(self.gpu_mark, "w").close()
        reason = self.canvas.use_gpu(on)
        if reason:
            self._gpu_failed(reason)
            return
        if not on:
            self._forget_trying()
        self._tick_gpu(on)
        self.gpu_box.setToolTip(self.GPU_TIP)

    def _gpu_failed(self, reason):
        """The processor draws now. The setting stays, so the next start tries the card again."""
        self._forget_trying()
        self._tick_gpu(False)
        self.gpu_box.setToolTip(f"{self.GPU_TIP}\n\nIt is off because {reason}.")

    def _tick_gpu(self, on):
        self.gpu_box.blockSignals(True)
        self.gpu_box.setChecked(on)
        self.gpu_box.blockSignals(False)

    def _forget_trying(self):
        try:
            os.remove(self.gpu_mark)
        except OSError:
            pass

    def _real(self, on):
        self.settings["real_render"] = self.worker.real_on = on

    def _on_top(self, on):
        self.settings["on_top"] = on
        self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, on)
        self.show()

    def closeEvent(self, e):
        unsaved = [r for r in self.rooms.values() if r.edits and r.files]
        if unsaved:
            b = QMessageBox.StandardButton
            answer = QMessageBox.question(
                self, "Unsaved room settings", "Save the changed settings before closing?\n\n" + "\n".join(
                    f"{r.room}{f' ({r.timeline})' if r.timeline else ''}: {', '.join(r.changed_words())}" for r in unsaved), b.Save | b.Discard | b.Cancel, b.Save)
            if answer == b.Save:
                for self.room in unsaved:
                    if not self._save_room():
                        e.ignore()
                        return
            elif answer != b.Discard:
                e.ignore()
                return
        unsaved = [k for k in self.links.values() if k.touched and k.changes()]
        if unsaved:
            b = QMessageBox.StandardButton
            answer = QMessageBox.question(
                self, "Unsaved room links", "Save the changed links before closing?\n\n" + "\n".join(
                    ", ".join(k.changes()) for k in unsaved), b.Save | b.Discard | b.Cancel, b.Save)
            if answer == b.Cancel or answer == b.Save and not all([self._save_links(k) for k in unsaved]):
                e.ignore()
                return
        if self.region_window:
            self.region_window.close()
        self.batch.clear()
        if self.sender:
            self.sender.cancel()
            self.sender.join(5)
        if self.map_maker.state() != self.map_maker.ProcessState.NotRunning:
            self.map_maker.waitForFinished(30000)
        self.settings["panel"] = self.panel_button.isChecked()
        self.settings["links_panel"] = self.links_button.isChecked()
        self.timer.stop()
        self._forget_trying()
        self.settings["view"] = self.canvas.mode
        self.worker.stop.set()
        self.worker.join(3)
        try:
            os.remove(os.path.join(LIVE, "viewer.on"))
        except OSError:
            pass
        with open(SETTINGS, "w", encoding="utf-8") as f:
            json.dump(self.settings, f, indent=2)
        super().closeEvent(e)


def main():
    if FROZEN:
        # Rained must not pick up the .exe's own libraries when it is started from here
        ctypes.windll.kernel32.SetDllDirectoryW(None)
    app = QApplication(sys.argv[:1])
    settings = load_settings()
    while not os.path.isfile(os.path.join(settings["rained_dir"], "Rained.exe")):
        QMessageBox.information(None, "Rained visualiser", "Please choose the folder that contains Rained.exe.")
        folder = QFileDialog.getExistingDirectory(None, "Rained folder")
        if not folder:
            return 1
        settings["rained_dir"] = os.path.normpath(folder)
    path = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else None
    if not path and install_script(settings["rained_dir"]):
        print("Added the live link to Rained. If Rained is open, click Tools > Reload Scripts there.")
    window = Window(settings, path)
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
