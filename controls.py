"""Building blocks for the room settings panel: one control per value, and a searchable list of things to add."""
import glob
import os
import re

from PyQt6.QtCore import QEvent, QObject, Qt, pyqtSignal
from PyQt6.QtGui import QKeySequence
from PyQt6.QtWidgets import (QAbstractSpinBox, QCheckBox, QComboBox, QDoubleSpinBox, QGridLayout, QHBoxLayout, QLabel,
                             QLineEdit, QPushButton, QSlider, QSpinBox, QToolButton, QTreeWidget, QTreeWidgetItem,
                             QVBoxLayout, QWidget)

import devdata
import roomsettings
from roomitems import number, to_float

PLAYER_NAMES = {"White": "Survivor", "Yellow": "Monk", "Red": "Hunter", "Gourmand": "Gourmand", "Artificer": "Artificer",
                "Rivulet": "Rivulet", "Spear": "Spearmaster", "Saint": "Saint", "Watcher": "Watcher", "Inv": "Inv"}
LABEL = 118                                 # width of the labels
STEPS = 400                                 # positions of a slider


class NoWheel(QObject):
    """Lets the wheel scroll the panel instead of changing whatever is under the mouse, and leaves Ctrl+Z to the window."""

    def eventFilter(self, widget, event):
        if event.type() == QEvent.Type.Wheel and (isinstance(widget, (QSlider, QComboBox)) or not widget.hasFocus()):
            event.ignore()
            return True
        if event.type() == QEvent.Type.ShortcutOverride and isinstance(widget, QAbstractSpinBox) and \
                (event.matches(QKeySequence.StandardKey.Undo) or event.matches(QKeySequence.StandardKey.Redo)):
            event.ignore()      # a number box would only undo its own text
            return True
        return False


NO_WHEEL = NoWheel()


class Decimals(QDoubleSpinBox):
    """Shows 100 instead of 100.00."""

    def textFromValue(self, value):
        return number(float(value), self.decimals())


def calm(widget):
    widget.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
    widget.installEventFilter(NO_WHEEL)
    return widget


def clean(text):
    """Text without the characters that separate values in the file."""
    return re.sub(r"><|[~<>|,\r\n]|: ", "", text).strip()


def clear(layout):
    """Remove everything from a layout."""
    while layout.count():
        item = layout.takeAt(0)
        if item.widget():
            item.widget().hide()            # it is only deleted later on
            item.widget().deleteLater()
        elif item.layout():
            clear(item.layout())


def assets(game_dir, folder, endings):
    """Names of the files in a folder of the game and all its mods."""
    if not game_dir:
        return []
    mods = roomsettings.mods_folder(game_dir)
    found = {}
    for place in [os.path.dirname(mods)] + glob.glob(os.path.join(glob.escape(mods), "*")):
        try:
            for name in os.listdir(os.path.join(place, folder)):
                if name.lower().endswith(endings):
                    found.setdefault(name.lower(), name)
        except OSError:
            pass
    return sorted(found.values(), key=str.lower)


