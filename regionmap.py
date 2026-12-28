"""A window with every room of the region, drawn like the small maps in the room links panel, and how they are linked."""
import os
import time

from PyQt6.QtCore import QPointF, QRectF, Qt, QTimer
from PyQt6.QtGui import QColor, QPainter, QPen
from PyQt6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QToolTip, QVBoxLayout, QWidget

import roomlinks
from roommap import FREE, LINKED, crop, draw_spot

UNITS = 2.0         # map position units for each tile. Fewer would make the rooms overlap more
GAP = 5             # tiles to keep between rooms
BACK, LINE, OWN_LINE, NAME = QColor(12, 13, 16), QColor(122, 150, 186), QColor(255, 210, 60), QColor(205, 208, 215)


def positions(links):
    """{room: (x, y)} middles of the rooms in tiles, y down, from the game's map and then the mod's."""
    found = {}
    name = f"map_{links.region}.txt"
    for path in (os.path.join(links.game, "world", links.region, name),
                 os.path.join(links.mod, "world", links.region, name), links.map_path):
        for line in roomlinks.read(path).splitlines():
            room, _, rest = line.replace("[ADD]", "").partition(": ")
            p = rest.split("><")
            if len(p) >= 5 and not room.startswith("["):
                try:        # the second pair is where the dev tools show the room, with less overlap than on the map
                    found[room.strip().upper()] = float(p[2]) / UNITS, -float(p[3]) / UNITS
                except ValueError:
                    pass
    return found


def overlap(a, b, gap=GAP):
    """How far two boxes [x, y, w, h] reach into each other, across and down. Both are above 0 if they overlap."""
    return (min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0]) + gap, min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1]) + gap)


def spread(boxes):
    """Push overlapping boxes apart, each time the short way."""
    for _ in range(400):
        calm = True
        for i, a in enumerate(boxes):
            for b in boxes[i + 1:]:
                x, y = overlap(a, b)
                if x > 0.01 and y > 0.01:
                    calm, k, by = False, int(y < x), min(x, y) / 2 + 0.05
                    sign = 1 if a[k] + a[k + 2] / 2 <= b[k] + b[k + 2] / 2 else -1
                    a[k] -= by * sign
                    b[k] += by * sign
        if calm:
            break


def free_spot(box, boxes):
    """Move a box to the closest place where it is clear of the others."""
    x, y = box[:2]
    for r in range(0, 2000, 4):
        ring = [(d, e) for d in range(-r, r + 1, 4) for e in ((-r, r) if abs(d) < r else range(-r, r + 1, 4))]
        for dx, dy in sorted(ring, key=lambda p: p[0] ** 2 + p[1] ** 2):
            box[:2] = x + dx, y + dy
            if not any(min(overlap(box, b)) > 0 for b in boxes):
                return


class Room:
    """One room on the map. left, top: what was cropped off; box: where it is, in tiles"""

    def __init__(self, name, exits, tiles, matches):
        self.name, self.exits, self.tiles, self.matches = name, exits, tiles, matches
        self.left, self.top, self.image = crop(tiles, exits)
        self.size = tiles.shape[1], tiles.shape[0]
        self.box = [0.0, 0.0, self.image.width(), self.image.height()]

    def put(self, middle):
        """Place it by the middle of the whole room."""
        self.box[:2] = middle[0] - self.size[0] / 2 + self.left, middle[1] - self.size[1] / 2 + self.top

    def tile(self, spot):
        return QPointF(self.box[0] + spot[0] - self.left + .5, self.box[1] + spot[1] - self.top + .5)


def arrange(rooms, links):
    """Give every room its place. Ones the map doesn't have yet go next to a room they are linked to."""
    known, placed, left = positions(links), [], []
    for r in rooms.values():
        if r.name in known:
            r.put(known[r.name])
            placed.append(r)
        else:
            left.append(r)
    spread([r.box for r in placed])
    while left:
        done = {r.name: r for r in placed}
        room, other = next(((r, done[o]) for r in left for o in links.links.get(r.name, []) if o in done), (left[0], None))
        if other:
            theirs, x, y = links.links.get(other.name, []), other.box[0] + other.box[2] / 2, other.box[1] + other.box[3]
            if other.matches and room.name in theirs:
                spot = other.tile(other.exits[theirs.index(room.name)].end)
                x, y = spot.x(), spot.y()
                x += (GAP + room.box[2] / 2) * (1 if x > other.box[0] + other.box[2] / 2 else -1)
            room.box[:2] = x - room.box[2] / 2, y - room.box[3] / 2
        elif placed:
            room.box[:2] = min(r.box[0] for r in placed), max(r.box[1] + r.box[3] for r in placed) + 4 * GAP
        free_spot(room.box, [r.box for r in placed])
        placed.append(room)
        left.remove(room)


