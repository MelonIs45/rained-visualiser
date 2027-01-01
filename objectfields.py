"""What can be changed about each kind of object, and the handles and outlines it has on the picture.

The numbers are positions in the object's data (see roomitems.Thing). Coordinates are the game's: y goes up, and handles are
measured from the object itself.
"""
import math
from collections import namedtuple

import devdata
from roomitems import number, to_float

# kind: "percent" and "number" have a range, "whole" too but without decimals, "choice" has (text shown, text saved) pairs,
# "switch" has the texts for on and off, "text" has suggestions, and "players" says whether the saved names are the left-out ones
Field = namedtuple("Field", "index label kind low high scale options")
Handle = namedtuple("Handle", "key x y label")


def percent(i, label, low=0.0, high=1.0):
    return Field(i, label, "percent", low, high, 100, None)


def amount(i, label, low, high, scale=1):
    """A number, shown multiplied by the scale."""
    return Field(i, label, "number", low, high, scale, None)


def layer(i, label):
    return Field(i, label, "number", 0.0, 1.0, 30, None)


def whole(i, label, low, high):
    return Field(i, label, "whole", low, high, 1, None)


def choice(i, label, options):
    return Field(i, label, "choice", 0, 0, 1, [o if isinstance(o, tuple) else (o, o) for o in options])


def switch(i, label, on="1", off="0"):
    return Field(i, label, "switch", 0, 0, 1, (on, off))


def text(i, label, options=()):
    return Field(i, label, "text", 0, 0, 1, options)


def players(i, left_out=True):
    return Field(i, "Active for", "players", 0, 0, 1, left_out)


def cycles(i=2):
    return [whole(i, "Returns after, at least (cycles)", 0, 50), whole(i + 1, "Returns after, at most (cycles)", 0, 50)]


YES, NO = "True", "False"
yes, no = "true", "false"
SIDES = [("Left", "-1"), ("Either", "0"), ("Right", "1")]
BLINK = ["None", "Flash", "Fade"]
COLOURS = [("The room's own", "Environment"), "White", ("Effect colour A", "EffectColor1"), ("Effect colour B", "EffectColor2")]
FADES = [f"Fade {i}" for i in range(4)] + ["Thickness", "Chance each cycle"]
TIMELINES = [("Not set", "NULL")] + devdata.TIMELINES

