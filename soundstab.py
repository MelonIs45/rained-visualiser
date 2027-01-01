"""The Sound tab: the room's background drone and its ambient sounds."""
import math
import os

from PyQt6.QtCore import QPointF, Qt, pyqtSignal
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import QComboBox, QHBoxLayout, QLabel, QPushButton, QScrollArea, QToolButton, QVBoxLayout, QWidget

import roomsettings
from controls import Form, Picker, assets, calm, clear
from objectfields import amount, percent
from objectstab import GRAB, draw_label, draw_shape, pen
from roomitems import (DIRECTION, EVERYWHERE, PITCH, SPOT, SPOT_DOPPLER, SPOT_RX, SPOT_RY, SPOT_TAPER, SPOT_X, SPOT_Y,
                       VOLUME, Sound, number)

LINE = "AmbientSounds"
FOLDERS = (("loadedsoundeffects", "ambient"), ("soundeffects", "ambient"))
TYPES = [("Everywhere in the room", EVERYWHERE), ("From one direction", DIRECTION), ("From one spot", SPOT)]
WORDS = {EVERYWHERE: "everywhere", DIRECTION: "from one direction", SPOT: "from one spot"}
COLOUR = QColor("#7df0d0")


class SoundsTab(QWidget):
    show_place = pyqtSignal(float, float)
    redraw = pyqtSignal()

    def __init__(self, panel, drones):
        """drones: a widget with the two drone settings, shown at the top."""
        super().__init__()
        self.panel, self.room, self.cards, self.shown, self.names_from = panel, None, [], None, None
        self.chosen = self.drag = self.hover = None     # chosen: index among the room's own sounds
        self.centre = lambda: (0.0, 0.0)
        self.picker = Picker("Add a sound")
        self.type_box = calm(QComboBox())
        for label, kind in TYPES:
            self.type_box.addItem(label, kind)
        listen = QPushButton("Listen")
        listen.setToolTip("Play the chosen sound in the program Windows uses for sound files")
        listen.clicked.connect(lambda: self.listen(self.picker.tree.currentItem() and self.picker.tree.currentItem().text(0)))
        self.picker.extra.insertWidget(0, self.type_box, 1)
        self.picker.extra.addWidget(listen)
        self.picker.picked.connect(self.add)
        self.hint = QLabel()
        self.hint.setWordWrap(True)
        self.list = QVBoxLayout()
        self.list.setSpacing(8)
        inner = QWidget()
        box = QVBoxLayout(inner)
        for w in (drones, self.picker, self.hint):
            box.addWidget(w)
        box.addLayout(self.list)
        box.addStretch(1)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setWidget(inner)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(scroll)

    # ---- changes ---------------------------------------------------------------------------------------------------

    def _store(self, texts, step=None):
        self.room.set_items(LINE, texts, step)
        self.panel.after_change()

    def add(self, sample):
        kind, texts = self.type_box.currentData(), self.room.items(LINE)
        new = Sound.new(kind, sample, *self.centre())
        if kind != SPOT and new.key in [s.key for s, _ in self.room.sounds()]:
            return self.panel.tell(f"The room already has {sample} {WORDS[kind]}.")
        self.chosen = len(texts)
        self._store(texts + [new.text])

    def put(self, i, sound, changes, step):
        """Change a sound. i is None for one that comes from the region, which then becomes the room's own."""
        new, texts = sound.with_values(changes), list(self.room.items(LINE))
        if i is None:
            texts.append(new.text)
        else:
            texts[i] = new.text
        self._store(texts, (i, sound.sample, step))

    def remove(self, i):
        texts = self.room.items(LINE)
        self.chosen = None
        self._store(texts[:i] + texts[i + 1:])

    def listen(self, sample):
        """Play a sound file with the program Windows uses for it."""
        for folder in FOLDERS:
            path = roomsettings.find_asset(self.room.game_dir, *folder, sample) if sample and self.room else None
            if path:
                return os.startfile(path)
        if sample:
            self.panel.tell(f"{sample} isn't a separate file, so it can't be played here.")

    # ---- showing ---------------------------------------------------------------------------------------------------

    def refresh(self):
        room = self.panel.room
        if room is not self.room:
            self.room, self.chosen, self.drag, self.hover = room, None, None, None
        if self.names_from != room.game_dir:
            self.names_from = room.game_dir
            names = {n for f in FOLDERS for n in assets(room.game_dir, os.path.join(*f), (".ogg", ".wav", ".mp3"))}
            self.picker.fill({"Sounds": sorted(names, key=str.lower)})
        sounds = room.sounds()
        state = room, [s.key for s, _ in sounds]
        if self.shown is None or state[0] is not self.shown[0] or state[1] != self.shown[1]:
            order = {} if self.shown is None or self.shown[0] is not room else dict(zip(self.shown[1], self.cards))
            if sorted(order) == sorted(state[1]) and len(order) == len(self.cards) == len(sounds):
                # only who has the sound changed, so a slider that is being dragged has to stay
                self.cards = [order[key] for key in state[1]]
            else:
                clear(self.list)
                self.cards = [Card(self, s) for s, _ in sounds]
                for card in self.cards:
                    self.list.addWidget(card)
            self.shown = state
        own = len(room.items(LINE))
        for i, ((sound, source), card) in enumerate(zip(sounds, self.cards)):
            card.show_sound(sound, source, i if i < own else None)
        if self.chosen is not None and self.chosen >= own:
            self.chosen = None
        self.picker.mark({s.sample for s, _ in sounds})
        self.hint.setText("" if sounds else "This room has no ambient sounds.")
        self.redraw.emit()

    def choose(self, i):
        self.chosen = i
        self.redraw.emit()

    # ---- on the picture --------------------------------------------------------------------------------------------

    def _spots(self):
        return [(i, s) for i, s in enumerate(Sound(t) for t in self.room.items(LINE)) if s.type == SPOT] if self.room else []

    def draw(self, painter, place):
        for i, s in self._spots():
            x, y = s.value(SPOT_X), s.value(SPOT_Y)
            at, full = place(x, y), i == self.chosen
            painter.setBrush(Qt.BrushStyle.NoBrush)
            if full:
                near, far = s.reach()
                for width, black in ((3.5, True), (1.5, False)):
                    for r, line in ((near, Qt.PenStyle.SolidLine), (far, Qt.PenStyle.DashLine)):
                        p = pen(QColor(0, 0, 0, 150) if black else COLOUR, width)
                        p.setStyle(line)
                        painter.setPen(p)
                        draw_shape(painter, ("ring", 0, 0, r), (x, y), place)
                spot = place(x + s.value(SPOT_RX), y + s.value(SPOT_RY))
                painter.setPen(pen(QColor(0, 0, 0)))
                painter.setBrush(QColor(255, 255, 255))
                painter.drawRect(int(spot.x() - 4.5), int(spot.y() - 4.5), 9, 9)
            painter.setPen(pen(QColor(255, 255, 255) if full else QColor(0, 0, 0), 2.5 if full else 1.5))
            painter.setBrush(COLOUR)
            painter.drawEllipse(at, 7 if full else 5, 7 if full else 5)
            if full or self.hover == ("sound", i):
                draw_label(painter, at + QPointF(3, 0), s.sample)

    def _at(self, mouse, place):
        def near(x, y):
            p = place(x, y) - mouse
            return math.hypot(p.x(), p.y())
        spots, found = self._spots(), []
        for i, s in spots:
            x, y = s.value(SPOT_X), s.value(SPOT_Y)
            found.append((near(x, y), i != self.chosen, ("sound", i)))
            if i == self.chosen:
                found.append((near(x + s.value(SPOT_RX), y + s.value(SPOT_RY)) - 1, False, ("size", i)))
        best = min(found, default=None, key=lambda f: f[:2])
        return best[2] if best and best[0] <= GRAB else None

    def press(self, mouse, place, unplace):
        hit = self._at(mouse, place)
        if not hit:
            return False
        self.choose(hit[1])
        self.drag = hit, mouse
        return True

    def move(self, mouse, place, unplace, straight, even):
        if not self.drag:
            hover = self._at(mouse, place)
            if hover != self.hover:
                self.hover = hover
                self.redraw.emit()
            return bool(hover)
        (what, i), start = self.drag
        if start is not None and math.hypot(mouse.x() - start.x(), mouse.y() - start.y()) < 3:
            return True
        self.drag = (what, i), None
        texts = self.room.items(LINE)
        if i >= len(texts):
            self.drag = None
            return False
        x, y = unplace(mouse)
        sound = Sound(texts[i])
        if what == "sound":
            self.put(i, sound, {SPOT_X: number(x, 2), SPOT_Y: number(y, 2)}, "drag")
        else:
            self.put(i, sound, {SPOT_RX: number(x - sound.value(SPOT_X), 2), SPOT_RY: number(y - sound.value(SPOT_Y), 2)},
                     "size")
        return True

    def release(self):
        self.drag = None
        if self.room:
            self.room.step = None

    def key(self, key, dx, dy):
        if self.chosen is None:
            return False
        if key == "delete":
            self.remove(self.chosen)
        else:
            sound = Sound(self.room.items(LINE)[self.chosen])
            if sound.type == SPOT:
                self.put(self.chosen, sound, {SPOT_X: number(sound.value(SPOT_X) + dx, 2),
                                              SPOT_Y: number(sound.value(SPOT_Y) + dy, 2)}, "keys")
        return True


