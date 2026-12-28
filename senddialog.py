"""Asks which rooms to send to the mod."""
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QDialog, QDialogButtonBox, QLabel, QListWidget, QListWidgetItem, QVBoxLayout

NOTES = {"changed": "changed since it was sent", "new": "not in a mod yet", "same": "up to date"}


class SendDialog(QDialog):
    def __init__(self, parent, rooms):
        """rooms: roomsender.Projects.look(). The changed ones start ticked."""
        super().__init__(parent)
        self.setWindowTitle("Send rooms to mod")
        intro = QLabel("These are sent as they were last saved in Rained, so save your work there first. They are "
                       "rendered one after another, and you can keep editing meanwhile.")
        intro.setWordWrap(True)
        self.list = QListWidget()
        for room in sorted(rooms, key=lambda r: (list(NOTES).index(r.state), r.name)):
            item = QListWidgetItem(f"{room.name}  -  {NOTES[room.state]}")
            item.setFlags(Qt.ItemFlag.ItemIsUserCheckable | Qt.ItemFlag.ItemIsEnabled)
            item.setCheckState(Qt.CheckState.Checked if room.state == "changed" else Qt.CheckState.Unchecked)
            item.setData(Qt.ItemDataRole.UserRole, room)
            self.list.addItem(item)
        self.buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        self.send = self.buttons.button(QDialogButtonBox.StandardButton.Ok)
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        self.list.itemChanged.connect(self._count)
        layout = QVBoxLayout(self)
        layout.addWidget(intro)
        layout.addWidget(self.list, 1)
        layout.addWidget(self.buttons)
        self.resize(420, 320)
        self._count()

    def chosen(self):
        items = [self.list.item(i) for i in range(self.list.count())]
        return [i.data(Qt.ItemDataRole.UserRole) for i in items if i.checkState() == Qt.CheckState.Checked]

    def _count(self):
        n = len(self.chosen())
        self.send.setText(f"Send {n} room{'' if n == 1 else 's'}" if n else "Send")
        self.send.setEnabled(n > 0)