FIELDS = {
    "ConsumableObject": cycles(),
    "DataPearl": [choice(4, "Pearl", devdata.PEARLS), switch(5, "Hidden")] + cycles(),
    "VoidSpawnEgg": [whole(4, "Exit", 0, 50)] + cycles(),
    "Pomegranate": cycles(),
    "Network": [percent(6, "Chance of adults"), percent(4, "Density"), percent(5, "Chance to appear")] + cycles(),
    "OEsphere": [whole(4, "Depth", 0, 30), percent(5, "Light")],
    "DaemonEye": [whole(4, "Depth", 0, 30)],
    "DaemonCrown": [whole(4, "Depth", 0, 30)],
    "CosmeticRipple": [percent(8, "Intensity"), percent(7, "Fall-off"), percent(10, "Depth mix"), percent(12, "Squish"),
                       switch(9, "Inverted", YES, NO), switch(11, "Square", YES, NO), switch(13, "Leaves a trail", YES, NO)],
    "SpinningTop": [choice(2, "Goes to timeline", TIMELINES), text(3, "Goes to region"), text(4, "Goes to room"),
                    whole(7, "Number", 0, 999999), switch(8, "Ripple warp", yes, no)],
    "FlameJet": [
        percent(6, "Intensity"), percent(20, "Width"), percent(7, "Temperature"),
        switch(19, "Temperature follows intensity", YES, NO),
        choice(14, "Active", [("Always", "Always"), ("During the cycle", "DuringCycle"), ("End of the cycle", "EndOfCycle")]),
        whole(21, "What it does to creatures", 0, 2), percent(22, "Fire volume"), percent(23, "Smoke volume"),
        choice(12, "Intensity changes", ["None", "Sine", "Perlin"]), percent(8, "Intensity speed"),
        percent(9, "Intensity offset"), percent(15, "Lowest intensity"), percent(16, "Highest intensity"),
        choice(13, "Temperature changes", ["None", "Sine", "Perlin"]), percent(10, "Temperature speed"),
        percent(11, "Temperature offset"), percent(17, "Lowest temperature"), percent(18, "Highest temperature")],
    "AetherRainbow": [
        percent(14, "Opacity"), percent(10, "Width"), layer(15, "Depth"), percent(16, "Grain"), percent(13, "Fade"),
        switch(17, "Fades towards the arch", YES, NO), percent(12, "Second rainbow's distance"),
        percent(11, "Second rainbow's size"), switch(25, "Always there", YES, NO), percent(24, "Chance to appear"),
        amount(18, "Depth at the start", -5.0, 5.0), amount(19, "Depth at the arch", -5.0, 5.0),
        amount(20, "Depth at the end", -5.0, 5.0), amount(21, "Extra width at the start", -5.0, 5.0),
        amount(22, "Extra width at the arch", -5.0, 5.0), amount(23, "Extra width at the end", -5.0, 5.0)],
    "WallLight": [
        percent(12, "Intensity"), switch(13, "Use a colour from the palette", YES, NO),
        choice(14, "Palette colour", [
            ("Black", "BlackColor"), ("Water 1", "WaterColor1"), ("Water 2", "WaterColor2"),
            ("Water surface 1", "WaterSurfaceColor1"), ("Water surface 2", "WaterSurfaceColor2"),
            ("Water shine", "WaterShineColor"), ("Fog", "FogColor"), ("Pipe symbols", "ShortCutSymbol"), ("Sky", "SkyColor")]),
        switch(15, "Use the brightest water colour", YES, NO), percent(10, "Hue"), percent(11, "Saturation"),
        switch(16, "Flat", YES, NO), choice(17, "Active", ["Always", "With Sun", "During Night"]),
        choice(18, "Shadows", ["Hard", "Soft", "Soft static"])],
    "UrbanLife": [percent(11, "Intensity"), amount(12, "Layers", 0.0, 1.0, 100), amount(10, "Scale", -2000.0, 2000.0),
                  switch(13, "Shadows", YES, NO)],
    "UrbanLifePath": [percent(8, "Density"), amount(9, "Scale", -2000.0, 2000.0)],
    "UrbanCandleHolder": [amount(2, "Height", 0.0, 8.0), amount(3, "Scale", 0.0, 8.0), amount(5, "Tilt", 0.0, 0.8),
                          percent(6, "Depth"), amount(7, "Candle width", 0.0, 2.0), whole(4, "Seed", 0, 2 ** 31 - 1)],
    "KarmaFlowerPatch": [percent(2, "Tilt"), percent(5, "Glow strength"), percent(6, "Glow size")],
    "BigSkyWhaleSpawner": [whole(2, "Shortest wait", 0, 2400), whole(3, "Longest wait", 0, 2400),
                           choice(4, "Direction", SIDES)],
    "BigSkyWhaleTrigger": [whole(5, "Cycles before it can return", -1, 10), choice(4, "Direction", SIDES)],
    "TowerCrabSpawner": [percent(2, "Frequency"), choice(3, "Rain", [("Always active", "Y"), ("Stops before rain", "N")]),
                         layer(4, "Nearest layer"), layer(5, "Farthest layer"), choice(6, "Comes from",
                                                                                     ["Border", "Right", "Left"])],
    "CollectToken": [text(5, "Unlocks"), players(6)],
    "LightSource": [percent(0, "Strength"), choice(1, "Colour", COLOURS), switch(6, "Fades with the sun"),
                    switch(7, "Flat"), choice(8, "Blinking", BLINK), percent(9, "Blink speed"), switch(10, "Only at night")],
    "LightFixture": [choice(0, "Light", devdata.FIXTURES), whole(3, "Seed", 0, 100)],
    "DeepProcessing": [layer(8, "From depth"), layer(9, "To depth"), percent(10, "Intensity")],
    "SSLightRod": [layer(2, "Depth"), choice(3, "Rotation", [str(a) for a in range(0, 360, 45)]),
                   amount(4, "Length", 40.0, 800.0), percent(5, "Brightness")],
    "ScavengerOutpost": [amount(4, "Direction", 0.0, 1.0, 100), whole(5, "Skull seed", 0, 100), whole(6, "Pearl seed", 0, 100)],
    "CustomDecal": [layer(8, "From depth"), layer(9, "To depth"), percent(10, "Noise")],
    "InsectGroup": [choice(4, "Insect", devdata.INSECTS), percent(5, "Density")],
    "MultiplayerItem": [choice(0, "Item", ["Rock", "Spear", "ExplosiveSpear", "Bomb", "SporePlant"]), percent(3, "Chance")],
    "Filter": [players(4)],
    "CompetitiveFilter": [text(4, "Spawn group")],
    "ReliableIggyDirection": [
        choice(5, "Symbol", ["Shelter", "DynamicDirection", "SlugcatFace", "Food", "Bat", "Danger"]), whole(4, "Exit", 0, 50),
        choice(6, "When", ["AnyTime", "BeforeMoon", "AfterMoon", "AfterPebblesAndMoon"]),
        whole(7, "Cycles to show it", 0, 50), switch(8, "Points the player back"), players(9, left_out=False)],
    "LightBeam": [percent(8, "Strength"), percent(9, "White to normal colour"), percent(10, "Takes on the room's colour"),
                  switch(11, "Sunlight"), choice(12, "Blinking", BLINK), percent(13, "Blink speed"),
                  switch(14, "Only at night")],
    "Wind": [amount(6, "Strength", -1.0, 1.0), choice(7, "Moves", ["Visuals", "Objects", "Creatures"])],
    "TerrainHandle": [amount(4, "Height at the back", -2000.0, 2000.0)],
    "LocalTerrain": [amount(0, "Thickness", 0.0, 5000.0)],
    "SuperSlope": [amount(2, "Thickness", 10.0, 5000.0)],
    "WaterFlow": [whole(0, "Width", 0, 100), percent(1, "Flow"), choice(2, "Mode", [("Dynamic", "D"), ("Static", "S")]),
                  amount(3, "Starts late by", -3.0, 3.0), amount(4, "Stops late by", -3.0, 3.0)],
    "Geyser": [percent(2, "Timing")],
    "WaterCutoff": [switch(4, "Floods", "Y", "N")],
    "AirPocket": [amount(5, "Water level", -5000.0, 5000.0), switch(4, "Floods", "Y", "N")],
    "WaterCurrent": [amount(2, "Speed", -2000.0, 2000.0), amount(3, "Width", 0.0, 5000.0)],
    "MudPit": [amount(2, "Size of the mud marks", 0.0, 1000.0)],
    "TerrainGrassPatch": [
        whole(2, "Amount", 0, 2000), amount(8, "Reach", 0.0, 10000.0), percent(7, "Fall-off"), amount(9, "Width", 0.0, 4.0),
        percent(3, "Depth"), percent(4, "Depth range"), amount(6, "Lowest height", 0.0, 1000.0),
        amount(5, "Greatest height", 0.0, 1000.0)],
    "FairyParticle": [
        choice(25, "Shape", devdata.SPRITES), amount(6, "Smallest size", 1.0, 25.0), amount(7, "Largest size", 1.0, 25.0),
        amount(14, "Direction, from", 0.0, 360.0), amount(15, "Direction, to", 0.0, 360.0),
        amount(12, "Swerve, from", 0.0, 360.0), amount(13, "Swerve, to", 0.0, 360.0),
        choice(26, "Turning", devdata.EASING), choice(27, "Speeding up", devdata.EASING),
        percent(16, "Hue, from"), percent(17, "Hue, to"), percent(18, "Saturation, from"), percent(19, "Saturation, to"),
        percent(20, "Lightness, from"), percent(21, "Lightness, to"), percent(23, "Share of time fading"),
        amount(24, "Changes of direction", 1.0, 10.0), amount(10, "Shortest distance", 0.0, 1000.0),
        amount(11, "Longest distance", 0.0, 1000.0), amount(8, "Shortest time", 0.0, 500.0),
        amount(9, "Longest time", 0.0, 500.0), percent(22, "Share of time speeding up"),
        amount(3, "Smallest pulse", 0.0, 50.0), amount(4, "Largest pulse", 0.0, 50.0), percent(5, "Pulse speed"),
        switch(2, "Pulse only grows"), amount(28, "Glow size", 0.0, 200.0), percent(29, "Glow strength"),
        amount(30, "Spin", 0.0, 20.0)],
    "DayNight": [whole(2, "Dusk palette", 0, 999999), whole(3, "Night palette", 0, 999999)],
    "EnergySwirl": [choice(0, "Colour", COLOURS), layer(5, "Depth")],
    "LightningMachine": [
        percent(12, "Intensity"), percent(8, "Chance"), percent(13, "Lasts"), percent(11, "Width"), percent(14, "Shape"),
        percent(15, "Colour"), percent(17, "Volume"), choice(18, "Sound", [("Spark", "0"), ("Coil spark", "1")]),
        choice(16, "Hits", [("Nothing", "0"), ("The ground", "1"), ("The target", "2"), ("Both ends", "3")]),
        switch(9, "Permanent"), switch(10, "Radial"), switch(19, "Random"), switch(20, "Gives light")],
    "SnowSource": [percent(5, "Intensity"), percent(6, "Irregularity"),
                   choice(0, "Shape", ["Radial", "Strip", "Column", "UnSnow", "None"])],
    "CellDistortion": [percent(4, "Intensity"), percent(5, "Scale"), percent(6, "Colour distortion"), percent(7, "Speed")],
    "LocalBlizzard": [percent(4, "Intensity"), percent(5, "Scale"), amount(6, "Angle", 0.0, 1.0, 360)],
    "AdjustableFan": [amount(3, "Speed (50 is still)", 0.0, 1.0, 100), percent(4, "Scale"), layer(5, "Depth")],
    "Fan": [amount(2, "Speed (50 is still)", 0.0, 1.0, 100), layer(3, "Depth")],
    "HarmfulSteam": [percent(2, "Duration"), percent(3, "Frequency"), percent(4, "Lifetime")],
    "WarpPoint": [
        choice(3, "Goes to timeline", TIMELINES), text(4, "Goes to region"), text(5, "Goes to room"),
        text(6, "Arrives at, across"), text(7, "Arrives at, up"), choice(2, "Only from timeline", TIMELINES),
        choice(9, "Who can use it", [("The Watcher", "WatcherOnly"), ("Everyone", "AnySlugcat")]),
        switch(24, "One way", yes, no), switch(25, "Ripple warp", yes, no),
        whole(10, "Vignette", 0, 15), whole(11, "Darkness", 0, 15), whole(12, "Spiral gap", 0, 15), whole(13, "Swirl", 0, 15),
        whole(14, "Lens effect", 0, 15), whole(15, "Noise", 0, 15), whole(16, "Twist", 0, 15), whole(17, "Agitation", 0, 15),
        whole(18, "Spaghettification", 0, 15), whole(19, "Time to trigger", 50, 450), whole(20, "Time it stays open", 50, 450)],
    "DynamicWarpTarget": [amount(2, "Ripple level needed", 0.0, 10.0), switch(3, "Dead end", yes, no),
                          switch(4, "Bad warp", yes, no)],
    "RippleLevelFilter": [amount(4, "Lowest ripple level", 0.0, 5.0), amount(5, "Highest ripple level", 0.0, 5.0)],
    "PrinceFilter": [
        choice(4, "Prince", [("Not bloomed", "0"), ("Slightly bloomed", "1"), ("Almost bloomed", "2"), ("Fully bloomed", "3")]),
        switch(5, "That stage or later"), switch(6, "After the game")],
    "RippleEggFilter": [percent(4, "Eggs needed")],
    "RippleEggDestination": [text(4, "Goes to room"), switch(5, "Always")],
    "HideVoidSpawn": [choice(2, "Hides", devdata.SPAWN)],
    "FloatingDebris": [
        choice(13, "Debris", devdata.DEBRIS), whole(7, "Amount", 0, 100), whole(3, "Nearest depth", 0, 30),
        whole(4, "Farthest depth", 0, 30), amount(5, "Smallest size", 0.0, 3.0), amount(6, "Largest size", 0.0, 3.0),
        percent(14, "Movement"), whole(2, "Seed", 0, 2 ** 31 - 1)],
    "CustomRot": [
        amount(16, "Density", 0.0, 3.0), amount(4, "Smallest size", 0.0, 30.0), amount(5, "Largest size", 0.0, 30.0),
        percent(6, "Chance of eyes"), percent(7, "Smallest eye"), percent(8, "Largest eye"), percent(9, "Least colour"),
        percent(10, "Most colour"), percent(11, "Slows creatures"), percent(12, "Chance of legs"),
        percent(17, "Chance of darkness"), amount(18, "Size of darkness", 0.0, 2.0),
        choice(13, "Colour", ["Default", ("Effect colour A", "EffectColorA"), ("Effect colour B", "EffectColorB")]),
        choice(14, "Eyes", ["Dot", "Cross"]), choice(15, "Behaviour", ["Passive", "Hostile"])],
    "GooDrips": [percent(4, "Frequency")],
    "SkyWhalePathfinding": [whole(2, "Place in the route", 0, 5)],
    "SpawnMigrationStream": [amount(4, "Width", 1.0, 200.0), whole(5, "Most at once", 1, 400), whole(6, "Rate", 5, 400),
                             choice(7, "What swims by", devdata.SPAWN)],
    "RippleTree": [percent(2, "Starts to sprout at"), percent(3, "Fully grown at"),
                   choice(4, "Leans", [("Left", "left"), ("Right", "right")])],
    "RippleStalk": [choice(2, "Leans", [("Left", "left"), ("Right", "right")])],
}
# one part of the data that holds several numbers, split by commas
LISTS = {"Rainbow": (4, FADES), "RainbowNoFade": (4, FADES)}
# extras a ripple plant picks by itself unless they are given, as "name|value" at the end -> (name, label, highest, scale)
EXTRAS = [("spiralCoils", "Coils", 10.0, 1), ("spiralAmount", "Spiral", 1.0, 100), ("droopy", "Droop", 1.0, 100),
          ("depth", "Depth", 30.0, 1), ("sinWidth", "Wave width", 20.0, 1), ("sinDist", "Wave length", 100.0, 1),
          ("sinOffset", "Wave offset", 100.0, 1)]
