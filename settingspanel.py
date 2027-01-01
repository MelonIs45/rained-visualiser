"""The room settings panel: everything the game's dev tools can set for a room, with the visible settings previewed live."""
import os

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (QCheckBox, QComboBox, QDockWidget, QGridLayout, QHBoxLayout, QInputDialog, QLabel, QLineEdit,
                             QPushButton, QScrollArea, QSlider, QSpinBox, QTabWidget, QToolButton, QVBoxLayout, QWidget)

from controls import PLAYER_NAMES, assets, calm
from devdata import DANGERS, TIMELINES
from effectsbox import EffectsBox
from objectstab import ObjectsTab
from soundstab import SoundsTab

P = "percent"
DRONES = [("BkgDroneVolume", "Background drone", P, ""), ("BkgDroneNoThreatVolume", "Drone without threat", P, "")]
# section -> (open at first, [(setting, label, kind, tooltip)]); kind is P, (lowest, highest), "int" or its own word
SECTIONS = [
    ("Shown in the preview", True, [
        ("Palette", "Palette", "int", "The room's main colours."),
        ("FadePalette", "Fade palette", "fade", "A second palette to mix in. The amount is separate for each camera."),
        ("Clouds", "Clouds", P, "Moving shade over sunlit surfaces. The preview shows one frozen moment."),
        ("Grime", "Grime", P, "Coloured sheen on edges and dirt. Only visible once the real render has arrived."),
        ("EffectColorA", "Effect colour A", "int", "Used by plants, tiles and props that take effect colour A. "
                                                   "Only visible once the real render has arrived."),
        ("EffectColorB", "Effect colour B", "int", "Used by plants, tiles and props that take effect colour B. "
                                                   "Only visible once the real render has arrived."),
        ("Darkness", "Darkness", P, "Saved in the Effects line."),
        ("Brightness", "Brightness", P, "Saved in the Effects line."),
        ("Contrast", "Contrast", P, "Saved in the Effects line."),
        ("Desaturation", "Desaturation", P, "Saved in the Effects line."),
        ("Hue", "Hue shift", P, "Saved in the Effects line."),
    ]),
    ("Rain and danger", False, [
        ("DangerType", "Danger", "danger", "What happens in this room at the end of the cycle."),
        ("RainIntensity", "Rain intensity", P, ""),
        ("RumbleIntensity", "Rumble intensity", P, ""),
        ("CeilingDrips", "Ceiling drips", P, ""),
    ]),
    ("Water", False, [
        ("WaveSpeed", "Wave speed", P, "50% is still. Lower and higher move in opposite directions."),
        ("WaveLength", "Wave length", P, ""),
        ("WaveAmplitude", "Wave height", P, ""),
        ("SecondWaveLength", "Second wave length", P, ""),
        ("SecondWaveAmplitude", "Second wave height", P, ""),
        ("WaterReflectionAlpha", "Reflection", P, "Not in the preview."),
        ("WetTerrain", "Wet terrain", "wet", "Ripples on surfaces below the water line. Not in the preview."),
    ]),
    ("Random items", False, [
        ("RandomItemDensity", "Amount", P, "How many rocks and spears appear."),
        ("RandomItemSpearChance", "Spear chance", P, ""),
    ]),
    ("Smooth terrain (Watcher)", False, [
        ("TerrainPalette", "Palette", "terrain", "The colours of smooth terrain."),
        ("TerrainFadePalette", "Fade palette", "terrainfade",
         "A second terrain palette to mix in. The amount is separate for each camera."),
        ("TerrainLight", "Light", P, ""),
        ("TerrainStainAmount", "Stain amount", P, ""),
        ("TerrainStainBrightness", "Stain brightness", P, ""),
        ("TerrainStainHeight", "Stain height", P, ""),
        ("TerrainWaves", "Waves", P, ""),
        ("TerrainEdgeRadius", "Edge radius", (0.0, 200.0), ""),
        ("TerrainGooHeight", "Goo height", P, ""),
        ("TerrainGrain", "Grain", P, ""),
        ("TerrainDepth", "Depth", (-10.0, 5.0), ""),
        ("TerrainSkyFade", "Sky fade", P, ""),
    ]),
    ("Other", False, [
        ("Template", "Based on", "template", "Everything the room doesn't set itself comes from this region template."),
        ("RoomSpecificScriptActive", "Room script", "script", "Runs the game's built-in script for this room, if it has one."),
    ]),
]


