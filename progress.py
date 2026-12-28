"""How far a render is, and the green line that shows it.

Rained only says when it starts and when each camera is done. In between it goes by how long earlier renders took.
"""
import math
import subprocess
import time

from PyQt6.QtCore import QRectF
from PyQt6.QtGui import QColor, QPainter
from PyQt6.QtWidgets import QWidget

TIMES = [5.0, 15.0]         # seconds to start up, and for each camera, until a render has been timed on this PC


class Progress:
    """One render. Fed by the thread that runs it, and read by the window."""

    def __init__(self, times):
        self.times, self.cameras, self.done = list(times), 0, 0         # done: finished steps, the first is starting up

    def start(self, cameras):
        self.step, self.cameras = time.time(), cameras

    def _next(self, now):
        # a step that took much longer or shorter than expected only counts partly, as the PC may have been busy
        took, i = now - self.step, min(self.done, 1)
        self.times[i] = self.times[i] * 0.5 + min(took, self.times[i] * 4) * 0.5
        self.done, self.step = self.done + 1, now

    def heard(self, line):
        """A line Rained printed."""
        now = time.time()
        if line.startswith(b"Finished "):
            if not self.done:
                self._next(now)
            self._next(now)
        elif not self.done and line.strip() and not line.startswith(b"Initializing"):
            self._next(now)

    def part(self):
        """0 to 1. Slows down near the end of a step instead of running past it."""
        if not self.cameras:
            return 0.0
        start, camera = self.times
        whole = start + camera * self.cameras
        expected = camera if self.done else start
        x = (time.time() - self.step) / expected
        x = x if x < 0.7 else 1 - 0.3 * math.exp(-(x - 0.7) / 0.3)
        before = start + camera * (self.done - 1) if self.done else 0
        return min(0.99, (before + expected * x) / whole)


def render(command, folder, progress, started):
    """Run Rained's renderer until it is done. started(process) can keep it for cancelling. Returns its exit code."""
    process = subprocess.Popen(
        command, cwd=folder, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        creationflags=subprocess.CREATE_NO_WINDOW | subprocess.BELOW_NORMAL_PRIORITY_CLASS)
    started(process)
    with process.stdout:
        for line in process.stdout:
            progress.heard(line)
    return process.wait()


class ProgressLine(QWidget):
    """A thin green line. It always takes up its space, so nothing moves when a render starts."""
    HEIGHT, GREEN = 4, QColor(76, 201, 96)

    def __init__(self):
        super().__init__()
        self.setFixedHeight(self.HEIGHT)
        self.part, self.until = None, 0

    def show_part(self, part, what=""):
        """part: 0 to 1, or None when nothing is rendering."""
        if part is None and time.time() < self.until:
            return                      # leave the full line up for a moment
        part = part if part is None else round(part, 3)
        if part != self.part:
            self.part = part
            self.setToolTip(f"{what}: about {part * 100:.0f}%" if part is not None else "")
            self.update()

    def finish(self):
        self.show_part(1.0, "Done")
        self.until = time.time() + 0.6

    def paintEvent(self, _):
        if self.part is not None:
            painter = QPainter(self)
            painter.fillRect(self.rect(), QColor(45, 60, 48))
            painter.fillRect(QRectF(0, 0, self.width() * self.part, self.height()), self.GREEN)