EXTRAS_START = {"RippleTree": 5, "RippleStalk": 3}
UNLOCKS = {"GoldToken": devdata.ARENAS, "BlueToken": devdata.SANDBOX, "GreenToken": devdata.CLASSES,
           "RedToken": devdata.SAFARI, "WhiteToken": devdata.CHATLOGS}

# ---- handles and outlines --------------------------------------------------------------------------------------------

# kind -> [(index, label)] of the handles that are simply a place
POINTS = {
    "HarmfulSteam": [(5, "Direction")], "FlameJet": [(4, "Aim")], "LobeTree": [(0, "Size"), (2, "Root")],
    "AetherRainbow": [(4, "Start"), (8, "Arch"), (6, "End")], "WallLight": [(4, "Up"), (6, "Right"), (8, "Up right")],
    "UrbanLife": [(4, "Up left"), (6, "Down right"), (8, "Direction")], "UrbanLifePath": [(4, "A"), (6, "B")],
    "LightningMachine": [(4, "From"), (6, "To")], "LightSource": [(2, "Size")], "EnergySwirl": [(1, "Size")],
    "SnowSource": [(1, "Size")], "Pomegranate": [(4, "Direction")], "TerrainHandle": [(0, "Left"), (2, "Right")]}
QUADS = ("QuadObject", "DeepProcessing", "CustomDecal", "LightBeam", "Wind")
FIRST = ("ResizableObject", "OEsphere", "CosmeticRipple", "KarmaFlowerPatch", "GridRectObject", "SteamPipe", "DaemonEye",
         "DaemonCrown", "BigSkyWhaleTrigger", "CollectToken", "ScavengerOutpost", "InsectGroup", "Filter", "CompetitiveFilter",
         "ReliableIggyDirection", "Rainbow", "RainbowNoFade", "SuperSlope", "Geyser", "WaterCutoff", "AirPocket",
         "WaterCurrent", "MudPit", "CellDistortion", "LocalBlizzard", "RippleLevelFilter", "PrinceFilter", "RippleEggFilter",
         "CustomRot", "GooDrips", "SkyWhalePathfinding", "RippleEggDestination", "HideVoidSpawn", "RippleTree", "RippleStalk")