class Row:
    """One setting: label, control, and a button that goes back to the default."""

    def __init__(self, panel, grid, line, name, label, kind, tip):
        self.panel, self.name, self.kind = panel, name, kind
        self.label = QLabel(label)
        self.tip = f"{tip}\n" if tip else ""
        self.number = None
        self.extra = []
        if kind == P or isinstance(kind, tuple):
            self.low, self.high = kind if isinstance(kind, tuple) else (0.0, 1.0)
            self.control = QSlider(Qt.Orientation.Horizontal)
            self.control.setRange(0, 200)
            self.number = QLabel()
            self.number.setMinimumWidth(self.number.fontMetrics().horizontalAdvance("100% "))
            self.control.valueChanged.connect(
                lambda v: self.changed(round(self.low + (self.high - self.low) * v / 200, 4)))
        elif kind == "int":
            self.control = QSpinBox()
            self.control.setRange(0, 999999)
            self.control.valueChanged.connect(self.changed)
        elif kind == "fade":
            self.control = QSpinBox()
            self.control.setRange(-1, 999999)
            self.control.setSpecialValueText("None")
            self.control.valueChanged.connect(lambda _: self.fade_changed())
            self._add_amount()
        elif kind in ("terrain", "terrainfade"):
            self.control = QComboBox()
            self.control.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
            self.names_from = None
            if kind == "terrain":
                self.control.activated.connect(lambda _: self.changed(self.control.currentData()))
            else:
                self.control.activated.connect(lambda _: self.fade_changed())
                self._add_amount()
        elif kind in ("danger", "template"):
            self.control = QComboBox()
            if kind == "danger":
                self.control.addItems(DANGERS)
            self.control.activated.connect(lambda _: self.changed(self.control.currentData() or self.control.currentText()))
        elif kind in ("wet", "script"):
            self.control = QCheckBox("On")
            self.control.toggled.connect(
                lambda on: self.changed((None if on else "OFF") if kind == "wet" else ("ON" if on else None)))
        else:
            self.control = QLineEdit()
            self.control.editingFinished.connect(self.text_changed)
        for w in [self.control] + self.extra[1:]:
            calm(w)
        self.reset = QToolButton()
        self.reset.setText("↺")
        self.reset.setAutoRaise(True)
        self.reset.clicked.connect(lambda: self.changed(None))
        grid.addWidget(self.label, line, 0)
        grid.addWidget(self.control, line, 1, 1, 1 if self.number and not self.extra else 2)
        if self.number and not self.extra:
            grid.addWidget(self.number, line, 2)
        grid.addWidget(self.reset, line, 3)
        if self.extra:
            grid.addWidget(self.extra[0], line + 1, 0)
            grid.addWidget(self.amount, line + 1, 1)
            grid.addWidget(self.number, line + 1, 2)

    def _add_amount(self):
        self.amount = QSlider(Qt.Orientation.Horizontal)
        self.amount.setRange(0, 200)
        self.amount.valueChanged.connect(lambda _: self.fade_changed())
        self.number = QLabel()
        self.extra = [QLabel("    amount, this camera"), self.amount]

    def changed(self, value):
        if not self.panel.loading:
            self.panel.room.set(self.name, value, self.name if value is not None else None)
            self.panel.after_change()

    def text_changed(self):
        text = self.control.text().strip()
        if text != (self.panel.room.get(self.name) or "") if self.panel.room else False:
            self.changed(text or None)

    def fade_changed(self):
        if self.panel.loading:
            return
        if self.kind == "fade":
            palette = self.control.value()
            old = self.panel.room.fade()
        else:
            palette = self.control.currentData()
            old = self.panel.room.terrain_fade()
        if palette in (-1, None):
            return self.changed(None)
        amounts = list(old[1]) if old else []
        # the game wants an amount for every camera
        amounts += [0.0] * (max(self.panel.cameras, self.panel.camera + 1) - len(amounts))
        amounts[self.panel.camera] = self.amount.value() / 200
        self.changed(", ".join([str(palette)] + [f"{a:g}" for a in amounts]))

    def show(self):
        """Bring the control in line with the room."""
        room, name = self.panel.room, self.name
        own, value = room.own(name), room.get(name)
        if self.kind == P or isinstance(self.kind, tuple):
            self.control.setValue(round((value - self.low) / (self.high - self.low) * 200))
            self.number.setText(f"{value * 100:.0f}%" if self.kind == P else f"{value:.1f}")
        elif self.kind == "int":
            self.control.setValue(value)
        elif self.kind == "terrain":
            self._show_palettes("The game's default", value if value != "NO PALETTE" else None)
        elif self.kind in ("fade", "terrainfade"):
            fade = room.fade() if self.kind == "fade" else room.terrain_fade()
            amounts = fade[1] if fade else []
            amount = amounts[self.panel.camera] if self.panel.camera < len(amounts) else 0.0
            if self.kind == "fade":
                self.control.setValue(fade[0] if fade else -1)
            else:
                self._show_palettes("None", fade and fade[0])
            self.amount.setValue(round(amount * 200))
            self.amount.setEnabled(bool(fade))
            self.number.setText(f"{amount * 100:.0f}%")
        elif self.kind == "danger":
            if self.control.findText(value) < 0:
                self.control.addItem(value)
            self.control.setCurrentText(value)
        elif self.kind == "template":
            self.control.clear()
            for t in room.templates:
                self.control.addItem(t.split("_settingstemplate_")[-1].capitalize(), t)
            self.control.addItem("Nothing", "NONE")
            self.control.setCurrentIndex(max(0, self.control.findData(room.template() or "NONE")))
        elif self.kind == "wet":
            self.control.setChecked(own is None)
        elif self.kind == "script":
            self.control.setChecked(own is not None)
        elif self.control.text() != (value or "") and not self.control.hasFocus():
            self.control.setText(value or "")
        font = self.label.font()
        font.setBold(room.is_changed(name))
        self.label.setFont(font)
        self.reset.setEnabled(own is not None)
        source = "Not saved yet." if room.is_changed(name) else "Set in this room." if own is not None else \
            f"Default, from {room.template() or 'the game'}."
        for w in [self.label, self.control] + self.extra:
            w.setToolTip(f"{self.tip}{source}\nName in the file: {name}")
        self.reset.setToolTip("Go back to the default")

    def _show_palettes(self, none, value):
        """Choose a terrain palette in the list, which is filled when the game's folder is known."""
        game = self.panel.room.game_dir
        if self.names_from != game:
            self.names_from = game
            self.control.clear()
            self.control.addItem(none, None)
            for name in assets(game, "terrainpalettes", (".png",)):
                self.control.addItem(os.path.splitext(name)[0], os.path.splitext(name)[0])
        at = self.control.findData(value)
        if at < 0:
            self.control.addItem(value, value)
            at = self.control.count() - 1
        self.control.setCurrentIndex(at)