class ValueControl:
    """The control for one objectfields.Field. It shows and gives back the text that is in the file."""

    def __init__(self, field, changed):
        """changed(text) is called when the user changes the value."""
        self.field, self.changed, self.loading, self.empty = field, changed, False, ""
        self.widget = QWidget()
        row = QHBoxLayout(self.widget)
        row.setContentsMargins(0, 0, 0, 0)
        self.slider = None
        kind = field.kind
        if kind in ("percent", "number", "whole"):
            self.low, self.high = field.low, field.high
            if kind == "whole":
                self.box = QSpinBox()
            else:
                self.box = Decimals()
                self.box.setDecimals(1 if kind == "percent" or (self.high - self.low) * field.scale > 50 else 2)
                self.box.setSingleStep(1 if (self.high - self.low) * field.scale > 20 else 0.1)
            if kind == "percent":
                self.box.setSuffix("%")
            self.box.setRange(round(self.low * field.scale) if kind == "whole" else self.low * field.scale,
                              round(self.high * field.scale) if kind == "whole" else self.high * field.scale)
            self.box.setKeyboardTracking(False)
            self.box.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.NoButtons)
            self.box.setMinimumWidth(66)
            self.box.valueChanged.connect(self._typed)
            if (self.high - self.low) * field.scale <= 2500:
                self.slider = QSlider(Qt.Orientation.Horizontal)
                self.slider.setRange(0, STEPS)
                self.slider.valueChanged.connect(self._slid)
                row.addWidget(calm(self.slider), 1)
                self.box.setMaximumWidth(80)
            row.addWidget(calm(self.box), 0 if self.slider else 1)
        elif kind == "choice":
            self.box = QComboBox()
            self.box.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
            for shown, saved in field.options:
                self.box.addItem(shown, saved)
            self.box.activated.connect(lambda _: self._give(self.box.currentData()))
            row.addWidget(calm(self.box), 1)
        elif kind == "switch":
            self.box = QCheckBox("On")
            self.box.toggled.connect(lambda on: self._give(field.options[0 if on else 1]))
            row.addWidget(self.box, 1)
        elif kind == "players":
            grid = QGridLayout()
            grid.setVerticalSpacing(1)
            self.boxes = {}
            for i, name in enumerate(devdata.PLAYERS):
                box = QCheckBox(PLAYER_NAMES[name])
                box.toggled.connect(lambda _: self._give([n for n, b in self.boxes.items() if b.isChecked()]))
                self.boxes[name] = box
                grid.addWidget(box, i // 2, i % 2)
            row.addLayout(grid, 1)
        elif field.options:
            self.box = QComboBox()
            self.box.setEditable(True)
            self.box.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
            self.box.addItems(field.options)
            self.box.activated.connect(lambda _: self._text(self.box.currentText()))
            self.box.lineEdit().editingFinished.connect(lambda: self._text(self.box.currentText()))
            row.addWidget(calm(self.box), 1)
        else:
            self.box = QLineEdit()
            self.box.editingFinished.connect(lambda: self._text(self.box.text()))
            row.addWidget(self.box, 1)

    def _give(self, value):
        if not self.loading:
            self.changed(value)

    def _text(self, text):
        text = clean(text) or self.empty
        if text != self.now:
            self.now = text
            self._give(text)

    def _slid(self, position):
        if self.loading:
            return
        value = self.low + (self.high - self.low) * position / STEPS
        value = round(value) if self.field.kind == "whole" else round(value, 4)
        self.show(number(value), own=True)
        self._give(number(value))

    def _typed(self, value):
        if self.loading:
            return
        value = value if self.field.kind == "whole" else round(value / self.field.scale, 5)
        self._give(number(value))

    def show(self, value, own=False):
        """Bring the control in line with the file, without counting that as a change."""
        kind, self.loading = self.field.kind, True
        if kind in ("percent", "number", "whole"):
            v = to_float(value)
            shown = round(v) if kind == "whole" else v * self.field.scale
            if shown < self.box.minimum() or shown > self.box.maximum():      # unusual, but it is what the file says
                limit = 2 ** 31 - 1
                shown = max(-limit, min(limit, shown))
                self.box.setRange(min(shown, self.box.minimum()), max(shown, self.box.maximum()))
            self.box.setValue(shown)
            if self.slider and not own:
                self.slider.setValue(round(max(0, min(1, (v - self.low) / (self.high - self.low))) * STEPS))
        elif kind == "choice":
            at = self.box.findData(value)
            if at < 0:
                self.box.addItem(value or "(nothing)", value)
                at = self.box.count() - 1
            self.box.setCurrentIndex(at)
        elif kind == "switch":
            self.box.setChecked(value.lower() == self.field.options[0].lower())
        elif kind == "players":
            for name, box in self.boxes.items():
                box.setChecked(name in value)
        else:
            self.empty = "NULL" if value == "NULL" else self.empty
            self.now = value
            line = self.box.lineEdit() if isinstance(self.box, QComboBox) else self.box
            if not line.hasFocus():
                line.setText("" if value == "NULL" else value)
        self.loading = False


class Form:
    """Labels and controls below each other."""

    def __init__(self):
        self.grid = QGridLayout()
        self.grid.setContentsMargins(0, 0, 0, 0)
        self.grid.setColumnStretch(1, 1)
        self.updates = []           # functions that bring one control in line with the item that is shown
        self.line = 0

    def clear(self):
        clear(self.grid)
        self.updates, self.line = [], 0

    def add(self, label, widget):
        if label:
            label = QLabel(label)
            label.setWordWrap(True)
            label.setFixedWidth(LABEL)
            label.setMinimumHeight(label.heightForWidth(LABEL))
            self.grid.addWidget(label, self.line, 0)
            self.grid.addWidget(widget, self.line, 1)
        else:
            self.grid.addWidget(widget, self.line, 0, 1, 2)
        # otherwise a long form is squeezed into the panel instead of scrolling
        high = widget.heightForWidth(300) if isinstance(widget, QLabel) and widget.wordWrap() else widget.sizeHint().height()
        widget.setMinimumHeight(high)
        self.line += 1
        return widget

    def value(self, field, get, changed):
        """A control for a field. get(item) gives the text to show."""
        control = ValueControl(field, changed)
        self.updates.append(lambda item: control.show(get(item)))
        self.add(field.label, control.widget)
        return control

    def buttons(self, *pairs):
        """A row of buttons: (text, tooltip, function)."""
        holder = QWidget()
        row = QHBoxLayout(holder)
        row.setContentsMargins(0, 0, 0, 0)
        made = []
        for text, tip, function in pairs:
            button = QPushButton(text)
            button.setToolTip(tip)
            button.clicked.connect(lambda _, f=function: f())
            row.addWidget(button)
            made.append(button)
        self.add("", holder)
        return made

    def show(self, item):
        for update in self.updates:
            update(item)


class Picker(QWidget):
    """A button that opens a searchable list, for choosing something to add."""
    picked = pyqtSignal(str)

    def __init__(self, title, button="Add"):
        super().__init__()
        self.head = QToolButton()
        self.head.setText(title)
        self.head.setAutoRaise(True)
        self.head.setCheckable(True)
        self.head.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        self.head.setArrowType(Qt.ArrowType.RightArrow)
        self.body = QWidget()
        self.search = QLineEdit()
        self.search.setPlaceholderText("Search")
        self.search.setClearButtonEnabled(True)
        self.tree = QTreeWidget()
        self.tree.setHeaderHidden(True)
        self.tree.setIndentation(14)
        self.tree.setMinimumHeight(190)
        self.button = QPushButton(button)
        self.button.setEnabled(False)
        self.extra = QHBoxLayout()
        self.extra.setContentsMargins(0, 0, 0, 0)
        self.extra.addWidget(self.button)
        box = QVBoxLayout(self.body)
        box.setContentsMargins(0, 0, 0, 6)
        for w in (self.search, self.tree):
            box.addWidget(w)
        box.addLayout(self.extra)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(2)
        outer.addWidget(self.head)
        outer.addWidget(self.body)
        self.body.hide()
        self.head.toggled.connect(self._open)
        self.search.textChanged.connect(self._filter)
        self.search.returnPressed.connect(self._first)
        self.tree.currentItemChanged.connect(lambda item, _: self.button.setEnabled(bool(item) and item.childCount() == 0))
        self.tree.itemDoubleClicked.connect(lambda item, _: self._pick(item))
        self.button.clicked.connect(lambda: self._pick(self.tree.currentItem()))

    def fill(self, groups):
        """groups: {title: [name]}. A single group is shown without its title."""
        self.tree.clear()
        for title, names in groups.items():
            parent = self.tree.invisibleRootItem() if len(groups) == 1 else QTreeWidgetItem(self.tree, [title])
            for name in names:
                QTreeWidgetItem(parent, [name])
        self._filter(self.search.text())

    def mark(self, names):
        """Show in bold what the room already has."""
        for item in self._items():
            font = item.font(0)
            if font.bold() != (item.text(0) in names):
                font.setBold(item.text(0) in names)
                item.setFont(0, font)

    def _items(self):
        root = self.tree.invisibleRootItem()
        for i in range(root.childCount()):
            item = root.child(i)
            if item.childCount():
                yield from (item.child(j) for j in range(item.childCount()))
            else:
                yield item

    def _open(self, on):
        self.body.setVisible(on)
        self.head.setArrowType(Qt.ArrowType.DownArrow if on else Qt.ArrowType.RightArrow)
        if on:
            self.search.setFocus()

    def _filter(self, text):
        words = text.lower().split()
        for item in self._items():
            item.setHidden(not all(w in item.text(0).lower() for w in words))
        root = self.tree.invisibleRootItem()
        for i in range(root.childCount()):
            group = root.child(i)
            if group.childCount():
                group.setHidden(all(group.child(j).isHidden() for j in range(group.childCount())))
                group.setExpanded(bool(words))

    def _first(self):
        """Enter in the search field takes the first result."""
        item = next((i for i in self._items() if not i.isHidden()), None)
        if item:
            self.tree.setCurrentItem(item)
            self._pick(item)

    def _pick(self, item):
        if item and item.childCount() == 0:
            self.picked.emit(item.text(0))