for _kind in FIRST:
    POINTS[_kind] = [(0, "Size")]
POINTS["CosmeticRipple"] = [(2, "Size")]
for _kind in QUADS:
    POINTS[_kind] = [(0, "Corner 2"), (2, "Corner 3"), (4, "Corner 4")]
# drawn as a line to the handle; the rest get a circle through it
LINES = {"SteamPipe", "CollectToken", "ReliableIggyDirection", "Geyser", "WaterCutoff", "SkyWhalePathfinding", "RippleTree",
         "RippleStalk", "KarmaFlowerPatch", "DaemonEye", "HarmfulSteam", "FlameJet", "Pomegranate"}
LINE_NAMES = {"CoralNeuron", "CorruptionTube", "LanternOnStick", "ScavTradeInstruction", "DeadTokenStalk", "Vine",
              "TerrainSunOffset", "PomegranateVine", "WindDirection", "PearlReader", "WeaverSpot", "PlateTree", "RotPlateTree"}
SPLINES = {"LocalTerrain": 1, "SpawnMigrationStream": 0}        # where the curve starts in the data


def vector(thing, i):
    return thing.value(i), thing.value(i + 1)


def spline(thing):
    """(end, handle at the start, handle at the end, [[x, y, angle, length before, length after]]) of a curve."""
    i = SPLINES[thing.kind]

    def pair(s):
        parts = (s.split("^") + ["0", "0"])[:2]
        return [to_float(p) for p in parts]
    middle = [[to_float(p) for p in (m.split("^") + ["0"] * 5)[:5]] for m in thing.token(i + 3).split("|") if m]
    return pair(thing.token(i)), pair(thing.token(i + 1)), pair(thing.token(i + 2)), middle