class SettingsPanel(QDockWidget):
    changed = pyqtSignal()
    save = pyqtSignal()
    timeline_picked = pyqtSignal(object)        # name of a slugcat's timeline, or None for the normal settings
    template_picked = pyqtSignal(str)           # save the room's settings into this region template
    message = pyqtSignal(str)
    tab_changed = pyqtSignal()

    def __init__(self, parent):
        super().__init__("Room settings", parent)
        self.setObjectName("room-settings")
        self.setAllowedAreas(Qt.DockWidgetArea.LeftDockWidgetArea | Qt.DockWidgetArea.RightDockWidgetArea)
        self.room, self.camera, self.cameras, self.loading, self.rows = None, 0, 1, True, []
        inner = QWidget()
        box = QVBoxLayout(inner)
        for title, is_open, settings in SECTIONS:
            head, body = QToolButton(), QWidget()
            head.setText(title if is_open or title in ("Water", "Other") else title + "  (not in the preview)")
            head.setAutoRaise(True)
            head.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
            head.setArrowType(Qt.ArrowType.DownArrow if is_open else Qt.ArrowType.RightArrow)
            head.clicked.connect(lambda _, h=head, b=body: (
                b.setVisible(b.isHidden()),
                h.setArrowType(Qt.ArrowType.RightArrow if b.isHidden() else Qt.ArrowType.DownArrow)))
            body.setVisible(is_open)
            self._rows(body, settings)
            box.addWidget(head)
            box.addWidget(body)
            if title == SECTIONS[0][0]:
                self.effects_head = QLabel()
                self.effects = EffectsBox(self)
                box.addWidget(self.effects_head)
                box.addWidget(self.effects)
        self.template_button = QPushButton("Save as template...")
        self.template_button.setToolTip("Put this room's settings into one of the region's templates, for all rooms that "
                                        "build on it")
        self.template_button.clicked.connect(self._pick_template)
        box.addWidget(self.template_button)
        box.addStretch(1)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setWidget(inner)
        drones = QWidget()
        self._rows(drones, DRONES)
        self.objects, self.sounds = ObjectsTab(self), SoundsTab(self, drones)
        self.tabs = QTabWidget()
        for widget, title in ((scroll, "Room settings"), (self.objects, "Objects"), (self.sounds, "Sound")):
            self.tabs.addTab(widget, title)
        self.tabs.currentChanged.connect(lambda _: (self.refresh(), self.tab_changed.emit()))
        self.timeline_box = calm(QComboBox())
        self.timeline_box.addItem("All slugcats", None)
        for name in TIMELINES:
            self.timeline_box.addItem(f"Only {PLAYER_NAMES.get(name, name)}", name)
        self.timeline_box.setToolTip("A slugcat can have its own settings file for a room, which the game then uses instead of "
                                     "the normal one. It starts as a copy of the normal settings.")
        self.timeline_box.activated.connect(lambda _: self.timeline_picked.emit(self.timeline_box.currentData()))
        for_row = QHBoxLayout()
        for_row.setContentsMargins(8, 6, 8, 4)
        for_row.addWidget(QLabel("Settings for"))
        for_row.addWidget(self.timeline_box, 1)
        self.undo_button, self.save_button = QPushButton("Undo changes"), QPushButton("Save to room")
        self.undo_button.setToolTip("Forget every change that isn't saved yet. Ctrl+Z goes back one step at a time.")
        self.undo_button.clicked.connect(self._undo)
        self.save_button.clicked.connect(self.save)
        buttons = QHBoxLayout()
        buttons.setContentsMargins(8, 4, 8, 6)
        buttons.addWidget(self.undo_button)
        buttons.addWidget(self.save_button)
        outer = QWidget()
        layout = QVBoxLayout(outer)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addLayout(for_row)
        layout.addWidget(self.tabs, 1)
        layout.addLayout(buttons)
        outer.setMinimumWidth(350)
        self.setWidget(outer)
        outer.setEnabled(False)
        self.outer = outer

    def _rows(self, widget, settings):
        grid = QGridLayout(widget)
        grid.setContentsMargins(12, 0, 0, 6)
        grid.setColumnStretch(1, 1)
        for i, (name, label, kind, tip) in enumerate(settings):
            self.rows.append(Row(self, grid, i * 2, name, label, kind, tip))

    def show_room(self, room, camera, cameras):
        self.room, self.camera, self.cameras = room, camera, cameras
        self.refresh()

    def refresh(self):
        """Bring the tab that is open in line with the room."""
        room = self.room
        if not room:
            return
        self.loading = True
        tab = self.tabs.currentWidget()
        if tab is not self.objects:
            for row in self.rows:
                row.show()
        if tab is self.objects or tab is self.sounds:
            tab.refresh()
        else:
            self.effects.refresh()
            self.effects_head.setText(f"More effects: {len(self.effects.cards)}   (not in the preview)")
            self.template_button.setEnabled(bool(room.templates and room.main))
        self.timeline_box.setCurrentIndex(max(0, self.timeline_box.findData(room.timeline)))
        self.loading = False
        self.outer.setEnabled(True)
        who = f", only {PLAYER_NAMES.get(room.timeline, room.timeline)}" if room.timeline else ""
        self.setWindowTitle(f"Room settings: {room.room}{who}")
        for i, (title, line) in enumerate((("Objects", "PlacedObjects"), ("Sound", "AmbientSounds")), 1):
            count = len(room.items(line))
            self.tabs.setTabText(i, f"{title} ({count})" if count else title)
        self.undo_button.setEnabled(bool(room.edits))

    def overlay(self):
        """The tab that wants to draw on the picture, or None."""
        tab = self.tabs.currentWidget()
        return tab if self.room and self.isVisible() and tab in (self.objects, self.sounds) else None

    def after_change(self):
        """A control changed the room. The window answers by calling show_room."""
        self.changed.emit()

    def tell(self, text):
        self.message.emit(text)

    def _pick_template(self):
        names = list(self.room.templates)
        shown = [n.split("_settingstemplate_")[-1].capitalize() for n in names]
        now = self.room.template()
        choice, ok = QInputDialog.getItem(self, "Save as template", "Region template to change:", shown,
                                          names.index(now) if now in names else 0, False)
        if ok:
            self.template_picked.emit(names[shown.index(choice)])

    def _undo(self):
        self.room.discard()
        self.after_change()
