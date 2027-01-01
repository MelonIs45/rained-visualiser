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
- **Room settings** opens a panel with the room's settings, objects and sounds, as in the game's dev tools. [See below](#room-settings-objects-and-sounds). Nothing is saved until you click **Save to room**. Bold means unsaved, and `↺` goes back to the default, which usually comes from the region's template.
- **Save to room** writes the changes to the room's settings file in your mod (`<room>_settings.txt`). Every other line stays as it was. To see it in the game, load the room again.
- **Room links** opens a panel for choosing where each exit leads. See below.
- **Region map** opens a window with every room of the region. See below.
- **Send to mod** renders the room and puts it in your mod. **Send changed** does that for several rooms at once. See below.
- **Pipe lines** shows the route of every pipe and the symbol in its entrance: an arrow for a pipe within the room, three bars for a room exit. Dens have no symbol, as in the game. The lines are always lit here; in the game they are dark until a pulse or a creature runs along them.
- **Moving water** lets waves and waterfalls move. Untick it to freeze them where they are, which also saves some processor time. The choice is remembered.
- **Graphics card** lets your graphics card draw the picture, so water moves as smoothly as your screen can show it. It needs OpenGL 4.1, which most graphics cards from the last ten years have. If the card can't be used, the processor draws instead, at up to 40 pictures a second, and the box's tooltip says why. The choice is remembered.
- The **fps** counter at the bottom shows how many pictures were drawn in the last second. The picture is only drawn when something in it changes, so it reads 0 in a room where nothing moves.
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

Water takes its colours from the room's palette and gets lighter or darker with depth, as in the game. The glints below the surface stand still. With **Is Water In Front** off in Rained, the front faces of layer 1 stay dry, as in the game.

## Room settings, objects and sounds

![The Room settings panel open beside a room, with two unsaved changes in bold](images/room-settings.png)

The panel does what the Room Settings, Objects and Sound tabs of the game's dev tools do, without starting the game. Triggers are the one tab it leaves out: they stay in the file as they are.

- **Settings for** chooses between the normal settings and those of one slugcat. A slugcat with its own file (`<room>_settings-<Timeline>.txt`) uses only that one, so it starts as a copy of the normal settings.
- **Ctrl+Z** and **Ctrl+Y** go back and forward one step. **Undo changes** forgets everything that isn't saved.

**Room settings** also has every effect. Effects marked *from the region* come from the region's template; change one and the room gets its own version. **Save as template** puts the room's settings into one of the region's templates. That changes every room that builds on the template, including the game's own rooms while your mod is on. The file is written in your mod, never in the game's folder.

![The Objects tab with a light source chosen, and its outline on the picture](images/objects.png)

**Objects** has every kind of object in the dev tools. New ones land in the middle of the picture.

- Drag an object to move it, and its white squares to change its size or shape. The arrow keys move it by 1 pixel, with Shift by 20. Delete removes it.
- Curves and floating debris have buttons to add and remove points.
- On terrain handles, hold Shift while dragging to keep both sides straight, or Ctrl to also keep them equally long.
- An object this program doesn't know, for instance from a mod, can be moved, and its data is shown as text.

**Sound** has the background drone and the ambient sounds: everywhere, from one direction or from one spot. **Listen** plays a sound in the program Windows uses for sound files.

What you see in the picture:

- **Previewed:** palette, fade palette, clouds, darkness, brightness, contrast, desaturation, hue and effect colours. Clouds are one frozen moment; in the game they move.
- **Waves** move on the water with the room's wave settings, at the speed and in the colours of the game. Waves made by creatures and rain are missing, and so are air pockets, water cutoffs and inverted water.
- **Only once the real render has arrived:** grime.
- **Waterfalls** fall and stir the water they land in. This covers the waterfall cells from Rained (one cell is a half-strength fall, two on top of each other a full one) and the FluxWaterfall object, which always shows at its full flow. Drips, splashes and bubbles are missing.
- **Not previewed:** most other effects, rain, water reflections, random items and smooth terrain. Objects and sounds from a spot show as markers with their outline, so you see where a light or decal goes but not how it looks.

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
- `roomsettings.py` and `roomitems.py` read and write the game's settings files, and `settingspanel.py`, `effectsbox.py`, `objectstab.py`, `soundstab.py` and `controls.py` are the panel. `objectfields.py` says what each value of an object means, and `devdata.py` lists the objects and effects the game knows.
- `level.py` reads the level files, `renderer.py`, `materials.py`, `propdraw.py`, `effects.py`, `erosion.py` and `kernels.py` draw the estimate, `water.py` moves the water and waterfalls, `gpuscreen.py` shows it all with the graphics card, and `rained_visualiser.py` is the window.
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
