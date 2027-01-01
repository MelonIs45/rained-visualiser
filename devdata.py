"""What the game's dev tools can place in a room: names, groups and starting values, listed from the game itself."""

# group -> [(object, kind of data it has or "")]; the order is the one the dev tools use
OBJECTS = {
    "Gameplay": [
        ("MSArteryPush", "ResizableObject"), ("WeaverSpot", "ResizableObject"), ("PrinceBulb", "ResizableObject"),
        ("SpinToy", "ResizableObject"), ("BallToy", "ResizableObject"), ("SoftToy", "ResizableObject"),
        ("WeirdToy", "ResizableObject"), ("ARZapperOmni", "GridRectObject"), ("ARZapperVertical", "GridRectObject"),
        ("ARZapperHorizontal", "GridRectObject"), ("DaemonClaw", "SteamPipe"), ("DaemonEye", "DaemonEye"),
        ("DaemonCrown", "DaemonCrown"), ("PearlReader", "ResizableObject"), ("KarmaShrine", "ResizableObject"),
        ("CentipedeAttractor", "ResizableObject"), ("GhostSpot", ""), ("VoidSpawnEgg", "VoidSpawnEgg"),
        ("ExitSymbolShelter", ""), ("ExitSymbolHidden", ""), ("NoSpearStickZone", "ResizableObject"),
        ("ScavengerOutpost", "ScavengerOutpost"), ("TradeOutpost", "ResizableObject"),
        ("ScavengerTreasury", "ResizableObject"), ("PlayerPushback", "ResizableObject"), ("Filter", "Filter"),
        ("CompetitiveFilter", "CompetitiveFilter"), ("NoLeviathanStrandingZone", "ResizableObject"),
        ("WindRect", "Wind"), ("ShelterSpawnPoint", ""), ("MudPit", "MudPit"), ("Vine", "ResizableObject"),
        ("DeathFallFocus", ""), ("NeuronSpawner", "ResizableObject"), ("ExitSymbolAncientShelter", ""),
        ("HarmfulSteam", "HarmfulSteam"), ("ARKillRect", "GridRectObject"), ("PrinceFilter", "PrinceFilter"),
        ("SkyWhalePathfinding", "SkyWhalePathfinding")],
    "Creatures": [
        ("BigJellyFish", "ResizableObject"), ("Stowaway", "ResizableObject"), ("PlacedBoxWorm", ""),
        ("PlacedFireSprite", ""), ("PlacedDrillCrab", ""), ("PlacedRats", ""), ("PlacedFrog", ""),
        ("PlacedLoach", ""), ("PlacedRotLoach", ""), ("PlacedBarnacles", ""),
        ("BigSkyWhaleSpawner", "BigSkyWhaleSpawner"), ("BigSkyWhaleTrigger", "BigSkyWhaleTrigger"),
        ("TowerCrabSpawner", "TowerCrabSpawner"), ("TempleGuard", ""), ("JellyFish", "ConsumableObject"),
        ("VultureGrub", "ConsumableObject"), ("DeadVultureGrub", "ConsumableObject"), ("Hazer", "ConsumableObject"),
        ("DeadHazer", "ConsumableObject"), ("SandGrubHole", ""), ("SandGrubNetwork", "Network"), ("Rattler", ""),
        ("LocustCloud", "ResizableObject")],
    "Consumable": [
        ("GooieDuck", "ConsumableObject"), ("LillyPuck", "ConsumableObject"), ("GlowWeed", "ConsumableObject"),
        ("RotFlyPaper", "ResizableObject"), ("DandelionPeach", "ConsumableObject"),
        ("RottenDangleFruit", "ConsumableObject"), ("RottenSeedCob", "ConsumableObject"),
        ("FlareBomb", "ConsumableObject"), ("PuffBall", "ConsumableObject"), ("DangleFruit", "ConsumableObject"),
        ("DataPearl", "DataPearl"), ("UniqueDataPearl", "DataPearl"), ("SeedCob", "ConsumableObject"),
        ("DeadSeedCob", ""), ("WaterNut", "ConsumableObject"), ("KarmaFlower", "ConsumableObject"),
        ("Mushroom", "ConsumableObject"), ("SlimeMold", "ConsumableObject"), ("FlyLure", "ConsumableObject"),
        ("CosmeticSlimeMold", "ResizableObject"), ("CosmeticSlimeMold2", "ResizableObject"),
        ("FirecrackerPlant", "ConsumableObject"), ("ReliableSpear", ""), ("MultiplayerItem", "MultiplayerItem"),
        ("SporePlant", "ConsumableObject"), ("NeedleEgg", "ConsumableObject"), ("BubbleGrass", "ConsumableObject"),
        ("VultureMask", ""), ("HangingPearls", ""), ("Lantern", "ConsumableObject"), ("Pomegranate", "Pomegranate"),
        ("GraffitiBomb", "ConsumableObject")],
    "CoralBrain": [
        ("CoralStem", "ResizableObject"), ("CoralStemWithNeurons", "ResizableObject"),
        ("CoralNeuron", "ResizableObject"), ("CoralCircuit", "ResizableObject"), ("WallMycelia", "ResizableObject"),
        ("ProjectedStars", "ResizableObject"), ("ZapCoil", "GridRectObject"),
        ("SuperStructureFuses", "GridRectObject"), ("GravityDisruptor", ""), ("DeepProcessing", "DeepProcessing"),
        ("Corruption", "ResizableObject"), ("CorruptionTube", "ResizableObject"),
        ("CorruptionDarkness", "ResizableObject"), ("StuckDaddy", "ResizableObject"), ("SSLightRod", "SSLightRod"),
        ("PassiveCorruption", "CustomRot")],
    "Ripple": [
        ("CosmeticRipple", "CosmeticRipple"), ("SpinningTopSpot", "SpinningTop"), ("WarpPoint", "WarpPoint"),
        ("DynamicWarpTarget", "DynamicWarpTarget"), ("RippleLevelFilter", "RippleLevelFilter"),
        ("RippleEggFilter", "RippleEggFilter"), ("WarpFilter", "ResizableObject"),
        ("RippleSpawnEgg", "RippleSpawnEgg"), ("RippleEggDestination", "RippleEggDestination"),
        ("HideVoidSpawn", "HideVoidSpawn"), ("SpawnMigrationStream", "SpawnMigrationStream"),
        ("RippleTree", "RippleTree"), ("RippleStalk", "RippleStalk"), ("NoRippleSproutZone", "QuadObject")],
    "Decoration": [
        ("OEsphere", "OEsphere"), ("FlameJet", "FlameJet"), ("AetherRainbow", "AetherRainbow"),
        ("WallLight", "WallLight"), ("SKLightningRod", "ResizableObject"), ("UrbanLife", "UrbanLife"),
        ("UrbanLifePath", "UrbanLifePath"), ("UrbanCandles", "UrbanCandlePlacer"),
        ("UrbanCandleHolder", "UrbanCandleHolder"), ("KarmaFlowerPatch", "KarmaFlowerPatch"),
        ("LightSource", "LightSource"), ("LightFixture", "LightFixture"), ("SpotLight", "QuadObject"),
        ("DandelionPatch", "ResizableObject"), ("LanternOnStick", "ResizableObject"), ("CustomDecal", "CustomDecal"),
        ("InsectGroup", "InsectGroup"), ("BrokenShelterWaterLevel", ""), ("Rainbow", "Rainbow"),
        ("LightBeam", "LightBeam"), ("PlateTree", "ResizableObject"), ("RotPlateTree", "ResizableObject"),
        ("FairyParticleSettings", "FairyParticle"), ("DayNightSettings", "DayNight"), ("EnergySwirl", "EnergySwirl"),
        ("LightningMachine", "LightningMachine"), ("SteamPipe", "SteamPipe"), ("WallSteamer", "SteamPipe"),
        ("SnowSource", "SnowSource"), ("CellDistortion", "CellDistortion"), ("LocalBlizzard", "LocalBlizzard"),
        ("BlinkingFlower", ""), ("AdjustableFan", "AdjustableFan"), ("RainbowNoFade", "RainbowNoFade"),
        ("PomegranateVine", "ResizableObject"), ("HugeTurbine", "Fan"), ("FloatingDebris", "FloatingDebris"),
        ("GooDrips", "GooDrips"), ("LobeTree", "LobeTree"), ("BrainMold", "ResizableObject"),
        ("WindDirection", "ResizableObject")],
    "Tutorial": [
        ("WhiteToken", "CollectToken"), ("RedToken", "CollectToken"), ("DevToken", "CollectToken"),
        ("SuperJumpInstruction", "QuadObject"), ("ProjectedImagePosition", ""),
        ("ScavTradeInstruction", "ResizableObject"), ("GoldToken", "CollectToken"), ("BlueToken", "CollectToken"),
        ("GreenToken", "CollectToken"), ("DeadTokenStalk", "ResizableObject"),
        ("ReliableIggyDirection", "ReliableIggyDirection")],
    "Terrain": [
        ("TerrainHandle", "TerrainHandle"), ("LocalTerrain", "LocalTerrain"), ("SuperSlope", "SuperSlope"),
        ("CurvedSlope", "LocalTerrain"), ("TerrainRubble", "ResizableObject"),
        ("TerrainSunOffset", "ResizableObject"), ("BlackSpot", "QuadObject"),
        ("TerrainGrassPatch", "TerrainGrassPatch")],
    "Water": [
        ("FluxWaterfall", "WaterFlow"), ("FluxDrain", "WaterFlow"), ("WaterCycleTop", ""), ("WaterCycleBottom", ""),
        ("Geyser", "Geyser"), ("WaterCutoff", "WaterCutoff"), ("AirPocket", "AirPocket"),
        ("WaterCurrent", "WaterCurrent"), ("NoCurrentZone", "ResizableObject")],
    "Unsorted": [
        ("Germinator", "ConsumableObject"), ("MoonCloak", "ConsumableObject"), ("HRGuard", "ConsumableObject")],
}
# kind of data -> what a new object starts with
DEFAULTS = {
    "OEsphere": "0~100~50~86.6025~0~1",
    "ResizableObject": "0~100",
    "ConsumableObject": "0~0~2~3",
    "CosmeticRipple": "0~0~-100~0~0~0~0~0.5~1~False~0.5~False~0~False~-1~0~False",
    "SpinningTop": "0~0~NULL~NULL~NULL~NULL~NULL~0~false",
    "FlameJet": "100~100~0~0~0~100~1~0~0.5~0~0.5~0~None~None~Always~0~1~0~1~False~0.25~2~0.75~0.75",
    "AetherRainbow": "100~100~0~0~-100~0~100~0~0~100~0.1~1~0.5~0~1~0.1428~0~True~0~0~0~0~0~0~0.5~True",
    "WallLight": "150~50~0~0~0~100~100~0~100~100~0~0.5~1~False~SkyColor~False~False~Always~Soft",
    "UrbanLife": "100~100~0~0~-100~100~100~-100~0~-150~10~0.1~0.5~False~0v0",
    "UrbanLifePath": "100~100~0~0~-100~0~100~0~0.5~0",
    "UrbanCandlePlacer": "200~200~100~100~0~100~0~",
    "UrbanCandleHolder": "0~0~1~1~1~0.3~0.5~1",
    "KarmaFlowerPatch": "0~100~0.5~0~0~0.25~0.5",
    "GridRectObject": "40~40",
    "SteamPipe": "0~100",
    "DaemonEye": "0~100~50~86.6025~0",
    "DaemonCrown": "0~100~50~86.6025~0",
    "BigSkyWhaleSpawner": "0~0~600~1200~0",
    "BigSkyWhaleTrigger": "0~100~0~0~0~0",
    "TowerCrabSpawner": "0~0~0.5~N~0~0~Border",
    "CollectToken": "0~100~0~0~0~~~0~1~0~0",
    "LightSource": "1~Environment~0~100~50~86.6025~1~0~None~0~0",
    "LightFixture": "RedLight~17.3205~-10~39",
    "QuadObject": "0~40~40~40~40~0",
    "DeepProcessing": "0~40~40~40~40~0~0~0~0~1~0.5",
    "SSLightRod": "17.3205~-10~0~0~80~0.5",
    "DataPearl": "0~0~0~0~Misc~0",
    "VoidSpawnEgg": "0~0~2~3~0",
    "ScavengerOutpost": "0~100~0~0~0.2949~2~16",
    "CustomDecal": "0~40~40~40~40~0~0~0~0~1~0~ph~0.5~0~0.5~0~0.5~0~0.5~0",
    "InsectGroup": "0~100~0~0~RockFlea~0.5",
    "MultiplayerItem": "Rock~17.3205~-10~1",
    "Filter": "0~100~0~0~",
    "CompetitiveFilter": "0~100~0~0~NONE",
    "ReliableIggyDirection": "0~100~50~50~0~Shelter~AnyTime~5~1~Yellow",
    "Rainbow": "0~100~0~0~1,1,1,1,0.5,0.15",
    "LightBeam": "0~40~40~40~40~0~0~0~0.4~0~0~1~None~0~0",
    "Wind": "0~40~40~40~40~0~0~Visuals",
    "TerrainHandle": "-40~0~40~0~20",
    "LocalTerrain": "100~100^0~0^100~100^-100~",
    "SuperSlope": "100~100~20",
    "WaterFlow": "3~0.5~D~0~0",
    "Geyser": "0~100~0.5",
    "WaterCutoff": "100~0~30~30~Y",
    "AirPocket": "100~200~30~30~Y~80",
    "WaterCurrent": "0~200~20~100",
    "MudPit": "200~30~15",
    "TerrainGrassPatch": "0~0~50~0.566~1~30~5~1~100~1",
    "FairyParticle": "5~8.6603~0~1~1~0~1~4~60~180~40~100~5~30~0~360~0.5~0.7~1~1~0.5~1~0.5~0.75~4~Pixel~SIN_IO~SIN_IO~80~0.5~0",
    "DayNight": "5~8.6603~23~10",
    "EnergySwirl": "EffectColor1~0~100~50~86.6025~0",
    "LightningMachine": "50~0~0~0~-50~86.6025~-100~0~0.1~0~0~0.3~0.8~0.3~1~1~0~0.5~0~0~0",
    "SnowSource": "Radial~0~100~50~86.6025~1~0",
    "CellDistortion": "0~100~50~86.6025~1~0.5~0~0",
    "LocalBlizzard": "0~100~50~86.6025~1~0.5~0",
    "AdjustableFan": "5~8.6603~0~0.4~0.5~1",
    "HarmfulSteam": "5~8.6603~0.2~0.5~0.3~0~100",
    "RainbowNoFade": "0~100~0~0~1,1,1,1,0.5,0.15",
    "WarpPoint": "0~0~NULL~NULL~NULL~NULL~NULL~NULL~2eae35dc-a691-40f0-8e85-6a8c20832e26~WatcherOnly~0~6~8~4~8~4~4~4~7~150~150~-1~0~0~false~false~false~false~false~0~-1~false",
    "DynamicWarpTarget": "0~0~0~false~false",
    "RippleLevelFilter": "0~100~0~0~0~0",
    "PrinceFilter": "0~100~0~0~0~0~0",
    "RippleEggFilter": "0~100~0~0~0",
    "Pomegranate": "17.3205~-10~7~10~60~0",
    "Fan": "5~8.6603~0.4~1",
    "FloatingDebris": "50~50~0~0~30~0.25~0.5~6~-50~50~0.5~0~0~Test Squares~0.5~0v0v0v0~0",
    "Network": "0~0~2~3~0.5~0.5~0.5",
    "CustomRot": "0~100~0~0~7~15~0.8~0.3~0.55~0.05~0.15~0.2~0.2~Default~Dot~Passive~2~0~1",
    "GooDrips": "0~100~0~0~0.5",
    "LobeTree": "0~100~0~0",
    "SkyWhalePathfinding": "0~100~0",
    "RippleSpawnEgg": "",
    "RippleEggDestination": "0~100~0~0~~0",
    "HideVoidSpawn": "0~100~VoidSpawn",
    "SpawnMigrationStream": "100^100~0^100~100^0~~70~100~120~RippleSpawn",
    "RippleTree": "0~100~0~0.5~right",
    "RippleStalk": "0~100~right",
}
# objects that start with something else than their kind of data does
OWN_DEFAULTS = {
    "WeaverSpot": "0~-100",
    "RedToken": "0~100~0~0~0~~~0~0~1~0",
    "DevToken": "0~100~0~0~0~~~0~0~0~1",
    "SSLightRod": "17.320507~-10.000001~0~0~80~0.5",
    "SeedCob": "0~0~7~10",
    "KarmaFlower": "0~0~5~7",
    "FlyLure": "0~0~4~9",
    "VultureGrub": "0~0~7~10",
    "DeadVultureGrub": "0~0~7~10",
    "MultiplayerItem": "Rock~17.320507~-10.000001~1",
    "SporePlant": "0~0~7~10",
    "GoldToken": "0~100~0~0~0~~~0~0~0~0",
    "BlueToken": "0~100~0~0~1~~~0~0~0~0",
    "GreenToken": "0~100~0~0~0~~~1~0~0~0",
    "NeedleEgg": "0~0~4~9",
    "BubbleGrass": "0~0~4~9",
    "Hazer": "0~0~7~10",
    "DeadHazer": "0~0~7~10",
    "Lantern": "0~0~4~9",
    "Pomegranate": "17.320507~-10.000001~7~10~60~0",
}
# group -> effects
EFFECTS = {
    "Gameplay": [
        "RoomWrap", "DustWave", "SKLightning", "ZeroG", "BrokenZeroG", "SSSwarmers", "SSMusic", "ElectricDeath",
        "BorderPushBack", "DayNight"],
    "Lighting": [
        "SkyBloom", "LightBurn", "SkyAndLightBloom", "Bloom", "Fog", "SunBlock", "SuperStructureProjector",
        "ProjectedScanLines", "Darkness", "Brightness", "Contrast", "Desaturation", "Hue", "DarkenLights",
        "WaterLights"],
    "WaterAndFlooding": [
        "InvertedWater", "Toxic Brine Water", "GeyserFrequency", "LightRain", "HeavyRain", "HeavyRainFlux",
        "BulletRain", "BulletRainFlux", "WaterFluxFrequency", "WaterFluxMinLevel", "WaterFluxMaxLevel",
        "WaterFluxMinDelay", "WaterFluxMaxDelay", "WaterFluxSpeed", "WaterFluxOffset", "WaterFluxRumble",
        "LethalWater", "SilenceWater", "WaterViscosity", "WaterDepth", "DirtyWater", "LavaSurface", "FastFloodDrain",
        "FastFloodPullDown"],
    "Decorations": [
        "Ripple Settings", "Outer Rim View", "Sentient Rot Spores", "Ancient Urban View", "Salt Flakes",
        "Inner Outer Rim View", "SKLightningHue", "Advertisements", "SkyDandelions", "Lightning", "BkgOnlyLightning",
        "ExtraLoudThunder", "GreenSparks", "VoidMelt", "ZeroGSpecks", "CorruptionSpores", "AboveCloudsView",
        "RoofTopView", "VoidSpawn", "ModifyEffectColorA", "ModifyEffectColorB", "PinkSky", "SandPuffs",
        "WindDirection", "HeatWave", "Coldness", "FairyParticles", "Dustpuffs"],
    "Insects": [
        "Flies", "FireFlies", "TinyDragonFly", "RockFlea", "RedSwarmer", "Ant", "Beetle", "WaterGlowworm", "Wasp",
        "Moth"],
    "Unsorted": [
        "Sentient Rot Infection", "SurfaceSandstorm", "FlowerWind", "BrokenPalette", "VoidSea", "LocustSwarmConfig",
        "FakeGate", "PixelShift"],
}
# effects with more than one amount -> [(name, starting value)]
SLIDERS = {
    "SKLightning": [("Amount", 1), ("Lethal Frequency", 0.1), ("Cosmetic Frequency", 0.1)],
    "ModifyEffectColorA": [("Hue", 0), ("Saturation", 0.5), ("Value", 0.5)],
    "ModifyEffectColorB": [("Hue", 0), ("Saturation", 0.5), ("Value", 0.5)],
    "WindDirection": [("Angle", 0), ("Strength", 0.25)],
    "FlowerWind": [("Minimum", 0.5), ("Maximum", 0.5), ("Turbulence", 0.5)],
    "LocustSwarmConfig": [("Density", 0.5), ("Volume", 0.5), ("Sound Proximity", 1), ("Fg Shadows", 0), ("Grounded", 0)],
}
DANGERS = [
    "Blizzard", "Sandstorm", "Rain", "Flood", "FloodAndRain", "None", "Thunder", "AerieBlizzard"]
