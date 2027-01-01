"""The Objects tab: place objects in the room, move them on the picture and change their settings."""
import glob
import math
import os
import random

from PyQt6.QtCore import QPointF, Qt, pyqtSignal
from PyQt6.QtGui import QColor, QFontMetricsF, QPen, QPixmap, QPolygonF
from PyQt6.QtWidgets import (QAbstractItemView, QCheckBox, QHBoxLayout, QInputDialog, QLabel, QListWidget, QPushButton,
                             QScrollArea, QSplitter, QToolButton, QVBoxLayout, QWidget)

import devdata
import objectfields as of
import roomsettings
from controls import Form, Picker, assets, clean
from objectfields import amount, percent, text, whole
from roomitems import GROUPS, Thing, number, to_float

LINE = "PlacedObjects"
COLOURS = {"Gameplay": "#ffd24a", "Creatures": "#ff6b5e", "Consumable": "#7fdc6a", "CoralBrain": "#ff9fd0",
           "Ripple": "#c69cff", "Decoration": "#6ec8ff", "Tutorial": "#ffffff", "Terrain": "#d9a066", "Water": "#5f8dff",
           "Unsorted": "#c8c8c8"}
GRAB = 9                                # how close to a spot the mouse has to be, in screen pixels


def colour_of(thing):
    return QColor(COLOURS.get(GROUPS.get(thing.name), "#c8c8c8"))


def pen(colour, width=1.5):
    p = QPen(colour, width)
    p.setCosmetic(True)
    return p


def draw_shape(painter, shape, at, place):
    """Draw one of objectfields.shapes. place(x, y) turns game coordinates into a point of the picture."""
    if shape[0] == "line":
        painter.drawPolyline(QPolygonF([place(at[0] + x, at[1] + y) for x, y in shape[1]]))
    elif shape[0] == "ring":
        centre = place(at[0] + shape[1], at[1] + shape[2])
        r = place(at[0] + shape[1] + shape[3], at[1] + shape[2]).x() - centre.x()
        painter.drawEllipse(centre, r, r)
    else:
        corners = [(shape[1], shape[2]), (shape[1], shape[4]), (shape[3], shape[4]), (shape[3], shape[2])]
        painter.drawPolygon(QPolygonF([place(at[0] + x, at[1] + y) for x, y in corners]))


def draw_label(painter, at, label):
    metrics = QFontMetricsF(painter.font())
    box = metrics.boundingRect(label).adjusted(-3, -1, 3, 1)
    box.moveTopLeft(at + QPointF(9, -box.height() / 2))
    painter.fillRect(box, QColor(0, 0, 0, 170))
    painter.setPen(QColor(255, 255, 255))
    painter.drawText(box, Qt.AlignmentFlag.AlignCenter, label)