class RegionView(QWidget):
    """The picture. Drag to move, scroll to zoom."""

    def __init__(self):
        super().__init__()
        self.setMinimumSize(320, 220)
        self.setMouseTracking(True)
        self.setAttribute(Qt.WidgetAttribute.WA_OpaquePaintEvent)
        self.rooms, self.lines, self.own, self.current, self.text = {}, [], set(), "", ""
        self.x = self.y = 0.0
        self.scale, self.fitted, self.drag, self.over = 1.0, True, None, None

    def show_rooms(self, rooms, links, own):
        """links: {room: where its exits lead}"""
        self.rooms, self.links, self.own, self.lines, seen = rooms, links, own, [], set()
        self.over = rooms.get(self.over.name) if self.over else None
        for r in rooms.values():
            for i, name in enumerate(links.get(r.name, [])):
                other = rooms.get(name)
                if other and (other.name, r.name) not in seen:
                    seen.add((r.name, other.name))
                    back = links.get(other.name, [])
                    self.lines.append((r, self._end(r, i), other,
                                       self._end(other, back.index(r.name) if r.name in back else None)))
        if self.fitted:
            self.fit()
        self.update()

    @staticmethod
    def _end(room, i):
        if room.matches and i is not None and i < len(room.exits):
            return room.tile(room.exits[i].end)
        return QPointF(room.box[0] + room.box[2] / 2, room.box[1] + room.box[3] / 2)

    def _look_at(self, x, y, w, h):
        self.scale = max(0.05, min(self.width() / max(w, 1), self.height() / max(h, 1), 12))
        self.x, self.y = x + w / 2 - self.width() / self.scale / 2, y + h / 2 - self.height() / self.scale / 2
        self.update()

    def fit(self):
        """Show the whole region."""
        self.fitted = True
        if self.rooms:
            boxes = [r.box for r in self.rooms.values()]
            x, y = min(b[0] for b in boxes) - 10, min(b[1] for b in boxes) - 25
            self._look_at(x, y, max(b[0] + b[2] for b in boxes) + 10 - x, max(b[1] + b[3] for b in boxes) + 10 - y)

    def show_room(self, name):
        """Zoom in on a room and what is around it."""
        if name in self.rooms:
            x, y, w, h = self.rooms[name].box
            self.fitted = False
            self._look_at(x - w * .6, y - h * .6, w * 2.2, h * 2.2)

    def resizeEvent(self, _):
        if self.fitted:
            self.fit()

    def _on_screen(self, p):
        return QPointF((p.x() - self.x) * self.scale, (p.y() - self.y) * self.scale)

    def _rect(self, room):
        x, y, w, h = room.box
        return QRectF((x - self.x) * self.scale, (y - self.y) * self.scale, w * self.scale, h * self.scale)

    def at(self, place):
        """The room under the mouse, or None."""
        return next((r for r in self.rooms.values() if self._rect(r).contains(place)), None)

    def paintEvent(self, _):
        painter = QPainter(self)
        painter.fillRect(self.rect(), BACK)
        if not self.rooms:
            painter.setPen(NAME)
            painter.drawText(QRectF(self.rect()).adjusted(20, 20, -20, -20),
                             Qt.AlignmentFlag.AlignCenter | Qt.TextFlag.TextWordWrap, self.text)
            return
        seen = QRectF(self.rect())
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, self.scale < 1)
        visible = [(r, rect) for r in self.rooms.values() if (rect := self._rect(r)).intersects(seen)]
        for r, rect in visible:
            painter.drawImage(rect, r.image)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        for a, start, b, end in self.lines:
            near = self.over in (a, b)
            colour = QColor(OWN_LINE if a.name in self.own or b.name in self.own else LINE)
            colour.setAlpha(255 if near else 60 if self.over else 190)
            painter.setPen(QPen(colour, 3 if near else 1.6))
            painter.drawLine(self._on_screen(start), self._on_screen(end))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        for r, rect in visible:
            if r.name == self.current or r is self.over:
                painter.setPen(QPen(OWN_LINE if r.name == self.current else QColor(255, 255, 255), 2))
                painter.drawRect(rect.adjusted(-2, -2, 2, 2))
        font = painter.font()
        font.setBold(True)
        painter.setFont(font)
        if self.scale >= 3:
            for r, _ in visible:
                leads = self.links.get(r.name, []) if r.matches else []
                for i, name in enumerate(leads):
                    draw_spot(painter, self._on_screen(r.tile(r.exits[i].spot)), str(i + 1),
                              FREE if name == roomlinks.CLOSED else LINKED, 20)
        font.setPointSizeF(max(6.5, min(10.0, 5 + self.scale * 3)))
        painter.setFont(font)
        for r, rect in visible:
            width = painter.fontMetrics().horizontalAdvance(r.name)
            if width <= rect.width() + 14 or r.name == self.current or r is self.over:
                painter.setPen(OWN_LINE if r.name in self.own else NAME)
                painter.drawText(QPointF(rect.center().x() - width / 2, rect.top() - 4), r.name)

    def mousePressEvent(self, e):
        self.drag = e.position()

    def mouseReleaseEvent(self, _):
        self.drag = None

    def mouseMoveEvent(self, e):
        if self.drag is not None:
            d, self.drag, self.fitted = e.position() - self.drag, e.position(), False
            self.x, self.y = self.x - d.x() / self.scale, self.y - d.y() / self.scale
            self.update()
            return
        over = self.at(e.position())
        if over is not self.over:
            self.over = over
            QToolTip.showText(e.globalPosition().toPoint(), self.describe(over) if over else "", self)
            self.update()

    def describe(self, room):
        leads = self.links.get(room.name, [])
        return "\n".join([room.name + (" (open in Rained)" if room.name == self.current else "")] + [
            f"Exit {i + 1}: " + ("closed" if n == roomlinks.CLOSED else n) for i, n in enumerate(leads)])

    def leaveEvent(self, _):
        self.over = None
        self.update()

    def mouseDoubleClickEvent(self, e):
        room = self.at(e.position())
        if room:
            self.show_room(room.name)

    def wheelEvent(self, e):
        new = min(12.0, max(0.05, self.scale * 1.2 ** (e.angleDelta().y() / 120)))
        m, self.fitted = e.position(), False
        self.x += m.x() / self.scale - m.x() / new
        self.y += m.y() / self.scale - m.y() / new
        self.scale = new
        self.update()


class RegionWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Region map")
        self.resize(1000, 700)
        self.view, self.links, self.todo, self.pictures, self.shown = RegionView(), None, [], {}, None
        self.note = QLabel()
        whole, here = QPushButton("Whole region"), QPushButton("Open room")
        whole.clicked.connect(self.view.fit)
        here.setToolTip("Zoom in on the room that is open in Rained")
        here.clicked.connect(lambda: self.view.show_room(self.view.current))
        self.here = here
        row = QHBoxLayout()
        row.setContentsMargins(8, 5, 8, 6)
        row.addWidget(whole)
        row.addWidget(here)
        row.addWidget(self.note, 1)
        box = QVBoxLayout(self)
        box.setContentsMargins(0, 0, 0, 0)
        box.setSpacing(0)
        box.addWidget(self.view, 1)
        box.addLayout(row)
        self.reader = QTimer(self)
        self.reader.timeout.connect(self._read)

    def show_region(self, links, current, text=""):
        """links: roomlinks.RoomLinks, or None with a text that says why there is no map."""
        if links is not self.links:
            self.links, self.shown, self.view.rooms, self.view.over, self.view.fitted = links, None, {}, None, True
            self.reader.stop()
        self.view.text = text
        if self.view.current != current.upper():
            self.view.current = current.upper()
            self.view.update()
        if links is None:
            self.setWindowTitle("Region map")
            self.note.setText("")
            self.reader.stop()
            self.view.update()
            return
        self.setWindowTitle(f"Region map: {links.region.upper()}")
        if not self.reader.isActive():
            self.todo, self.pictures = list(links.links), {}
            self.reader.start(0)

    def _read(self):
        """Read rooms for a moment at a time, so the window never freezes. Ones that haven't changed are quick."""
        end = time.time() + 0.02
        while self.todo and time.time() < end:
            name = self.todo.pop(0)
            picture = self.links.picture(name)
            if picture:
                self.pictures[name] = picture
        if self.todo:
            if not self.view.rooms:
                self.view.text = f"Reading rooms... {len(self.pictures)}"
                self.view.update()
            return
        self.reader.stop()
        state = {n: (p[1].shape, hash(p[1].tobytes()), [e.end for e in p[0]], p[2], list(self.links.links.get(n, []))) for n, p in self.pictures.items()}
        places = positions(self.links)
        if (state, places) == self.shown:
            return
        self.shown = state, places
        rooms = {n: Room(n, *p) for n, p in self.pictures.items()}
        arrange(rooms, self.links)
        self.view.show_rooms(rooms, {n: list(e) for n, e in self.links.links.items()}, set(self.links.mine))
        self.note.setText(f"{len(rooms)} rooms. Yellow is from your mod. Scroll to zoom, drag to move, "
                          "double-click a room to go to it.")
        self.here.setEnabled(self.view.current in rooms)