def with_spline(thing, end, first, last, middle):
    i = SPLINES[thing.kind]
    return thing.with_tokens({i: "^".join(number(v) for v in end), i + 1: "^".join(number(v) for v in first),
                              i + 2: "^".join(number(v) for v in last),
                              i + 3: "|".join("^".join(number(v) for v in m) for m in middle)})


def _arms(m):
    """Ends of the two handles of a point on a curve."""
    x, y, angle, before, after = m
    a = math.radians(angle + 90)
    return (x + math.sin(a) * before, y + math.cos(a) * before), (x - math.sin(a) * after, y - math.cos(a) * after)


def beziers(thing):
    """[(start, handle, handle, end)] of each piece of the curve."""
    end, first, last, middle = spline(thing)
    pieces, at, arm = [], (0.0, 0.0), tuple(first)
    for m in middle:
        before, after = _arms(m)
        pieces.append((at, arm, before, (m[0], m[1])))
        at, arm = (m[0], m[1]), after
    return pieces + [(at, arm, tuple(last), tuple(end))]


def add_point(thing):
    """Split the longest piece of the curve in the middle without changing its shape."""
    pieces = beziers(thing)
    k = max(range(len(pieces)), key=lambda i: math.dist(pieces[i][0], pieces[i][3]))
    a, b, c, d = pieces[k]

    def half(p, q):
        return (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
    ab, bc, cd = half(a, b), half(b, c), half(c, d)
    left, right = half(ab, bc), half(bc, cd)
    centre = half(left, right)
    end, first, last, middle = spline(thing)
    middle.insert(k, [*centre, math.degrees(math.atan2(left[0] - centre[0], left[1] - centre[1])) - 90,
                      math.dist(left, centre), math.dist(right, centre)])
    if k == 0:
        first = ab
    else:
        middle[k - 1][4] = math.dist(ab, a)
    if k == len(pieces) - 1:
        last = cd
    else:
        middle[k + 1][3] = math.dist(cd, d)
    return with_spline(thing, end, first, last, middle)


def remove_point(thing, k):
    end, first, last, middle = spline(thing)
    del middle[k]
    return with_spline(thing, end, first, last, middle)


DEBRIS_LISTS = (8, 9, 10, 11, 12)       # across, up, scatter, depth, size
DEBRIS_MORE = 15


def debris_points(thing):
    """[[across, up, scatter, depth, size, four more]] for a strip of floating debris."""
    lists = [[to_float(v) for v in thing.token(i).split("|")] for i in DEBRIS_LISTS]
    more = [[to_float(v) for v in (m.split("v") + ["0"] * 4)[:4]] for m in thing.token(DEBRIS_MORE).split("|")]
    return [[row[i] if i < len(row) else 0.0 for row in lists] + (more[i] if i < len(more) else [0.0] * 4)
            for i in range(len(lists[0]))]


def with_debris_points(thing, points):
    changes = {token: "|".join(number(p[i]) for p in points) for i, token in enumerate(DEBRIS_LISTS)}
    changes[DEBRIS_MORE] = "|".join("v".join(number(v) for v in p[5:9]) for p in points)
    return thing.with_tokens(changes)


def add_debris_point(thing, right=True):
    points = debris_points(thing)
    near = points[-1 if right else 0]
    new = [near[0] + (50 if right else -50), near[1], 0.25, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
    return with_debris_points(thing, points + [new] if right else [new] + points)


def handles(thing):
    """Everything about the object that can be dragged on the picture."""
    found = [Handle(("point", i), *vector(thing, i), label) for i, label in POINTS.get(thing.kind, [])]
    if thing.kind in SPLINES:
        end, first, last, middle = spline(thing)
        found += [Handle(("end",), *end, "End"), Handle(("first",), *first, "Bend at the start"),
                  Handle(("last",), *last, "Bend at the end")]
        for k, m in enumerate(middle):
            before, after = _arms(m)
            found += [Handle(("before", k), *before, ""), Handle(("after", k), *after, ""),
                      Handle(("middle", k), m[0], m[1], f"Point {k + 1}")]
    elif thing.kind == "FloatingDebris":
        found += [Handle(("debris", k), p[0], p[1], f"Point {k + 1}") for k, p in enumerate(debris_points(thing))]
    elif thing.kind == "UrbanCandlePlacer":
        x, y = vector(thing, 2)
        rx, ry = vector(thing, 4)
        found += [Handle(("brush",), x - thing.x, y - thing.y, "Brush"),
                  Handle(("point", 4), x - thing.x + rx, y - thing.y + ry, "Brush size")]
    elif thing.kind == "SuperSlope":
        found.append(Handle(("down", 2), 0.0, -thing.value(2), "Thickness"))
    elif thing.kind == "TerrainHandle":
        found.append(Handle(("up", 4), 0.0, thing.value(4), "Back"))
    elif thing.kind == "AirPocket":
        found.append(Handle(("up", 5), 0.0, thing.value(5), "Water level"))
    elif thing.kind == "WaterCurrent":
        x, y = vector(thing, 0)
        d = math.hypot(x, y) or 1.0
        width, speed = thing.value(3) / 2, thing.value(2)
        found += [Handle(("side",), -y / d * width, x / d * width, "Width"),
                  Handle(("speed",), x / 2 + x / d * speed, y / 2 + y / d * speed, "Speed")]
    return found


def move_handle(thing, key, x, y, straight=False, even=False):
    """The object after dragging one of its handles to x, y."""
    what = key[0]

    def put(i, vx, vy):
        return thing.with_tokens({i: number(vx, 2), i + 1: number(vy, 2)})
    if what == "point":
        i = key[1]
        if thing.name == "WeaverSpot":          # only its direction counts
            d = math.hypot(x, y) or 1.0
            return put(i, x / d * 460, y / d * 460)
        if thing.kind == "UrbanCandlePlacer":
            bx, by = vector(thing, 2)
            return put(i, x - (bx - thing.x), y - (by - thing.y))
        if thing.kind == "TerrainHandle":
            x = min(x, 0.0) if i == 0 else max(x, 0.0)
            if straight or even:
                other = 2 - i
                d, far = math.hypot(x, y) or 1.0, math.hypot(*vector(thing, other))
                far = d if even else far
                return thing.with_tokens({i: number(x, 2), i + 1: number(y, 2),
                                          other: number(-x / d * far, 2), other + 1: number(-y / d * far, 2)})
        return put(i, x, y)
    if what == "brush":
        return put(2, x + thing.x, y + thing.y)
    if what == "up":
        return thing.with_token(key[1], number(float(y), 2))
    if what == "down":
        return thing.with_token(key[1], number(max(10.0, -y), 2))
    if what == "side":
        return thing.with_token(3, number(math.hypot(x, y) * 2, 2))
    if what == "speed":
        hx, hy = vector(thing, 0)
        d = math.hypot(hx, hy) or 1.0
        return thing.with_token(2, number(((x - hx / 2) * hx + (y - hy / 2) * hy) / d, 2))
    if what == "debris":
        points = debris_points(thing)
        points[key[1]][:2] = [x, y]
        return with_debris_points(thing, points)
    end, first, last, middle = spline(thing)
    if what == "end":
        last = [last[0] + x - end[0], last[1] + y - end[1]]     # its bend moves along
        end = [x, y]
    elif what == "first":
        first = [x, y]
    elif what == "last":
        last = [x, y]
    else:
        m = middle[key[1]]
        if what == "middle":
            m[:2] = [x, y]
        else:
            dx, dy = x - m[0], y - m[1]
            m[3 if what == "before" else 4] = math.hypot(dx, dy)
            m[2] = math.degrees(math.atan2(dx, dy)) + (-90 if what == "before" else 90)
    return with_spline(thing, end, first, last, middle)


def shapes(thing):
    """Outlines to draw: ("ring", x, y, radius), ("line", [points]) and ("area", left, bottom, right, top)."""
    kind, out = thing.kind, []
    if kind in QUADS:
        corners = [(0.0, 0.0)] + [vector(thing, i) for i in (0, 2, 4)]
        return [("line", corners + corners[:1])]
    if kind == "GridRectObject":
        # whole tiles, from the one under the object to the one under the handle
        x, y = vector(thing, 0)
        xs, ys = sorted((thing.x, thing.x + x)), sorted((thing.y, thing.y + y))
        left, right, low, high = (math.floor(v / 20) * 20 for v in (*xs, *ys))
        return [("area", left - thing.x, low - thing.y, right + 20 - thing.x, high + 20 - thing.y)]
    if kind in ("AirPocket", "MudPit"):
        x, y = vector(thing, 0)
        out.append(("line", [(0, 0), (0, y), (x, y), (x, 0), (0, 0)]))
        if kind == "AirPocket":
            out.append(("line", [(0, thing.value(5)), (x, thing.value(5))]))
    elif kind in SPLINES:
        for a, b, c, d in beziers(thing):
            steps = [i / 20 for i in range(21)]
            out.append(("line", [tuple((1 - t) ** 3 * a[i] + 3 * (1 - t) ** 2 * t * b[i] + 3 * (1 - t) * t * t * c[i]
                                       + t ** 3 * d[i] for i in (0, 1)) for t in steps]))
            out += [("line", [a, b]), ("line", [d, c])]
    elif kind == "SuperSlope":
        (x, y), t = vector(thing, 0), thing.value(2)
        out.append(("line", [(0, 0), (x, y), (x, y - t), (0, -t), (0, 0)]))
    elif kind == "WaterCurrent":
        x, y = vector(thing, 0)
        d = math.hypot(x, y) or 1.0
        nx, ny = -y / d * thing.value(3) / 2, x / d * thing.value(3) / 2
        out += [("line", [(nx, ny), (x + nx, y + ny), (x - nx, y - ny), (-nx, -ny), (nx, ny)]), ("line", [(0, 0), (x, y)])]
    elif kind == "FloatingDebris":
        out.append(("line", [(p[0], p[1]) for p in debris_points(thing)]))
    elif kind == "UrbanCandlePlacer":
        x, y = vector(thing, 2)
        out.append(("ring", x - thing.x, y - thing.y, math.hypot(*vector(thing, 4))))
        tokens = thing.tokens[7:]
        out += [("ring", to_float(tokens[i]) - thing.x, to_float(tokens[i + 1]) - thing.y, 4)
                for i in range(0, len(tokens) - 5, 6)]
    elif kind == "AetherRainbow":
        out.append(("line", [vector(thing, i) for i in (4, 8, 6)]))
    elif kind in ("UrbanLifePath", "LightningMachine"):
        out.append(("line", [vector(thing, 4), vector(thing, 6)]))
    elif kind == "UrbanLife":
        (l, t), (r, b) = vector(thing, 4), vector(thing, 6)
        out += [("line", [(l, t), (r, t), (r, b), (l, b), (l, t)]), ("line", [(0, 0), vector(thing, 8)])]
    elif kind == "WallLight":
        up, right, one = (vector(thing, i) for i in (4, 6, 8))
        out.append(("line", [(0, 0), up, one, right, (0, 0)]))
    elif kind == "TerrainHandle":
        out += [("line", [vector(thing, 0), (0, 0), vector(thing, 2)]), ("line", [(0, 0), (0, thing.value(4))])]
    else:
        for i, _ in POINTS.get(kind, []):
            x, y = vector(thing, i)
            if kind not in LINES and thing.name not in LINE_NAMES and i == POINTS[kind][0][0]:
                out.append(("ring", 0, 0, math.hypot(x, y)))
            out.append(("line", [(0, 0), (x, y)]))
    return out


# ---- lists of names --------------------------------------------------------------------------------------------------


def who(thing, field):
    """The slugcats the object is active for."""
    names = thing.token(field.index)
    if names and set(names) <= set("01"):           # the oldest files have one digit for each of the first three
        on = [p for p, c in zip(("White", "Yellow", "Red"), names) if c == "1"]
        return on
    listed = [n for n in names.split("|") if n]
    return [p for p in devdata.PLAYERS if (p in listed) != field.options]


def with_who(thing, field, active):
    """Names this program doesn't know, such as modded slugcats, stay as they are."""
    names = thing.token(field.index)
    strange = [] if names and set(names) <= set("01") else \
        [n for n in names.split("|") if n and n not in devdata.PLAYERS]
    return thing.with_token(field.index, "|".join(
        [p for p in devdata.PLAYERS if (p in active) != field.options] + strange))


def extras(thing):
    """{name: value} of what a ripple plant has been given by hand."""
    found = {}
    for part in thing.tokens[EXTRAS_START[thing.kind]:]:
        name, _, value = part.partition("|")
        if name in {e[0] for e in EXTRAS}:
            found[name] = to_float(value)
    return found


def with_extra(thing, name, value):
    start = EXTRAS_START[thing.kind]
    tokens = [thing.token(i) for i in range(start)] + [t for t in thing.tokens[start:] if t.partition("|")[0] != name]
    if value is not None:
        tokens.append(f"{name}|{number(value)}")
    return thing.with_data("~".join(tokens))