class ObjectsTab(QWidget):
    show_place = pyqtSignal(float, float)       # game coordinates to bring into view
    redraw = pyqtSignal()

    def __init__(self, panel):
        """panel.room has the room, and panel.after_change() is called after every change."""
        super().__init__()
        self.panel, self.room, self.texts, self.things = panel, None, None, []
        self.chosen, self.built = None, None    # index of the object being edited, and what its controls were made for
        self.drag = self.hover = None
        self.centre = lambda: (0.0, 0.0)        # where new objects go; set by the window
        self.level = lambda: None
        self.brush = {"min_depth": 0, "max_depth": 30, "min_height": 1.0, "max_height": 6.0, "min_width": 0.4,
                      "max_width": 0.8, "tilt": 0.0, "tilt_range": 0.0, "count": 10}
        self.picker = Picker("Add an object", "Add to the middle of the picture")
        self.picker.fill({g: [n for n, _ in items] for g, items in devdata.OBJECTS.items()})
        self.picker.picked.connect(self.add)
        self.list = QListWidget()
        self.list.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.list.setMinimumHeight(70)
        self.list.currentRowChanged.connect(self._row)
        self.list.itemDoubleClicked.connect(lambda _: self.look())
        self.names_box = QCheckBox("Names on the picture")
        self.names_box.toggled.connect(lambda _: self.redraw.emit())
        self.copy_button, self.drop_button = QPushButton("Duplicate"), QPushButton("Delete")
        self.look_button = QPushButton("Show")
        self.look_button.setToolTip("Move the picture to this object")
        self.copy_button.clicked.connect(self.duplicate)
        self.drop_button.clicked.connect(self.delete)
        self.look_button.clicked.connect(self.look)
        row = QHBoxLayout()
        for b in (self.look_button, self.copy_button, self.drop_button):
            row.addWidget(b)
        self.hint = QLabel()
        self.hint.setWordWrap(True)
        top, low = QWidget(), QWidget()
        box = QVBoxLayout(top)
        box.setContentsMargins(8, 6, 8, 4)
        box.addWidget(self.picker)
        box.addWidget(self.hint)
        box.addWidget(self.list, 1)
        box.addWidget(self.names_box)
        box.addLayout(row)
        self.title = QLabel()
        self.title.setWordWrap(True)
        self.form = Form()
        box = QVBoxLayout(low)
        box.addWidget(self.title)
        box.addLayout(self.form.grid)
        box.addStretch(1)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setWidget(low)
        split = QSplitter(Qt.Orientation.Vertical)
        split.addWidget(top)
        split.addWidget(scroll)
        split.setStretchFactor(0, 2)
        split.setStretchFactor(1, 3)
        split.setChildrenCollapsible(False)
        split.setSizes([330, 470])
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(split)

    # ---- what is there ---------------------------------------------------------------------------------------------

    def refresh(self):
        room = self.panel.room
        texts = room.items(LINE)
        if room is not self.room:
            self.room, self.texts, self.chosen, self.drag, self.hover = room, None, None, None, None
        if texts != self.texts:
            kept = self.things[self.chosen] if self.chosen is not None and self.chosen < len(self.things) else None
            self.texts, self.things = texts, [Thing(t) for t in texts]
            if kept:            # something else may have changed the list, so look for the same object
                if not (self.chosen < len(texts) and self.things[self.chosen].name == kept.name):
                    self.chosen = texts.index(kept.text) if kept.text in texts else None
            self._fill_list()
        self._show_chosen()
        self.redraw.emit()

    def _fill_list(self):
        names = [t.name + ("" if t.known else "  (unknown)") for t in self.things]
        self.list.blockSignals(True)
        if [self.list.item(i).text() for i in range(self.list.count())] != names:
            self.list.clear()
            self.list.addItems(names)
        self.list.setCurrentRow(-1 if self.chosen is None else self.chosen)
        self.list.blockSignals(False)
        self.hint.setText("Drag objects on the picture. Delete removes one, and Ctrl+Z goes one step back." if names else
                          "This room has no objects yet.")

    def _row(self, i):
        self.choose(None if i < 0 else i)

    def choose(self, i):
        self.chosen = i
        self.list.blockSignals(True)
        self.list.setCurrentRow(-1 if i is None else i)
        self.list.blockSignals(False)
        self._show_chosen()
        self.redraw.emit()

    @property
    def thing(self):
        return None if self.chosen is None else self.things[self.chosen]

    # ---- changes ---------------------------------------------------------------------------------------------------

    def _store(self, texts, step=None):
        self.room.set_items(LINE, texts, step)
        self.panel.after_change()

    def put(self, thing, step=None):
        """Replace the chosen object."""
        if thing.text == self.texts[self.chosen]:
            return
        texts = list(self.texts)
        texts[self.chosen] = thing.text
        self._store(texts, step and (self.chosen, step))

    def add(self, name):
        x, y = self.centre()
        while any(math.hypot(t.x - x, t.y - y) < 5 for t in self.things):
            x, y = x + 20, y - 20
        thing = Thing.new(name, x, y)
        if thing.kind == "UrbanLife":
            thing = thing.with_token(14, "|".join(["0v0"] * max(1, self.panel.cameras)))
        self.chosen = len(self.texts)
        self._store(self.texts + [thing.text])
        self.choose(len(self.texts) - 1)

    def duplicate(self):
        if self.thing:
            copy = self.thing.fresh().moved(self.thing.x + 20, self.thing.y - 20)
            self._store(self.texts + [copy.text])
            self.choose(len(self.texts) - 1)

    def delete(self):
        if self.thing:
            texts = self.texts[:self.chosen] + self.texts[self.chosen + 1:]
            self.choose(None)
            self._store(texts)

    def look(self):
        if self.thing:
            self.show_place.emit(self.thing.x, self.thing.y)

    # ---- the chosen object's controls ------------------------------------------------------------------------------

    def _show_chosen(self):
        thing = self.thing
        for b in (self.copy_button, self.drop_button, self.look_button):
            b.setEnabled(bool(thing))
        points = None
        if thing:
            points = len(of.debris_points(thing)) if thing.kind == "FloatingDebris" else \
                len(of.spline(thing)[3]) if thing.kind in of.SPLINES else \
                tuple(sorted(of.extras(thing))) if thing.kind in of.EXTRAS_START else \
                len(thing.tokens) if not thing.known else None
        state = thing and (self.room.room, self.chosen, thing.name, points)
        if state != self.built:
            self.built = state
            self.form.clear()
            self.title.setText("" if not thing else f"<b>{thing.name}</b>")
            if thing:
                self._build(thing)
        if thing:
            self.form.show(thing)

    def _token(self, field, step=None):
        """A control for one part of the data."""
        i = field.index
        if field.kind == "players":
            return self.form.value(field, lambda t: of.who(t, field),
                                   lambda names: self.put(of.with_who(self.thing, field, names), i))
        return self.form.value(field, lambda t: t.token(i), lambda v: self.put(self.thing.with_token(i, v), i))

    def _build(self, thing):
        form, kind = self.form, thing.kind
        limit = 100000.0
        form.value(amount(-1, "Across", -limit, limit), lambda t: number(t.x, 2),
                   lambda v: self.put(self.thing.moved(float(v), self.thing.y), "place"))
        form.value(amount(-2, "Up", -limit, limit), lambda t: number(t.y, 2),
                   lambda v: self.put(self.thing.moved(self.thing.x, float(v)), "place"))
        if kind == "CustomDecal":
            self._build_decal()
        fields = of.FIELDS.get(kind, [])
        if thing.name in of.UNLOCKS:
            fields = [text(5, "Unlocks", of.UNLOCKS[thing.name]) if f.label == "Unlocks" else f for f in fields]
        for field in fields:
            self._token(field)
        if kind in of.LISTS:
            self._build_list(*of.LISTS[kind])
        if kind in of.EXTRAS_START:
            self._build_extras(thing)
        elif kind in of.SPLINES:
            count = len(of.spline(thing)[3])
            form.buttons(("Add a point", "Split the longest piece of the curve", lambda: self.put(of.add_point(self.thing))),
                         *[(f"Remove point {k + 1}", "", lambda k=k: self.put(of.remove_point(self.thing, k)))
                           for k in range(count)][:2])
            for start in range(2, count, 3):
                form.buttons(*[(f"Remove point {k + 1}", "", lambda k=k: self.put(of.remove_point(self.thing, k)))
                               for k in range(start, min(count, start + 3))])
        elif kind == "FloatingDebris":
            self._build_debris(thing)
        elif kind == "UrbanCandlePlacer":
            self._build_candles()
        elif kind == "FairyParticle":
            form.buttons(("Load preset", "Take over everything from a saved preset", self._load_preset),
                         ("Save preset", "Keep these values as a preset in your mod, for other rooms", self._save_preset))
        elif kind == "UrbanLife":
            for axis, label in enumerate(("Shift across, this camera", "Shift up, this camera")):
                form.value(amount(14, label, -limit, limit), lambda t, a=axis: self._screen_offsets(t)[self.panel.camera][a],
                           lambda v, a=axis: self._set_offset(a, v))
        if not thing.known:
            note = QLabel("This program doesn't know this object, so here is its data as it is in the file.")
            note.setWordWrap(True)
            form.add("", note)
            for i in range(len(thing.tokens)):
                self._token(text(i, f"Value {i + 1}"))

    def _build_decal(self):
        game = self.room.game_dir
        names = [os.path.splitext(n)[0] for n in assets(game, "decals", (".png",))]
        self._token(text(11, "Picture", names))
        picture = QLabel()
        picture.setAlignment(Qt.AlignmentFlag.AlignCenter)
        picture.setFixedHeight(110)
        mod = roomsettings.mod_name(game, self.room.main) if self.room.main else None

        def show(t, last=[None]):
            if t.token(11) != last[0]:
                last[0] = t.token(11)
                path = roomsettings.find_asset(game, "decals", last[0] + ".png", first=mod)
                image = QPixmap(path) if path else QPixmap()
                if image.isNull():
                    picture.setText("There is no picture with this name.")
                else:
                    picture.setPixmap(image.scaled(240, 110, Qt.AspectRatioMode.KeepAspectRatio,
                                                   Qt.TransformationMode.SmoothTransformation))
        self.form.add("", picture)
        self.form.updates.append(show)
        self.form.buttons(("Original shape", "Make the corners a rectangle with the picture's own size", self._decal_size))
        for first, label in ((12, "Strength"), (13, "Wear")):
            self.form.value(percent(first, f"{label}, all corners"),
                            lambda t, f=first: str(sum(t.value(f + k * 2) for k in range(4)) / 4),
                            lambda v, f=first: self.put(self.thing.with_tokens({f + k * 2: v for k in range(4)}), f"all {f}"))
            for k in range(4):
                self._token(percent(first + k * 2, f"– corner {k + 1}"))

    def _decal_size(self):
        name = self.thing.token(11)
        path = roomsettings.find_asset(self.room.game_dir, "decals", name + ".png")
        image = QPixmap(path) if path else QPixmap()
        if not image.isNull():
            w, h = str(image.width()), str(image.height())
            self.put(self.thing.with_tokens({0: "0", 1: h, 2: w, 3: h, 4: w, 5: "0"}))

    def _build_list(self, token, labels):
        def values(t):
            given = t.token(token).split(",")
            return [given[i] if i < len(given) else "0" for i in range(len(labels))]

        def put(i, v):
            given = values(self.thing)
            given[i] = v
            self.put(self.thing.with_token(token, ",".join(given)), (token, i))
        for i, label in enumerate(labels):
            self.form.value(percent(i, label), lambda t, i=i: values(t)[i], lambda v, i=i: put(i, v))

    def _build_extras(self, thing):
        given = of.extras(thing)
        for name, label, high, scale in of.EXTRAS:
            box = QCheckBox("Choose it myself")
            box.setChecked(name in given)
            box.setToolTip("Otherwise the game picks something at random")
            box.toggled.connect(lambda on, n=name, h=high: self.put(of.with_extra(self.thing, n, h / 2 if on else None)))
            self.form.add(label, box)
            if name in given:
                field = percent(-3, "") if scale == 100 else amount(-3, "", 0.0, high)
                control = self.form.value(field, lambda t, n=name: number(of.extras(t).get(n, 0.0)),
                                          lambda v, n=name: self.put(of.with_extra(self.thing, n, float(v)), n))
                control.widget.setToolTip(label)

    def _build_debris(self, thing):
        self.form.buttons(("Add point left", "", lambda: self.put(of.add_debris_point(self.thing, False))),
                          ("Add point right", "", lambda: self.put(of.add_debris_point(self.thing))))
        count = len(of.debris_points(thing))
        if count > 1:
            self.form.buttons(
                ("Remove left", "", lambda: self.put(of.with_debris_points(self.thing, of.debris_points(self.thing)[1:]))),
                ("Remove right", "", lambda: self.put(of.with_debris_points(self.thing, of.debris_points(self.thing)[:-1]))))

        def put(k, i, v):
            points = of.debris_points(self.thing)
            points[k][i] = float(v)
            self.put(of.with_debris_points(self.thing, points), (k, i))
        for k in range(count):
            for i, label in ((2, "scatter"), (3, "depth"), (4, "size"), (5, "extra 1"), (6, "extra 2"), (7, "extra 3"),
                             (8, "extra 4")):
                self.form.value(amount(i, f"Point {k + 1}, {label}", -20.0, 20.0),
                                lambda t, k=k, i=i: number(of.debris_points(t)[k][i]), lambda v, k=k, i=i: put(k, i, v))

    def _screen_offsets(self, thing):
        pairs = [(p.split("v") + ["0", "0"])[:2] for p in thing.token(14).split("|") if p]
        return pairs + [["0", "0"] for _ in range(max(self.panel.cameras, self.panel.camera + 1) - len(pairs))]

    def _set_offset(self, axis, value):
        pairs = self._screen_offsets(self.thing)
        pairs[self.panel.camera][axis] = value
        self.put(self.thing.with_token(14, "|".join("v".join(p) for p in pairs)), f"offset {axis}")

    # ---- candles ---------------------------------------------------------------------------------------------------

    def _build_candles(self):
        note = QLabel("Move the brush on the picture, then add candles there. What follows is only for new candles.")
        note.setWordWrap(True)
        self.form.add("", note)
        self.form.buttons(("Add candles", "Stand new candles on the ground under the brush", self._add_candles),
                          ("Remove", "Remove the candles under the brush", self._remove_candles),
                          ("Remove all", "", lambda: self.put(self._with_candles(self.thing, []))))

        def remember(key, v):
            self.brush[key] = float(v)
        for key, field in (("count", whole(0, "Most at once", 1, 20)), ("min_depth", whole(0, "Nearest depth", 0, 30)),
                           ("max_depth", whole(0, "Farthest depth", 0, 30)), ("min_height", amount(0, "Lowest", 0.0, 10.0)),
                           ("max_height", amount(0, "Tallest", 0.0, 10.0)), ("min_width", amount(0, "Thinnest", 0.0, 10.0)),
                           ("max_width", amount(0, "Widest", 0.0, 10.0)), ("tilt", amount(0, "Tilt", -90.0, 90.0)),
                           ("tilt_range", amount(0, "Tilt varies by", 0.0, 90.0))):
            self.form.value(field, lambda _, k=key: number(float(self.brush[k])), lambda v, k=key: remember(k, v))

    @staticmethod
    def _candles(thing):
        rest = thing.tokens[7:]
        return [rest[i:i + 6] for i in range(0, len(rest) - 5, 6)]

    @staticmethod
    def _with_candles(thing, candles):
        tokens = [thing.token(i) for i in range(6)] + [str(len(candles))] + [v for c in candles for v in c]
        return thing.with_data("~".join(tokens if candles else tokens + [""]))

    def _add_candles(self):
        level, b = self.level(), self.brush
        if level is None:
            return
        (bx, by), radius = of.vector(self.thing, 2), math.hypot(*of.vector(self.thing, 4))
        bottom = level.size[1] - level.border[3]
        new = []
        for _ in range(90):
            if len(new) >= b["count"]:
                break
            depth = random.randint(*sorted((int(b["min_depth"]), int(b["max_depth"]))))
            if 4 <= depth <= 6:
                continue                # the game keeps candles out of the slugcats' way
            a, r = random.random() * math.tau, random.random() * radius
            x, y = bx + math.cos(a) * r, by + math.sin(a) * r
            column, row = int(x // 20) + level.border[0], bottom - 1 - int(y // 20)
            # the nearest ground below, if it isn't far
            for down in range(4):
                cell = row + down
                if 0 <= column < level.size[0] and 0 < cell < level.size[1] and \
                        level.geo[column, cell, min(2, depth // 10)] == 1 != level.geo[column, cell - 1, min(2, depth // 10)]:
                    top = (bottom - cell) * 20
                    if top <= y + 20:
                        new.append([number(x, 2), number(float(top - 8), 2), number((30 - depth) / 30),
                                    number(random.uniform(b["min_height"], b["max_height"])),
                                    number(random.uniform(b["min_width"], b["max_width"])),
                                    number(b["tilt"] + random.uniform(-b["tilt_range"], b["tilt_range"]))])
                    break
        if new:
            self.put(self._with_candles(self.thing, self._candles(self.thing) + new))

    def _remove_candles(self):
        (bx, by), radius = of.vector(self.thing, 2), math.hypot(*of.vector(self.thing, 4))
        low, high = sorted((self.brush["min_depth"], self.brush["max_depth"]))
        self.put(self._with_candles(self.thing, [
            c for c in self._candles(self.thing)
            if math.hypot(to_float(c[0]) - bx, to_float(c[1]) - by) > radius
            or not low <= 30 - to_float(c[2]) * 30 + 1e-6 <= high + 0.01]))

    # ---- presets of fairy particles --------------------------------------------------------------------------------

    def _load_preset(self):
        names = [os.path.splitext(n)[0] for n in assets(self.room.game_dir, "fairypresets", (".txt",))]
        name, ok = QInputDialog.getItem(self, "Load preset", "Preset:", names, 0, False) if names else ("", False)
        path = roomsettings.find_asset(self.room.game_dir, "fairypresets", name + ".txt") if ok else None
        if path:
            with open(path, encoding="utf-8", errors="replace") as f:
                tokens = f.read().strip().split("~")
            # everything except where the panel is
            self.put(self.thing.with_tokens({i: t for i, t in enumerate(tokens) if i > 1}))

    def _save_preset(self):
        if not self.room.main:
            return self.panel.tell("Put the room in your mod first. Presets are kept there.")
        mod = os.path.join(roomsettings.mods_folder(self.room.game_dir), roomsettings.mod_name(self.room.game_dir,
                                                                                              self.room.main))
        name, ok = QInputDialog.getText(self, "Save preset", "Name:")
        name = clean(name).replace("/", "").replace("\\", "")
        if not ok or not name:
            return
        folder = os.path.join(mod, "fairypresets")
        if glob.glob(os.path.join(glob.escape(folder), glob.escape(name) + ".txt")):
            return self.panel.tell(f"There already is a preset called {name}. Choose another name.")
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, name + ".txt"), "w", encoding="utf-8") as f:
            f.write(self.thing.data)
        self.panel.tell(f"Saved the preset {name} in your mod.")

    # ---- on the picture --------------------------------------------------------------------------------------------

    def draw(self, painter, place):
        """place(x, y) turns game coordinates into a point of the picture."""
        for i, t in enumerate(self.things):
            if i == self.chosen:
                continue
            at, colour = place(t.x, t.y), colour_of(t)
            painter.setPen(pen(QColor(0, 0, 0)))
            painter.setBrush(colour)
            painter.drawEllipse(at, 5, 5)
            if self.names_box.isChecked() or self.hover == ("thing", i):
                draw_label(painter, at, t.name)
        t = self.thing
        if not t:
            return
        at, colour = place(t.x, t.y), colour_of(t)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        for line in (pen(QColor(0, 0, 0, 150), 3.5), pen(colour, 1.5)):
            painter.setPen(line)
            for shape in of.shapes(t):
                draw_shape(painter, shape, (t.x, t.y), place)
        for h in of.handles(t):
            spot = place(t.x + h.x, t.y + h.y)
            painter.setPen(pen(QColor(0, 0, 0)))
            painter.setBrush(QColor(255, 255, 255))
            r = 4.5 if h.label else 3
            painter.drawRect(int(spot.x() - r), int(spot.y() - r), int(r * 2), int(r * 2))
            if self.hover == ("handle", h.key) and h.label:
                draw_label(painter, spot, h.label)
        painter.setPen(pen(QColor(255, 255, 255), 2.5))
        painter.setBrush(colour)
        painter.drawEllipse(at, 7, 7)
        draw_label(painter, at + QPointF(3, 0), t.name)

    def _at(self, mouse, place):
        """What is under the mouse: ("handle", key), ("thing", index) or None."""
        def near(x, y):
            p = place(x, y) - mouse
            return math.hypot(p.x(), p.y())
        t, found = self.thing, []
        if t:
            found = [(near(t.x + h.x, t.y + h.y), 1, ("handle", h.key)) for h in of.handles(t)]
            found.append((near(t.x, t.y) - 2, 0, ("thing", self.chosen)))
        best = min(found, default=None, key=lambda f: f[:2])
        if best and best[0] <= GRAB:
            return best[2]
        best = min(((near(o.x, o.y), i) for i, o in enumerate(self.things)), default=None)
        return ("thing", best[1]) if best and best[0] <= GRAB else None

    def press(self, mouse, place, unplace):
        """Returns True if the mouse was on something."""
        hit = self._at(mouse, place)
        if not hit:
            return False
        if hit[0] == "thing" and hit[1] != self.chosen:
            self.choose(hit[1])
        x, y = unplace(mouse)
        t = self.thing
        start = (t.x, t.y) if hit[0] == "thing" else next((t.x + h.x, t.y + h.y) for h in of.handles(t) if h.key == hit[1])
        # only move once the mouse has moved a little, so a click never changes anything
        self.drag = hit, (start[0] - x, start[1] - y), mouse, self.chosen
        return True

    def move(self, mouse, place, unplace, straight, even):
        """Returns True if the mouse is on something or dragging it."""
        if not self.drag:
            hover = self._at(mouse, place)
            if hover != self.hover:
                self.hover = hover
                self.redraw.emit()
            return bool(hover)
        hit, offset, start, chosen = self.drag
        if start is not None:
            if math.hypot(mouse.x() - start.x(), mouse.y() - start.y()) < 3:
                return True
            self.drag = hit, offset, None, chosen
        t = self.thing
        if not t or chosen != self.chosen:
            self.drag = None
            return False
        x, y = unplace(mouse)
        x, y = x + offset[0], y + offset[1]
        if hit[0] == "thing":
            self.put(t.moved(x, y), "drag")
        else:
            self.put(of.move_handle(t, hit[1], x - t.x, y - t.y, straight, even), ("drag", hit[1]))
        return True

    def release(self):
        self.drag = None
        if self.room:
            self.room.step = None

    def key(self, key, dx, dy):
        """Delete removes the chosen object, and the arrow keys move it."""
        if not self.thing:
            return False
        if key == "delete":
            self.delete()
        else:
            self.put(self.thing.moved(self.thing.x + dx, self.thing.y + dy), "keys")
        return True
