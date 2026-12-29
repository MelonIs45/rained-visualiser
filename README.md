# Rained visualiser

A window that shows roughly what the Rain World room you're editing in [Rained](https://github.com/pkhead/rained) will look like in the game, updating as you edit.

![The preview window showing a room, with its pipe lines and two rows of buttons below](images/window.png)

## Use it

You need Windows and Rained. It was made with Rained 2.5.1. Rain World itself is only needed for the room settings, the links and sending rooms to a mod.

1. Download the zip from [Releases](https://github.com/MelonIs45/rained-visualiser/releases/latest), unzip it anywhere you can write to, and run `Rained visualiser.exe`. Windows may warn you that it doesn't know the program, because it isn't signed. You can also [run it from source](#running-from-source).
2. The first time only: choose the folder that contains `Rained.exe`. The first picture can take a few minutes, while the drawing code is prepared. After that it starts quickly.
3. The first time only: in Rained, click **Tools > Reload Scripts**, so it loads the live link. Do the same if the bottom bar says Rained has an old script.

Keep both open. The bottom bar says `live` when unsaved edits are coming through. Without the live link it shows the last level you opened, and refreshes when you save.

- **Follow Rained's view** shows the same area as your editor. **Game camera** shows exactly one game screen. Drag or scroll for a free view.
- **Palette** is the game palette number. It starts at the one the room has in the game.
- **Room settings** opens a panel with the settings the game reads for the room. Changes show in the picture but aren't saved. Bold means unsaved, and `↺` goes back to the default, which usually comes from the region's template.
- **Save to room** writes the changes to the room's settings file in your mod (`<room>_settings.txt`). Every other line stays as it was. To see it in the game, load the room again.
- **Room links** opens a panel for choosing where each exit leads. See below.
- **Region map** opens a window with every room of the region. See below.
- **Send to mod** renders the room and puts it in your mod. **Send changed** does that for several rooms at once. See below.
- **Pipe lines** shows the route of every pipe and the symbol in its entrance: an arrow for a pipe within the room, three bars for a room exit. Dens have no symbol, as in the game. The lines are always lit here; in the game they are dark until a pulse or a creature runs along them.
- **Real render when idle** runs Rained's own renderer in the background once you pause, then swaps the result in. It takes about 20 seconds and is cancelled if you edit again.
- The **green line** under the picture shows how far sending to your mod is. Rained only reports when each camera is done, so in between it is an estimate from your earlier renders.

To look at one file without the live link, drop a level's `.txt` onto the program, or run it with the path: `"Rained visualiser.exe" path\to\room.txt`

## What the estimate leaves out

The bottom bar lists anything in the room that isn't drawn accurately. Until the real render arrives:

- **The rainbow sheen** along edges (grime) is missing.
- **Effects that wear things down or drip**, such as Slime, Rust and Erode, are drawn roughly while you edit. A second after you stop, the preview draws the room again and they land in the same places as in the real render. In large rooms with many effects that takes a few seconds.
- **Black goo:** the ragged edge has a slightly different shape. Around open air it's the same.
- **Wires, chains and other effects that hang between screens** are drawn as if one camera sees the whole room. A real render can draw them a little differently for each camera.
- **Your own effects** from `Effects/Init.txt` are drawn too, but that hasn't been tested yet.
- **Larger Sign tiles:** the small specks in their glow are missing.
- **Moss Hang and Fez Tree props:** the shape is right, but single strands and leaves differ.
- **Your own materials:** `#texture`, `#block`, `#slope` and `#floor` are drawn; `#trash`, `#pipelike`, `#densePipelike`, `#autofit` and `#pattern` aren't.
- **Pictures with very many colours** get slightly rounded ones.
- **Pieces that overlap**, such as dirt or trash, can be stacked in a different order after you edit the room. Reopening the room puts them in the render's order.

Everything else is drawn the way the renderer does it: all of Rained's materials, tiles, props and effects, with the random parts in the same places as in the real render.

Water is a flat blue tint. With **Is Water In Front** off in Rained, the front faces of layer 1 stay dry, as in the game.

## What the settings panel previews

![The Room settings panel open beside a room, with two unsaved changes in bold](images/room-settings.png)

- **In the picture:** palette, fade palette, clouds, darkness, brightness, contrast, desaturation and hue. Clouds are one frozen moment; in the game they move.
- **Only once the real render has arrived:** grime. Effect colours show right away.
- **Not shown:** rain, water, sound, random items and smooth terrain. You can still change and save them.
- Effects, placed objects, sounds and triggers are for the game's dev tools. Some effects change how the room looks, and the preview doesn't show those.

## Sending a room to your mod

**Send to mod** renders every camera of the room as it is in the editor now, unsaved changes included, and replaces the copy in your mod. Click the button again to cancel. Your mod isn't touched until the render has worked.

- A new room goes in `world/<region>-rooms`. Its name has to start with the region's code, like `su_fan3` for Outskirts.
- If the exits changed, or the room isn't linked yet, **Room links** opens so you can sort that out. Otherwise the in-game map is updated.
- Load the room again in the game to see it. If the links or the map changed, turn the mod off and on in Remix first.
- The version it replaced is kept in the `previous` folder next to the program. Only the last one is kept.
- It doesn't save your Rained project, so still save that yourself.

**Send changed** does this for several rooms, one after another. It lists the rooms in the same folder as the level that is open, with the ones you've changed since they were last sent already ticked. The number on the button is how many there are.

- It uses the levels as they were last saved, so save in Rained first. You can keep editing while it works.
- Rooms that aren't in a mod yet are listed too, but not ticked.
- At the end it updates the in-game map once, and lists any links that need another look.
- If you cancel, the rooms that were already done stay in your mod.

## Linking rooms

![The Room links panel, with a small map of the room the chosen exit could lead to](images/room-links.png)

The room has to be in your mod already. Each exit gets a number on the picture (yellow is linked, grey is closed).

1. Click an exit's number, on the picture or in the panel. The panel shows a small map of every room it could lead to.
2. Click the white number of the pipe it should lead to, or pick from the list next to the exit. The other room is changed to match. Yellow is the exit it leads to now, and grey ones are taken.
3. **Save links** writes `world_<region>.txt` in your mod, then runs the mod's `make_map.py`, if it has one, to update the in-game map.
4. Turn the mod off and on in Remix.

- If you add, move or remove a pipe in Rained, the links follow their pipes, and the panel shows what needs saving.
- The number of exits in the world file must match the rendered room in your mod. The panel warns you when it doesn't: click **Send to mod**, then **Save links**.
- The game's own rooms are only offered if they have a free exit. Gates aren't offered, and two rooms can only be linked once.

## Region map

![Every room of Outskirts on one map, with lines between linked pipes and the mod's rooms in yellow](images/region-map.png)

**Region map** shows all the rooms of the open room's region, drawn like the small maps in **Room links**, with a line between each pair of linked pipes.

- Scroll to zoom and drag to move. Double-click a room to go to it. Zoom in to see the exit numbers: yellow is linked, white is closed.
- Rooms from your mod and their links are yellow, and the room that is open in Rained has a yellow frame. Point at a room to see where its exits lead.
- It follows what you do in Rained and in **Room links**, including links you haven't saved yet.
- Rooms are placed about where the game's dev tools show them, then moved apart so none overlap. So it isn't laid out exactly like the in-game map.
- New rooms that aren't on the game's map yet are placed next to a room they're linked to.

## How it works

- `plugin/live-preview.lua` is copied to Rained's `scripts/autoload` folder. While the window is open, it writes changed cells, the view position and level snapshots to `live/`. It never writes to your level files or marks them as saved. To remove the live link, delete that copy.
- `undokeys.py` checks whether Rained's undo or redo shortcut is pressed, so the preview can follow an undo of light and effects, which Rained doesn't report to scripts. It checks only those keys, only while Rained is the window in front, and stores nothing.
- `roomlinks.py`, `linkspanel.py` and `roommap.py` handle the links between rooms, `regionmap.py` is the region map, `roomsender.py` and `senddialog.py` render rooms for the mod, and `progress.py` is the green line. `sent.json` notes what was last sent, to tell which rooms have changed.
- `roomsettings.py` and `settingspanel.py` handle the game's room settings, `level.py` reads the level files, `renderer.py`, `materials.py`, `propdraw.py`, `effects.py`, `erosion.py` and `kernels.py` draw the estimate, and `rained_visualiser.py` is the window.
- `effect_scripts.py` holds the renderer's own scripts for plants, wires and other growths. `tools/translate_effects.py` turned them into Python, and `lingo.py` gives them what they expect from the renderer.
- The real render briefly puts `zz_rained_visualiser_tmp` files in Rained's `Data/Levels` folder, then deletes them.
- The `.exe` keeps its prepared drawing code in `%LOCALAPPDATA%\numba`. It is safe to delete: the next start is just slower.
- `runscript.py` runs a mod's `make_map.py` for the `.exe`, which has no separate Python.

## Running from source

You need Python 3.12 or newer. In this folder:

```
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

Then double-click `Rained visualiser.bat`. `build.bat` makes the `.exe`.

## Licence

[GPL-3.0](LICENSE). The download includes [PyQt6](https://www.riverbankcomputing.com/software/pyqt/) and Qt, NumPy, Numba and Pillow, which have their own licences.

`effect_scripts.py` was made from the scripts of the Rain World community editor, as they are in [Drizzle](https://github.com/pkhead/Drizzle), which has the [MIT licence](LICENSE-Drizzle.txt).

This is a fan-made tool. It isn't connected to Videocult or to Rained, and contains no files from the game.