TIMELINES = [
    "Spear", "Artificer", "Inv", "Red", "Gourmand", "White", "Yellow", "Rivulet", "Saint", "Watcher"]
PLAYERS = [
    "White", "Yellow", "Red", "Gourmand", "Artificer", "Rivulet", "Spear", "Saint", "Watcher"]
PEARLS = [
    "WORA", "WAUA", "DRONE", "ABSTRACT", "AUDIO_VOICEWIND1", "AUDIO_VOICEWIND2", "AUDIO_JAM1", "AUDIO_JAM2",
    "AUDIO_JAM3", "AUDIO_JAM4", "AUDIO_GROOVE", "TEXT_AUDIO_TALKSHOW", "TEXT_NOTIONOFSELF", "TEXT_SECRET",
    "TEXT_CONTEMPT", "TEXT_STARDUST", "TEXT_KITESDAY", "Spearmasterpearl", "SU_filt", "SI_chat3", "SI_chat4",
    "SI_chat5", "DM", "LC", "OE", "MS", "RM", "Rivulet_stomach", "LC_second", "CL", "VS", "BroadcastMisc", "Misc",
    "Misc2", "CC", "SI_west", "SI_top", "LF_west", "LF_bottom", "HI", "SH", "DS", "SB_filtration", "SB_ravine", "GW",
    "SL_bridge", "SL_moon", "SU", "UW", "PebblesPearl", "SL_chimney", "Red_stomach"]
