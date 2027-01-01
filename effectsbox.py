"""The list of room effects in the room settings panel."""
from PyQt6.QtWidgets import QHBoxLayout, QLabel, QToolButton, QVBoxLayout, QWidget

import devdata
from controls import Form, Picker, clear
from objectfields import choice, percent, text, whole
from roomitems import RIPPLE, Effect, sliders
from roomsettings import SCREEN_EFFECTS

NOTES = {"own": "", "override": "replaces the region's", "region": "from the region"}


class EffectsBox(QWidget):
    """Every effect except the few that are previewed."""

    def __init__(self, panel):
        """panel.room has the room, and panel.after_change() is called after every change."""
        super().__init__()
        self.panel, self.shown, self.cards = panel, None, {}
        self.picker = Picker("Add an effect")
        # the ones that are previewed have their own sliders at the top of the panel
        self.picker.fill({g: [n for n in names if n not in SCREEN_EFFECTS] for g, names in devdata.EFFECTS.items()})
        self.picker.picked.connect(self.add)
        self.list = QVBoxLayout()
        self.list.setSpacing(6)
        box = QVBoxLayout(self)
        box.setContentsMargins(12, 0, 0, 6)
        box.addWidget(self.picker)
        box.addLayout(self.list)

    # ---- changes ---------------------------------------------------------------------------------------------------

    def _find(self, name):
        return next((e for e, _ in self.panel.room.effects() if e.name == name), None)

    def _put(self, effect, step=None):
        """Store an effect as the room's own, in place of the one it may already have."""
        own = [Effect(t) for t in self.panel.room.items("Effects")]
        texts = [effect.text if e.name == effect.name else e.text for e in own]
        if effect.name not in [e.name for e in own]:
            texts.append(effect.text)
        self.panel.room.set_items("Effects", texts, step)
        self.panel.after_change()

    def add(self, name):
        if not self._find(name):
            self._put(Effect.new(name))

    def remove(self, name):
        texts = [t for t in self.panel.room.items("Effects") if Effect(t).name != name]
        self.panel.room.set_items("Effects", texts)
        self.panel.after_change()

    def _amount(self, name, i, value):
        effect = self._find(name)
        if effect:
            self._put(effect.with_amount(i, float(value)), f"{name} {i}")

    def _part(self, name, i, value):
        effect = self._find(name)
        if effect:
            self._put(effect.with_part(i, value.replace("-", "") or "NULL"), f"{name} part {i}")

    # ---- showing ---------------------------------------------------------------------------------------------------

    def refresh(self):
        room = self.panel.room
        effects = [(e, source) for e, source in room.effects() if e.name not in SCREEN_EFFECTS]
        if room is not self.shown:
            clear(self.list)
            self.shown, self.cards = room, {}
        # cards stay where they are, so a slider isn't replaced while it is being dragged
        names = {e.name for e, _ in effects}
        for name in [n for n in self.cards if n not in names]:
            self.cards.pop(name).hide()
        for effect, source in effects:
            if effect.name not in self.cards:
                self.cards[effect.name] = Card(self, effect.name)
                self.list.addWidget(self.cards[effect.name])
            self.cards[effect.name].show_effect(effect, source)
        self.picker.mark(names)


class Card(QWidget):
    """One effect with its amounts."""

    def __init__(self, owner, name):
        super().__init__()
        self.name, self.form = name, Form()
        self.title, self.drop = QLabel(), QToolButton()
        self.drop.setAutoRaise(True)
        self.drop.clicked.connect(lambda: owner.remove(name))
        head = QHBoxLayout()
        head.addWidget(self.title, 1)
        head.addWidget(self.drop)
        box = QVBoxLayout(self)
        box.setContentsMargins(0, 0, 0, 0)
        box.setSpacing(1)
        box.addLayout(head)
        box.addLayout(self.form.grid)
        if name == RIPPLE:
            for field in (choice(4, "Goes to timeline", [("Not set", "NULL")] + devdata.TIMELINES),
                          text(5, "Goes to region"), text(6, "Goes to room"), percent(7, "Trail"),
                          text(8, "Screen for each camera"), whole(9, "Palette", 0, 999999), percent(10, "Palette amount")):
                self.form.value(field, lambda e, f=field: e.part(f.index), lambda v, f=field: owner._part(name, f.index, v))
        else:
            for i, (label, _) in enumerate(sliders(name)):
                self.form.value(percent(i, label), lambda e, i=i: str(e.amounts[i]),
                                lambda v, i=i: owner._amount(name, i, v))

    def show_effect(self, effect, source):
        self.title.setText(f"<b>{self.name}</b>" + (f"  <i>{NOTES[source]}</i>" if NOTES[source] else ""))
        self.title.setToolTip("" if source != "region" else
                              "Every room that builds on the region's template has this effect. Changing it here gives this "
                              "room its own amount. It can't be removed, but it can be set to 0.")
        self.drop.setText("↺" if source == "override" else "✕")
        self.drop.setToolTip("Go back to what the region has" if source == "override" else "Remove this effect")
        self.drop.setVisible(source != "region")
        self.form.show(effect)