class Card(QWidget):
    """One ambient sound with its values."""

    def __init__(self, tab, sound):
        super().__init__()
        self.tab, self.sound, self.index, self.form = tab, sound, None, Form()
        self.title = QLabel()
        self.title.setWordWrap(True)
        self.drop, listen = QToolButton(), QToolButton()
        listen.setText("♪")
        listen.setToolTip("Listen")
        listen.clicked.connect(lambda: tab.listen(self.sound.sample))
        self.drop.clicked.connect(lambda: tab.remove(self.index))
        head = QHBoxLayout()
        head.addWidget(self.title, 1)
        if sound.type == SPOT:
            look = QToolButton()
            look.setText("⌖")
            look.setToolTip("Show it on the picture")
            look.clicked.connect(self._look)
            head.addWidget(look)
        head.addWidget(listen)
        head.addWidget(self.drop)
        for b in (listen, self.drop):
            b.setAutoRaise(True)
        box = QVBoxLayout(self)
        box.setContentsMargins(0, 0, 0, 0)
        box.setSpacing(1)
        box.addLayout(head)
        box.addLayout(self.form.grid)
        fields = [percent(VOLUME, "Volume"), percent(PITCH, "Pitch", 0.1, 1.9)]
        if sound.type == DIRECTION:
            fields += [amount(6, "Direction (0 is up, 90 is right)", -180.0, 180.0), percent(7, "Doppler effect")]
        elif sound.type == SPOT:
            fields += [percent(SPOT_TAPER, "Fades out over"), percent(SPOT_DOPPLER, "Doppler effect")]
        for field in fields:
            self.form.value(field, lambda s, i=field.index: number(s.value(i)),
                            lambda v, i=field.index: tab.put(self.index, self.sound, {i: v}, i))

    def _look(self):
        self.tab.choose(self.index)
        self.tab.show_place.emit(self.sound.value(SPOT_X), self.sound.value(SPOT_Y))

    def show_sound(self, sound, source, index):
        self.sound, self.index = sound, index
        note = {"own": "", "override": ", replaces the region's", "region": ", from the region"}[source]
        self.title.setText(f"<b>{sound.sample}</b><br><i>{WORDS.get(sound.type, sound.type)}{note}</i>")
        self.title.setToolTip("" if source != "region" else
                              "Every room that builds on the region's template has this sound. Changing it here gives this room "
                              "its own version. It can't be removed, but its volume can be set to 0.")
        self.drop.setText("↺" if source == "override" else "✕")
        self.drop.setToolTip("Go back to what the region has" if source == "override" else "Remove this sound")
        self.drop.setVisible(source != "region")
        self.form.show(sound)