SANDBOX = [
    "Barnacle", "Tardigrade", "Frog", "DrillCrab", "SandGrub", "BigSandGrub", "SmallMoth", "BigMoth", "BoxWorm",
    "FireSprite", "ScavengerTemplar", "ScavengerDisciple", "Loach", "RotLoach", "Rattler", "IndigoLizard",
    "BlizzardLizard", "BasiliskLizard", "PeachLizard", "ProtoLizard", "RotLizard", "Rat", "Angler", "SkyWhale",
    "AltSkyWhale", "RotDangleFruit", "RotSeedCob", "Pomegranate", "Boomerang", "GraffitiBomb", "BallToy", "SoftToy",
    "SpinToy", "WeirdToy", "MothGrub", "MirosVulture", "SpitLizard", "EelLizard", "MotherSpider", "TerrorLongLegs",
    "AquaCenti", "FireBug", "FireEgg", "HellSpear", "SingularityBomb", "JokeRifle", "SlugNPC", "VultureMask",
    "ScavengerElite", "EnergyCell", "ElectricSpear", "Inspector", "GooieDuck", "Pearl", "Yeek", "LillyPuck",
    "GlowWeed", "BigJelly", "DandelionPeach", "JungleLeech", "StowawayBug", "ZoopLizard", "Slugcat", "GreenLizard",
    "PinkLizard", "BlueLizard", "WhiteLizard", "BlackLizard", "YellowLizard", "CyanLizard", "RedLizard", "Salamander",
    "Fly", "CicadaA", "CicadaB", "Snail", "Leech", "SeaLeech", "PoleMimic", "TentaclePlant", "Scavenger",
    "VultureGrub", "Vulture", "KingVulture", "SmallCentipede", "MediumCentipede", "BigCentipede", "RedCentipede",
    "Centiwing", "TubeWorm", "Hazer", "LanternMouse", "Spider", "BigSpider", "SpitterSpider", "MirosBird",
    "BrotherLongLegs", "DaddyLongLegs", "Deer", "EggBug", "DropBug", "BigNeedleWorm", "SmallNeedleWorm", "JetFish",
    "BigEel", "Rock", "Spear", "FireSpear", "ScavengerBomb", "SporePlant", "Lantern", "FlyLure", "Mushroom",
    "FlareBomb", "PuffBall", "WaterNut", "FirecrackerPlant", "DangleFruit", "JellyFish", "BubbleGrass", "SlimeMold",
    "SeedCob"]
