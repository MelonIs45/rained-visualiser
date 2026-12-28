"""The room settings panel: every setting the game reads for a room, with the visible ones previewed live."""
from PyQt6.QtCore import QEvent, Qt, pyqtSignal
from PyQt6.QtWidgets import (QCheckBox, QComboBox, QDockWidget, QGridLayout, QHBoxLayout, QLabel, QLineEdit,
                             QPushButton, QScrollArea, QSlider, QSpinBox, QToolButton, QVBoxLayout, QWidget)

from roomsettings import DANGERS, PACKED

P = "percent"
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
        ("WaterReflectionAlpha", "Reflection", P, ""),
        ("WetTerrain", "Wet terrain", "wet", "Ripples on surfaces below the water line."),
    ]),
    ("Sound", False, [
        ("BkgDroneVolume", "Background drone", P, ""),
        ("BkgDroneNoThreatVolume", "Drone without threat", P, ""),
    ]),
    ("Random items", False, [
        ("RandomItemDensity", "Amount", P, "How many rocks and spears appear."),
        ("RandomItemSpearChance", "Spear chance", P, ""),
    ]),
    ("Smooth terrain (Watcher)", False, [
        ("TerrainPalette", "Palette", "text", "Name of a terrain palette."),
        ("TerrainFadePalette", "Fade palette", "text", "Name, then an amount for each camera, separated by commas."),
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
            self.amount = QSlider(Qt.Orientation.Horizontal)
            self.amount.setRange(0, 200)
            self.amount.valueChanged.connect(lambda _: self.fade_changed())
            self.number = QLabel()
            self.extra = [QLabel("    amount, this camera"), self.amount]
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
            w.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
            w.installEventFilter(panel)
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

    def changed(self, value):
        if not self.panel.loading:
            self.panel.room.set(self.name, value)
            self.panel.after_change()

    def text_changed(self):
        text = self.control.text().strip()
        if text != (self.panel.room.get(self.name) or "") if self.panel.room else False:
            self.changed(text or None)

    def fade_changed(self):
        if self.panel.loading:
            return
        palette = self.control.value()
        if palette < 0:
            return self.changed(None)
        old = self.panel.room.fade()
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
        elif self.kind == "fade":
            fade = room.fade()
            amounts = fade[1] if fade else []
            amount = amounts[self.panel.camera] if self.panel.camera < len(amounts) else 0.0
            self.control.setValue(fade[0] if fade else -1)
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
        font.setBold(name in room.edits)
        self.label.setFont(font)
        self.reset.setEnabled(own is not None)
        source = "Not saved yet." if name in room.edits else "Set in this room." if own is not None else \
            f"Default, from {room.template() or 'the game'}."
        for w in [self.label, self.control] + self.extra:
            w.setToolTip(f"{self.tip}{source}\nName in the file: {name}")
        self.reset.setToolTip("Go back to the default")


class SettingsPanel(QDockWidget):
    changed = pyqtSignal()
    save = pyqtSignal()

    def __init__(self, parent):
        super().__init__("Room settings", parent)
        self.setObjectName("room-settings")
        self.setAllowedAreas(Qt.DockWidgetArea.LeftDockWidgetArea | Qt.DockWidgetArea.RightDockWidgetArea)
        self.room, self.camera, self.cameras, self.loading, self.rows = None, 0, 1, True, []
        inner = QWidget()
        box = QVBoxLayout(inner)
        for title, is_open, settings in SECTIONS:
            head, body = QToolButton(), QWidget()
            head.setText(title if is_open or title == "Other" else title + "  (not in the preview)")
            head.setAutoRaise(True)
            head.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
            head.setArrowType(Qt.ArrowType.DownArrow if is_open else Qt.ArrowType.RightArrow)
            head.clicked.connect(lambda _, h=head, b=body: (
                b.setVisible(b.isHidden()),
                h.setArrowType(Qt.ArrowType.RightArrow if b.isHidden() else Qt.ArrowType.DownArrow)))
            body.setVisible(is_open)
            grid = QGridLayout(body)
            grid.setContentsMargins(12, 0, 0, 6)
            grid.setColumnStretch(1, 1)
            for i, (name, label, kind, tip) in enumerate(settings):
                self.rows.append(Row(self, grid, i * 2, name, label, kind, tip))
            box.addWidget(head)
            box.addWidget(body)
        self.packed = QLabel()
        self.packed.setWordWrap(True)
        box.addWidget(self.packed)
        box.addStretch(1)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setWidget(inner)
        self.undo_button, self.save_button = QPushButton("Undo changes"), QPushButton("Save to room")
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
        layout.addWidget(scroll, 1)
        layout.addLayout(buttons)
        outer.setMinimumWidth(330)
        self.setWidget(outer)
        inner.setEnabled(False)
        self.inner = inner

    def eventFilter(self, widget, event):
        """Let the wheel scroll the panel instead of changing whatever is under the mouse."""
        if event.type() == QEvent.Type.Wheel and (isinstance(widget, (QSlider, QComboBox)) or not widget.hasFocus()):
            event.ignore()
            return True
        return super().eventFilter(widget, event)

    def show_room(self, room, camera, cameras):
        self.room, self.camera, self.cameras = room, camera, cameras
        self.refresh()

    def refresh(self):
        if not self.room:
            return
        self.loading = True
        for row in self.rows:
            row.show()
        self.loading = False
        self.inner.setEnabled(True)
        self.setWindowTitle(f"Room settings: {self.room.room}")
        lists = [f"{name}: {len([i for i in self.room.file[name].split(', ') if i.strip()])}"
                 for name in PACKED if name in self.room.file]
        self.packed.setText("Edit effects, objects, sounds and triggers in the game's dev tools. Saving here leaves "
                            "them as they are." + ("\nIn this room: " + ", ".join(lists) if lists else ""))
        self.undo_button.setEnabled(bool(self.room.edits))

    def after_change(self):
        self.refresh()
        self.changed.emit()

    def _undo(self):
        self.room.edits.clear()
        self.after_change()
