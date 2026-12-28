"""The room links panel: where each exit of the room leads."""
from PyQt6.QtCore import QProcess, Qt, pyqtSignal
from PyQt6.QtWidgets import (QComboBox, QDockWidget, QGridLayout, QLabel, QPushButton, QScrollArea, QVBoxLayout,
                             QWidget)


class ExitBox(QComboBox):
    """Lets the wheel scroll the panel instead of changing the link."""

    def wheelEvent(self, e):
        e.ignore()


class LinksPanel(QDockWidget):
    changed = pyqtSignal()
    save = pyqtSignal()
    update_map = pyqtSignal()

    def __init__(self, parent):
        super().__init__("Room links", parent)
        self.setObjectName("room-links")
        self.setAllowedAreas(Qt.DockWidgetArea.LeftDockWidgetArea | Qt.DockWidgetArea.RightDockWidgetArea)
        self.links, self.room, self.exits, self.boxes, self.shown = None, "", [], [], None
        inner = QWidget()
        box = QVBoxLayout(inner)
        self.intro = QLabel()
        self.intro.setWordWrap(True)
        self.grid = QGridLayout()
        self.grid.setColumnStretch(2, 1)
        self.notes = QLabel()
        self.notes.setWordWrap(True)
        self.notes.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        box.addWidget(self.intro)
        box.addLayout(self.grid)
        box.addSpacing(8)
        box.addWidget(self.notes)
        box.addStretch(1)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setWidget(inner)
        self.undo_button, self.save_button = QPushButton("Undo changes"), QPushButton("Save links")
        self.map_button = QPushButton("Update in-game map")
        self.map_button.setToolTip("Runs your mod's make_map.py. Saving links does this too.")
        self.undo_button.clicked.connect(self._undo)
        self.save_button.clicked.connect(self.save)
        self.map_button.clicked.connect(self.update_map)
        buttons = QGridLayout()
        buttons.setContentsMargins(8, 4, 8, 6)
        buttons.addWidget(self.undo_button, 0, 0)
        buttons.addWidget(self.save_button, 0, 1)
        buttons.addWidget(self.map_button, 1, 0, 1, 2)
        outer = QWidget()
        layout = QVBoxLayout(outer)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(scroll, 1)
        layout.addLayout(buttons)
        outer.setMinimumWidth(330)
        self.setWidget(outer)

    def show_room(self, links, room, exits):
        """links is None when no mod has the room yet."""
        self.links, self.room, self.exits = links, room, exits
        self.refresh()

    def _name(self, target):
        room, number = target
        if number is None:
            return room
        there = self.links.exits_in_file(room) or []
        side = f" ({there[number].side()})" if len(there) == len(self.links.links.get(room, [])) and number < len(there) \
            else ""
        return f"{room}, exit {number + 1}{side}"

    def refresh(self):
        links, room = self.links, self.room.upper()
        self.setWindowTitle(f"Room links: {self.room}")
        rows, notes = [], []
        if links:
            for i, e in enumerate(self.exits):
                now = links.target(room, i)
                options = [("Closed", None)] + [(self._name(t), t) for t in links.choices(room, i)]
                if now and now not in [t for _, t in options]:
                    options.insert(1, (self._name(now), now))
                rows.append((e.side(), now, options, e.mouth is not None))
            notes = links.problems(room)
        changes = links.changes() if links else {}
        state = (room, rows, notes, list(changes), bool(links))
        if state == self.shown:
            return                  # don't close a list the user has open
        self.shown = state
        while self.grid.count():
            old = self.grid.takeAt(0).widget()
            old.hide()              # it is only deleted later on
            old.deleteLater()
        self.boxes = []
        for i, (side, now, options, open_end) in enumerate(rows):
            number, place, box = QLabel(f"<b>{i + 1}</b>"), QLabel(side), ExitBox()
            for text, target in options:
                box.addItem(text, target)
            box.setCurrentIndex([t for _, t in options].index(now))
            box.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
            box.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
            if len(options) == 1:
                box.setToolTip("No other room has a free exit. Close a link somewhere, or add a pipe to another room.")
            box.activated.connect(lambda n, i=i, o=options: self._picked(i, o[n][1]))
            for column, w in enumerate((number, place, box)):
                self.grid.addWidget(w, i, column)
            self.boxes.append(box)
            if not open_end:
                notes.append(f"Exit {i + 1} has no pipe leading to it.")
        self.intro.setText(
            f"No mod has a room called {self.room} yet. Click Send to mod first, then link it here."
            if not links else "This room has no exits. In Rained, end a pipe with a room exit to add one."
            if not self.exits else "Where each exit leads. The numbers are on the picture.")
        self.notes.setText("\n\n".join("⚠ " + n for n in notes))
        n = len(changes)
        self.save_button.setText("Save links" + (f" ({n} room{'s' if n > 1 else ''})" if n else ""))
        self.save_button.setToolTip("Unsaved: " + ", ".join(changes) if n else "No unsaved changes")
        self.save_button.setEnabled(n > 0)
        self.undo_button.setEnabled(bool(links and links.touched))
        self.map_button.setVisible(bool(links and links.map_script()))

    def _picked(self, index, target):
        if target != self.links.target(self.room, index):
            self.links.set(self.room, index, target, self.exits)
            self.refresh()
            self.changed.emit()

    def _undo(self):
        self.links.reload()
        self.links.fit(self.room, self.exits)
        self.refresh()
        self.changed.emit()


class MapMaker(QProcess):
    """Runs the mod's map script in the background. done(worked, last lines of what it said)"""
    done = pyqtSignal(bool, str)

    def __init__(self, parent):
        super().__init__(parent)
        self.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
        self.finished.connect(self._finished)
        self.errorOccurred.connect(lambda e: e == QProcess.ProcessError.FailedToStart
                                   and self.done.emit(False, "The script didn't start."))

    def run(self, command, folder):
        if self.state() != QProcess.ProcessState.NotRunning:
            return
        self.setWorkingDirectory(folder)
        self.start(command[0], command[1:])

    def _finished(self, code, _):
        text = bytes(self.readAll()).decode("utf-8", "replace").strip()
        lines = text.splitlines()
        self.done.emit(code == 0, "\n".join(lines[-1:] if "Traceback" in text else lines[-4:]))