ARENAS = [
    "HP", "WSKA", "WSKB", "WRFA", "WRRA", "WPGA", "WARF", "WSKD", "WMPA", "WTDA", "WTDB", "WARG", "WARD", "WBLA",
    "WARE", "WRFB", "WSKC", "WVWA", "WVWB", "WARB", "WARC", "WPTA", "WARA", "WAUA", "LC", "MS", "HR", "DM", "OE",
    "RM", "Challenge", "ChallengeOnly", "CL", "VS", "LM", "GWold", "UG", "gutter", "filter", "Default", "Hidden",
    "SU", "HI", "CC", "GW", "SL", "SH", "DS", "SI", "LF", "UW", "SB", "SS"]
SAFARI = [
    "WSKA", "WSKB", "WRFA", "WRRA", "WPGA", "WARF", "WSKD", "WMPA", "WTDA", "WTDB", "WARG", "WARD", "WBLA", "WARE",
    "WRFB", "WSKC", "WVWA", "WVWB", "WARB", "WARC", "WPTA", "WARA", "WAUA", "WSUR", "WDSR", "WHIR", "WGWR", "WORA",
    "SU", "HI", "GW", "DS", "SH", "VS", "SL", "CC", "UW", "SS", "SI", "LF", "SB", "OE", "LC", "LM", "DM", "MS", "RM",
    "UG", "CL"]
