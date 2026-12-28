"""A small map of another room with its exits numbered, so a link can be made by clicking the pipe."""
import numpy as np
from PyQt6.QtCore import QEvent, QPointF, QRectF, Qt, pyqtSignal
from PyQt6.QtGui import QColor, QImage, QPainter, QPen
from PyQt6.QtWidgets import QToolTip, QWidget

import roomlinks

LINKED, FREE, TAKEN = QColor(255, 210, 60), QColor(235, 235, 235), QColor(95, 95, 100)
COLOURS = np.zeros((6, 3), np.uint8)
COLOURS[roomlinks.AIR] = 104, 108, 118
COLOURS[roomlinks.SOLID] = 26, 27, 31
COLOURS[roomlinks.SLOPE] = 62, 64, 71
COLOURS[roomlinks.WALL] = 78, 81, 89
COLOURS[roomlinks.POLE] = 150, 153, 162
COLOURS[roomlinks.PIPE] = 150, 92, 72
TITLE, SPOT, TALLEST = 22, 20, 260


def crop(tiles, exits):
    """A picture of a room without the solid rock around it: (tiles left out on the left, at the top, QImage)"""
    h, w = tiles.shape
    ys, xs = np.nonzero(tiles != roomlinks.SOLID)
    xs, ys = [*xs, *(e.spot[0] for e in exits)] or [0, w - 1], [*ys, *(e.spot[1] for e in exits)] or [0, h - 1]
    left, top = int(max(0, min(xs) - 2)), int(max(0, min(ys) - 2))
    rgb = np.ascontiguousarray(COLOURS[tiles[top:min(h, max(ys) + 3), left:min(w, max(xs) + 3)]])
    image = QImage(rgb.data, rgb.shape[1], rgb.shape[0], rgb.shape[1] * 3, QImage.Format.Format_RGB888)
    return left, top, image.copy()      # the copy owns its pixels


def draw_spot(painter, centre, text, colour, size=22, ring=False):
    """One numbered exit."""
    spot = QRectF(0, 0, size, size)
    spot.moveCenter(centre)
    painter.setPen(QPen(QColor(255, 255, 255), 3) if ring else QColor(0, 0, 0))
    painter.setBrush(colour)
    painter.drawEllipse(spot)
    painter.setPen(QColor(0, 0, 0))
    painter.drawText(spot, Qt.AlignmentFlag.AlignCenter, text)


class RoomMap(QWidget):
    picked = pyqtSignal(str, int)       # room, exit number from 0

    def __init__(self, room):
        """Shows roomlinks.RoomLinks.layout(room)"""
        super().__init__()
        self.room, self.tiles, self.exits, self.states, self.over = room, None, [], [], None
        self.setMouseTracking(True)

    def show_exits(self, tiles, exits, states):
        """tiles: roomlinks.file_map, or None if there's no picture. states: (kind, tooltip) of each exit"""
        self.exits, self.states = exits, states
        if tiles is not self.tiles:
            self.tiles = tiles
            if tiles is not None:
                self.left, self.top, self.image = crop(tiles, exits)
        self._fit()
        self.update()

    def _fit(self):
        if self.tiles is None:
            height = TITLE + 36
        else:
            self.scale = min(self.width() / self.image.width(), TALLEST / self.image.height())
            height = TITLE + round(self.image.height() * self.scale)
        if height != self.height():
            self.setFixedHeight(height)

    def resizeEvent(self, _):
        self._fit()

    def spot(self, i):
        x, y = self.exits[i].spot
        # keep the numbers of exits at the very edge whole
        return QPointF(min(max((x - self.left + .5) * self.scale + self._indent(), SPOT / 2 + 1),
                           self.width() - SPOT / 2 - 1),
                       min(max((y - self.top + .5) * self.scale + TITLE, TITLE + SPOT / 2), self.height() - SPOT / 2 - 1))

    def _indent(self):
        return (self.width() - self.image.width() * self.scale) / 2

    def at(self, place):
        """The exit under the mouse, or None."""
        if self.tiles is None:
            return None
        near = [(d.x() ** 2 + d.y() ** 2, i) for i in range(len(self.exits)) for d in [self.spot(i) - place]]
        distance, i = min(near, default=(1e9, None))
        return i if distance <= (SPOT / 2 + 3) ** 2 else None

    def paintEvent(self, _):
        painter = QPainter(self)
        font = painter.font()
        font.setBold(True)
        painter.setFont(font)
        painter.setPen(self.palette().windowText().color())
        painter.drawText(QRectF(0, 0, self.width(), TITLE), Qt.AlignmentFlag.AlignVCenter, self.room)
        if self.tiles is None:
            font.setBold(False)
            painter.setFont(font)
            painter.drawText(QRectF(0, TITLE, self.width(), 36), Qt.TextFlag.TextWordWrap,
                             "The copy in your mod has other exits. Open the room in Rained once to see its map here.")
            return
        painter.drawImage(QRectF(self._indent(), TITLE, self.image.width() * self.scale,
                                 self.image.height() * self.scale), self.image)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        for i, (kind, _) in enumerate(self.states):
            draw_spot(painter, self.spot(i), str(i + 1), {"linked": LINKED, "free": FREE}.get(kind, TAKEN), SPOT,
                      i == self.over and kind == "free")

    def mouseMoveEvent(self, e):
        over = self.at(e.position())
        if over != self.over:
            self.over = over
            self.setCursor(Qt.CursorShape.PointingHandCursor if over is not None and self.states[over][0] == "free"
                           else Qt.CursorShape.ArrowCursor)
            self.update()

    def leaveEvent(self, _):
        self.over = None
        self.update()

    def mousePressEvent(self, e):
        i = self.at(e.position())
        if e.button() == Qt.MouseButton.LeftButton and i is not None and self.states[i][0] == "free":
            self.picked.emit(self.room, i)

    def event(self, e):
        if e.type() == QEvent.Type.ToolTip:
            i = self.at(QPointF(e.pos()))
            QToolTip.showText(e.globalPos(), self.states[i][1] if i is not None else "", self)
            return True
        return super().event(e)