CLASSES = [
    "Watcher", "Hunter", "Gourmand", "Rivulet", "Saint", "Artificer", "Spearmaster"]
CHATLOGS = [
    "Chatlog_SU0", "Chatlog_SU1", "Chatlog_SU2", "Chatlog_SU3", "Chatlog_SU4", "Chatlog_SU5", "Chatlog_SU6",
    "Chatlog_SU7", "Chatlog_SU8", "Chatlog_SU9", "Chatlog_HI0", "Chatlog_HI1", "Chatlog_HI2", "Chatlog_HI3",
    "Chatlog_HI4", "Chatlog_HI5", "Chatlog_HI6", "Chatlog_HI7", "Chatlog_HI8", "Chatlog_HI9", "Chatlog_DS0",
    "Chatlog_DS1", "Chatlog_DS2", "Chatlog_DS3", "Chatlog_DS4", "Chatlog_DS5", "Chatlog_DS6", "Chatlog_DS7",
    "Chatlog_DS8", "Chatlog_DS9", "Chatlog_SH0", "Chatlog_SH1", "Chatlog_SH2", "Chatlog_SH3", "Chatlog_SH4",
    "Chatlog_SH5", "Chatlog_SH6", "Chatlog_SH7", "Chatlog_SH8", "Chatlog_SH9", "Chatlog_GW0", "Chatlog_GW1",
    "Chatlog_GW2", "Chatlog_GW3", "Chatlog_GW4", "Chatlog_GW5", "Chatlog_GW6", "Chatlog_GW7", "Chatlog_GW8",
    "Chatlog_GW9", "Chatlog_CC0", "Chatlog_CC1", "Chatlog_CC2", "Chatlog_CC3", "Chatlog_CC4", "Chatlog_CC5",
    "Chatlog_CC6", "Chatlog_CC7", "Chatlog_CC8", "Chatlog_CC9", "Chatlog_LM0", "Chatlog_LM1", "Chatlog_LM2",
    "Chatlog_LM3", "Chatlog_LM4", "Chatlog_LM5", "Chatlog_LM6", "Chatlog_LM7", "Chatlog_LM8", "Chatlog_LM9",
    "Chatlog_DM0", "Chatlog_DM1", "Chatlog_DM2", "Chatlog_DM3", "Chatlog_DM4", "Chatlog_DM5", "Chatlog_DM6",
    "Chatlog_DM7", "Chatlog_DM8", "Chatlog_DM9", "Chatlog_UW0", "Chatlog_UW1", "Chatlog_UW2", "Chatlog_UW3",
    "Chatlog_UW4", "Chatlog_UW5", "Chatlog_UW6", "Chatlog_UW7", "Chatlog_UW8", "Chatlog_UW9", "Chatlog_SS0",
    "Chatlog_SS1", "Chatlog_SS2", "Chatlog_SS3", "Chatlog_SS4", "Chatlog_SS5", "Chatlog_SS6", "Chatlog_SS7",
    "Chatlog_SS8", "Chatlog_SS9", "Chatlog_LF0", "Chatlog_LF1", "Chatlog_LF2", "Chatlog_LF3", "Chatlog_LF4",
    "Chatlog_LF5", "Chatlog_LF6", "Chatlog_LF7", "Chatlog_LF8", "Chatlog_LF9", "Chatlog_SB0", "Chatlog_SB1",
    "Chatlog_SB2", "Chatlog_SB3", "Chatlog_SB4", "Chatlog_SB5", "Chatlog_SB6", "Chatlog_SB7", "Chatlog_SB8",
    "Chatlog_SB9", "Chatlog_SI0", "Chatlog_SI1", "Chatlog_SI2", "Chatlog_SI3", "Chatlog_SI4", "Chatlog_SI5",
    "Chatlog_SI6", "Chatlog_SI7", "Chatlog_SI8", "Chatlog_SI9", "Chatlog_Broadcast0", "Chatlog_Broadcast1",
    "Chatlog_Broadcast2", "Chatlog_Broadcast3", "Chatlog_Broadcast4", "Chatlog_Broadcast5", "Chatlog_Broadcast6",
    "Chatlog_Broadcast7", "Chatlog_Broadcast8", "Chatlog_Broadcast9", "Chatlog_Broadcast10", "Chatlog_Broadcast11",
    "Chatlog_Broadcast12", "Chatlog_Broadcast13", "Chatlog_Broadcast14", "Chatlog_Broadcast15", "Chatlog_Broadcast16",
    "Chatlog_Broadcast17", "Chatlog_Broadcast18", "Chatlog_Broadcast19", "DevCommentaryNode"]
DEBRIS = ["Rock", "Stardust", "Gilded Wind", "Rot Islands", "Big Tube", "Ripple", "Ripple Watcher", "Wavy Ripple",
          "Wavy Ripple Watcher", "Ripple Flow", "Ripple Flow Watcher", "Aurora", "Aurora Foreground", "Test Squares"]
FIXTURES = [
    "RedLight", "HolyFire", "ZapCoilLight", "DeepProcessing", "SlimeMoldLight", "RedSubmersible", "GlowWeedLight"]
INSECTS = [
    "StandardFly", "FireFly", "TinyDragonFly", "RockFlea", "GrassHopper", "RedSwarmer", "Ant", "Beetle",
    "WaterGlowworm", "Wasp", "Moth"]
SPRITES = [
    "Pixel", "Circle", "Dandelion", "Star_Thin", "Star_Thick", "Bubble_Thick", "Bubble_Thin", "Bubble_Thinnest",
    "Leaf", "Glyph", "AncientGlyph"]
EASING = [
    "SIN_IO", "LINEAR", "QUAD_IN", "QUAD_OUT", "EXP"]
SPAWN = [
    "VoidSpawn", "RippleSpawn", "RippleAmoeba", "RippleJelly", "RippleNoodle", "ElderRipple"]
