"""The effects of Rain World's level editor. Made by tools/translate_effects.py from the renderer's own scripts, so don't edit it.

The scripts are part of Drizzle and the community editor, see README.md.
"""
from lingo import *


def do_effectontile(q=None, c=None, q2=None, c2=None, effectr=None):
    efname = None
    savseed = None
    r2 = None
    if amount(q2, c2) > 0:
        efname = effectr.nm
        savseed = G.the_randomseed
        G.the_randomseed = seedfortile(P(q2, c2), G.effectSeed)
        case1 = low(efname)
        if case1 in ("slime", "rust", "barnacles", "erode", "melt", "roughen", "slimex3", "destructive melt", "super melt", "super erode", "decalsonlyslime", "ultra super erode", "colored barnacles", "sand", "impacts", "fat slime"):
            standard_applystandarderosion(q, c, 0, efname, effectr)
        elif case1 in ("root grass", "cacti", "rubble", "rain moss", "dandelions", "seed pods", "grass", "horse tails", "circuit plants", "feather plants", "storm plants", "colored rubble", "reeds", "lavenders", "seed grass", "hyacinths", "orb plants", "lollipop mold", "og grass"):
            standard_applystandardplant(q, c, 0, efname)
        elif case1 in ("sprawlbush", "featherfern", "fungus tree", "head lamp"):
            if amount(q2, c2) > 0:
                standard_apply3dsprawler(q, c, efname)
        elif case1 in ("sprawlroots", "fungus roots", "ceiling lamp"):
            if amount(q2, c2) > 0:
                standard_applyinverse3dsprawler(q, c, efname)
        elif case1 == "growers":
            if (random(100) < amount(q2, c2)) & (random(2) == 1):
                joar_applyhugeflower(q, c, 0)
        elif case1 == "arm growers":
            if (random(100) < amount(q2, c2)) & (random(2) == 1):
                joar_applyarmgrower(q, c, 0)
        elif case1 == "thorn growers":
            if (random(100) < amount(q2, c2)) & (random(3) > 1):
                joar_applythorngrower(q, c, 0)
        elif case1 == "hang roots":
            for r2 in span(1, 3):
                if random(100) < amount(q2, c2):
                    joar_applyhangroots(q, c, 0)
        elif case1 == "thick roots":
            if random(100) < amount(q2, c2):
                joar_applythickroots(q, c, 0)
        elif case1 == "rollers":
            if (random(100) < amount(q2, c2)) & (random(5) == 1):
                joar_applyroller(q, c, 0)
        elif case1 == "garbage spirals":
            if (random(100) < amount(q2, c2)) & (random(6) == 1):
                joar_applygarbagespiral(q, c, 0)
        elif case1 == "shadow plants":
            if (random(100) < amount(q2, c2)) & (random(3) == 1):
                joar_applyshadowplants(q, c, 0)
        elif case1 == "wires":
            if (random(100) < amount(q2, c2)) & (random(2) == 1):
                joar_applywire(q, c, 0)
        elif case1 == "chains":
            if (random(100) < amount(q2, c2)) & (random(2) == 1):
                joar_applychain(q, c, 0)
        elif case1 == "fungi flowers":
            if amount(q2, c2) > 0:
                joar_applyfungiflower(q, c)
        elif case1 == "lighthouse flowers":
            if amount(q2, c2) > 0:
                joar_applylhflower(q, c)
        elif case1 in ("fern", "giant mushroom"):
            if amount(q2, c2) > 0:
                joar_applybigplant(q, c)
        elif case1 == "blackgoo":
            joar_applyblackgoo(q, c, 0)
        elif case1 == "darkslime":
            joar_applydarkslime(q, c, effectr)
        elif case1 in ("restore as scaffolding", "restore as pipes"):
            joar_applyrestoreeffect(q, c, q2, c2, efname)
        elif case1 == "daddycorruption":
            joar_applydaddycorruption(q, c, amount(q2, c2))
        elif case1 == "corruption no eye":
            joar_applycorruptionnoeye(q, c, amount(q2, c2))
        elif case1 == "slag":
            joar_applycorruptionnoeye(q, c, amount(q2, c2))
        elif case1 == "fez tree":
            if amount(q2, c2) > 0:
                cappin_applyfeztree(q, c, 0)
        elif case1 == "brain growers":
            cappin_applybraingrowers(q, c, amount(q2, c2), 0)
        elif case1 == "upside down brain growers":
            cappin_applybraingrowers(q, c, amount(q2, c2), 1)
        elif case1 == "meat blobs":
            cappin_applymeatblobs(q, c, amount(q2, c2))
        elif case1 == "lslime":
            drfslimeapply(q, c, effectr)
        elif case1 == "dense mold":
            lb_applywlplant(q, c)
        elif case1 == "mini growers":
            if (random(100) < amount(q2, c2)) & (random(2) == 1):
                lb_applyminigrowers(q, c, 0)
        elif case1 == "colored fungi flowers":
            if low(G.gdLayer) == "c":
                if amount(q2, c2) > 0:
                    joar_applyfungiflower(q, c)
            else:
                if amount(q2, c2) > 0:
                    lb_applycoloredfungiflower(q, c)
        elif case1 == "colored lighthouse flowers":
            if low(G.gdLayer) == "c":
                if amount(q2, c2) > 0:
                    joar_applylhflower(q, c)
            else:
                if amount(q2, c2) > 0:
                    lb_applycoloredlhflower(q, c)
        elif case1 == "foliage":
            if amount(q2, c2) > 0:
                lb_applyfoliage(q, c)
        elif case1 == "assorted trash":
            if amount(q2, c2) > 0:
                lb_applyassortedtrash(q, c)
        elif case1 == "high grass":
            if amount(q2, c2) > 0:
                lb_applyhighgrass(q, c)
        elif case1 == "small springs":
            if amount(q2, c2) > 0:
                lb_applysmallsprings(q, c)
        elif case1 == "high fern":
            if amount(q2, c2) > 0:
                lb_applyhighfern(q, c)
        elif case1 == "mistletoe":
            if amount(q2, c2) > 0:
                lb_applymistletoe(q, c)
        elif case1 == "colored hang roots":
            if low(G.gdLayer) == "c":
                for r2 in span(1, 3):
                    if random(100) < amount(q2, c2):
                        joar_applyhangroots(q, c, 0)
            else:
                for r2 in span(1, 3):
                    if random(100) < amount(q2, c2):
                        lb_applycoloredhangroots(q, c, 0)
        elif case1 == "clovers":
            lb_applyresroots(q, c)
            standard_applystandarderosion(q, c, 0, efname, effectr)
        elif case1 == "colored wires":
            if low(G.gdIndLayer) == "c":
                if (random(100) < amount(q2, c2)) & (random(2) == 1):
                    joar_applywire(q, c, 0)
            else:
                if (random(100) < amount(q2, c2)) & (random(2) == 1):
                    lb_applycoloredwires(q, c, 0)
        elif case1 == "colored chains":
            if low(G.gdIndLayer) == "c":
                if (random(100) < amount(q2, c2)) & (random(2) == 1):
                    joar_applychain(q, c, 0)
            else:
                if (random(100) < amount(q2, c2)) & (random(2) == 1):
                    lb_applycoloredchains(q, c, 0)
        elif case1 == "ring chains":
            if (random(100) < amount(q2, c2)) & (random(2) == 1):
                lb_applyringchains(q, c, 0)
        elif case1 == "spinets":
            if (random(100) < amount(q2, c2)) & (random(3) > 1):
                lb_applyspinets(q, c, 0)
        elif case1 == "colored thick roots":
            if low(G.gdLayer) == "c":
                if random(100) < amount(q2, c2):
                    joar_applythickroots(q, c, 0)
            else:
                if random(100) < amount(q2, c2):
                    lb_applycoloredthickroots(q, c, 0)
        elif case1 == "colored shadow plants":
            if low(G.gdLayer) == "c":
                if (random(100) < amount(q2, c2)) & (random(3) == 1):
                    joar_applyshadowplants(q, c, 0)
            else:
                if (random(100) < amount(q2, c2)) & (random(3) == 1):
                    lb_applycoloredshadowplants(q, c, 0)
        elif case1 == "root plants":
            if (random(100) < amount(q2, c2)) & (random(3) == 1):
                lb_applyrootplants(q, c, 0)
        elif case1 == "wastewater mold":
            if low(G.gdLayer) == "c":
                joar_applycorruptionnoeye(q, c, amount(q2, c2))
            else:
                lb_applywastewatermold(q, c, amount(q2, c2))
        elif case1 == "little flowers":
            lb_applyflowers(q, c, amount(q2, c2))
        elif case1 == "ivy":
            for r2 in span(1, 3):
                if random(100) < amount(q2, c2):
                    misc_applyivy(q, c, 0)
        elif case1 == "left facing kelp":
            if (random(100) < amount(q2, c2)) & (random(2) == 1):
                dakras_applysidekelp(q, c)
        elif case1 == "right facing kelp":
            if (random(100) < amount(q2, c2)) & (random(2) == 1):
                dakras_applyflipsidekelp(q, c)
        elif case1 == "mixed facing kelp":
            if (random(100) < amount(q2, c2)) & (random(2) == 1):
                dakras_applymixkelp(q, c)
        elif case1 == "bubble grower":
            if (random(100) < amount(q2, c2)) & (random(2) == 1):
                dakras_applybubblegrower(q, c)
        elif case1 == "moss wall":
            dakras_applymosswall(q, c, amount(q2, c2))
        elif case1 == "club moss":
            dakras_applyclubmoss(q, c, amount(q2, c2))
        elif case1 == "horror growers":
            if (random(100) < amount(q2, c2)) & (random(3) > 1):
                nautillo_applyhorrorgrower(q, c, 0)
        elif case1 == "fuzzy growers":
            if (random(100) < amount(q2, c2)) & (random(3) > 1):
                nautillo_applyfuzzygrower(q, c)
        elif case1 == "coral growers":
            if (random(100) < amount(q2, c2)) & (random(3) > 1):
                nautillo_applycoralgrower(q, c, 0)
        elif case1 == "leaf growers":
            if (random(100) < amount(q2, c2)) & (random(3) > 1):
                nautillo_applyleafgrower(q, c, 0)
        elif case1 == "meat growers":
            if (random(100) < amount(q2, c2)) & (random(3) > 1):
                nautillo_applymeatgrower(q, c, 0)
        elif case1 == "thunder growers":
            if (random(100) < amount(q2, c2)) & (random(3) > 1):
                misc_applythundergrower(q, c, 0)
        elif case1 == "fancy growers":
            if (random(100) < amount(q2, c2)) & (random(3) > 1):
                intrepid_applyfancygrower(q, c, 0)
        elif case1 == "ice growers":
            if (random(100) < amount(q2, c2)) & (random(3) > 1):
                intrepid_applyicegrower(q, c, 0)
        elif case1 == "grass growers":
            if (random(100) < amount(q2, c2)) & (random(3) > 1):
                intrepid_applygrassgrower(q, c, 0)
        elif case1 == "mushroom stubs":
            misc_applymushroomstubs(q, c, amount(q2, c2))
        elif case1 == "mosaic plants":
            alduris_applymosaicplant(q, c)
        elif case1 == "cobwebs":
            alduris_applycobweb(q, c)
        elif case1 == "fingers":
            alduris_applyfingers(q, c)
        elif case1 == "grape roots":
            for r2 in span(1, 3):
                if random(100) < amount(q2, c2):
                    april_applygraperoots(q, c, 0)
        elif case1 == "hand growers":
            april_applyhandgrowers(q, c, 0)
        elif case1 == "spindles":
            april_applyspindle(q, c, 0)
        elif case1 == "wire bunches":
            april_applywirebunch(q, c, 0)
        elif case1 == "box grubs":
            april_applyjoarfw(q, c, 0)
        elif case1 == "orblings":
            if (random(100) < amount(q2, c2)) & (random(3) == 1):
                april_applyorblings(q, c)
        elif case1 == "mama orblings":
            april_applymamaorblings(q, c)
        elif case1 == "ripcords":
            if (random(100) < amount(q2, c2)) & (random(3) > 1):
                addy_applyripcords(q, c)
        elif case1 == "spud buds":
            if (random(100) < amount(q2, c2)) & (random(3) > 1):
                addy_applyspudbuds(q, c)
        elif case1 == "cross roses":
            if (random(100) < amount(q2, c2)) & (random(3) > 1):
                addy_applycrossroses(q, c)
        elif case1 == "smoke weeds":
            addy_applysmokeweed(q, c)
        elif case1 == "mushroom colonies":
            addy_applymushroomcolony(q, c)
        else:
            if G.gCustomEffects.getpos(efname) > 0:
                init_applycustomeffect(q, c, effectr, efname)
        G.the_randomseed = savseed


def standard_applystandardplant(q=None, c=None, eftc=None, tp=None):
    q2 = None
    c2 = None
    amount_ = None
    lsl = None
    layer_ = None
    cntr = None
    pnt = None
    lr = None
    freesides = None
    rct = None
    rnd = None
    flp = None
    gtrect = None
    rndsz = None
    cal = None
    rep = None
    caler = None
    rand = None
    getrct = None
    nrect = None
    newlr = None
    sz = None
    leandir = None
    checkforsolid = None
    rotat = None
    tppnt = None
    rubbl = None
    grafsz = None
    ang = None
    len_ = None
    stemcolor = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    amount_ = 17
    case1 = low(tp)
    if case1 == "root grass":
        amount_ = 12
    elif case1 == "grass":
        amount_ = 10
    elif case1 == "dandelions":
        amount_ = random(10)
    elif case1 == "seed pods":
        amount_ = random(5)
    elif case1 == "cacti":
        amount_ = 3
    elif case1 == "rain moss":
        amount_ = 9
    elif case1 == "rubble":
        amount_ = 11
    elif case1 == "colored rubble":
        amount_ = 11
    elif case1 == "horse tails":
        amount_ = (1 + random(3))
    elif case1 == "circuit plants":
        amount_ = 2
    elif case1 == "feather plants":
        amount_ = 4
    elif case1 == "reeds":
        amount_ = 2
    elif case1 in ("lavenders", "storm plants"):
        amount_ = 5
    elif case1 == "hyacinths":
        amount_ = 5
    elif case1 == "seed grass":
        amount_ = 5
    elif case1 == "orb plants":
        amount_ = 5
    elif case1 == "lollipop mold":
        amount_ = 5
    elif case1 == "og grass":
        amount_ = 7
    case2 = low(G.lrSup)
    if case2 == "all":
        lsl = L([1, 2, 3])
    elif case2 == "1":
        lsl = L([1])
    elif case2 == "2":
        lsl = L([2])
    elif case2 == "3":
        lsl = L([3])
    elif case2 == "1:st and 2:nd":
        lsl = L([1, 2])
    elif case2 == "2:nd and 3:rd":
        lsl = L([2, 3])
    else:
        lsl = L([1, 2, 3])
    for tmp_layer in list(lsl):
        layer_ = tmp_layer
        if (solid(q2, c2, layer_) != 1) & (solidafamv(P(q2, (c2 + 1)), layer_) == 1):
            tmp_cntr = 1
            while tmp_cntr <= ((amount(q2, c2) * 0.01) * amount_):
                cntr = tmp_cntr
                pnt = standard_givegroundpos(q, c, layer_)
                lr = (random(9) + ((layer_ - 1) * 10))
                case3 = low(tp)
                if case3 == "grass":
                    freesides = 0
                    if not solidafamv(P((q2 - 1), (c2 + 1)), layer_):
                        amount_ = div(amount_, 2)
                    if not solidafamv(P((q2 + 1), (c2 + 1)), layer_):
                        amount_ = div(amount_, 2)
                    rct = (rect(pnt, pnt) + rect(-10, -20, 10, 10))
                    rnd = random(20)
                    flp = (random(2) - 1)
                    if tb(flp):
                        rct = vertfliprect(rct)
                    gtrect = (rect(((rnd - 1) * 20), 0, (rnd * 20), 30) + rect(1, 0, 1, 0))
                    layer(lr).copypixels(member("GrassGraf"), rct, gtrect, D({"color": G.colr, "ink": 36}))
                    if not eq(G.colr, color(0, 255, 0)):
                        rct = (rect(pnt, pnt) + rect(-10, -20, 10, 10))
                        if tb(flp):
                            rct = vertfliprect(rct)
                        copypixelstoeffectcolor(G.gdLayer, lr, rct, "GrassGrad", gtrect, 0.5)
                elif case3 == "root grass":
                    freesides = 0
                    if not solidafamv(P((q2 - 1), (c2 + 1)), layer_):
                        freesides = (freesides + 1)
                    if not solidafamv(P((q2 + 1), (c2 + 1)), layer_):
                        freesides = (freesides + 1)
                    rct = (rect(pnt, pnt) + rect(-5, -17, 5, 3))
                    if (freesides > 0) | (amount_ < 0.5):
                        rnd = (10 + random(5))
                    else:
                        rnd = random(10)
                    flp = (random(2) - 1)
                    if tb(flp):
                        rct = vertfliprect(rct)
                    gtrect = (rect(((rnd - 1) * 10), 0, (rnd * 10), 30) + rect(1, 0, 1, 0))
                    layer(lr).copypixels(member("RootGrassGraf"), rct, gtrect, D({"color": G.colr, "ink": 36}))
                    if not eq(G.colr, color(0, 255, 0)):
                        rct = (rect(pnt, pnt) + rect(-5, -17, 5, 3))
                        if tb(flp):
                            rct = vertfliprect(rct)
                        copypixelstoeffectcolor(G.gdLayer, lr, rct, "RootGrassGrad", gtrect, 0.5)
                elif case3 == "seed pods":
                    rnd = random(7)
                    rct = (rect(pnt, pnt) + rect(-10, -77, 10, 3))
                    flp = (random(2) - 1)
                    gtrect = (rect(((rnd - 1) * 20), 0, (rnd * 20), 80) + rect(1, 0, 1, 0))
                    if tb(flp):
                        rct = vertfliprect(rct)
                    layer(lr).copypixels(member("SeedPodsGraf"), rct, gtrect, D({"color": G.colr, "ink": 36}))
                    if not eq(G.colr, color(0, 255, 0)):
                        rct = (rect(pnt, pnt) + rect(-10, -77, 10, 3))
                        if tb(flp):
                            rct = vertfliprect(rct)
                        copypixelstoeffectcolor(G.gdLayer, lr, rct, "SeedPodsGrad", gtrect, 0.5)
                elif case3 == "dandelions":
                    rnd = random(15)
                    rct = (rect(pnt, pnt) + rect(-6, -28, 6, 0))
                    flp = (random(2) - 1)
                    gtrect = (rect(((rnd - 1) * 12), 0, (rnd * 12), 28) + rect(1, 0, 1, 0))
                    if tb(flp):
                        rct = vertfliprect(rct)
                    layer(lr).copypixels(member("dandelionsGraf"), rct, gtrect, D({"color": G.colr, "ink": 36}))
                    copypixelstoeffectcolor(G.gdLayer, lr, rct, "dandelionsGrad", gtrect, 0.5)
                elif case3 == "reeds":
                    rnd = random(4)
                    rndsz = random(30)
                    rct = (rect(pnt, pnt) + rect(-60, (-190 - (rndsz * 2)), 60, 10))
                    flp = (random(2) - 1)
                    gtrect = rect(((rnd - 1) * 120), 1, (rnd * 120), 201)
                    if tb(flp):
                        rct = vertfliprect(rct)
                    layer(lr).copypixels(member("reedsGraf2"), rct, gtrect, D({"color": G.colr, "ink": 36}))
                    if low(G.gdLayer) != "c":
                        gradient(G.gdLayer, lr).copypixels(member("reedsGrad2"), rct, gtrect, D({"ink": 39}))
                elif case3 == "lavenders":
                    rnd = random(3)
                    rndsz = random(20)
                    rct = (rect(pnt, pnt) + rect(-4, (-103 - (rndsz * 2)), 4, 3))
                    flp = (random(2) - 1)
                    gtrect = rect(((rnd - 1) * 8), 1, (rnd * 8), 107)
                    if tb(flp):
                        rct = vertfliprect(rct)
                    layer(lr).copypixels(member("lavendersGraf"), rct, gtrect, D({"color": G.colr, "ink": 36}))
                    if not eq(G.colr, color(0, 255, 0)):
                        copypixelstoeffectcolor(G.gdLayer, lr, rct, "lavendersGrad", gtrect, 0.5)
                    for cal in span(0, 2):
                        for rep in span(-1, 1):
                            caler = 0
                            if cal == 2:
                                caler = 1
                            rand = random(5)
                            getrct = rect(((rand - 1) * 10), (1 + (10 * caler)), (rand * 10), (11 + (10 * caler)))
                            nrect = (rect(pnt, pnt) + rect(-5, ((-105 + (cal * 10)) - (rndsz * 2)), 5, ((-95 + (cal * 10)) - (rndsz * 2))))
                            newlr = restrict((lr + rep), 0, 29)
                            layer(newlr).copypixels(member("lavendersFlowers"), nrect, getrct, D({"color": G.colr, "ink": 36}))
                            if not eq(G.colr, color(0, 255, 0)):
                                gradient(G.gdLayer, newlr).copypixels(member("lavendersFlowers"), nrect, getrct, D({"ink": 39}))
                elif case3 == "hyacinths":
                    rnd = random(15)
                    rct = (rect(pnt, pnt) + rect(-10, -77, 10, 3))
                    flp = (random(2) - 1)
                    gtrect = (rect(((rnd - 1) * 20), 0, (rnd * 20), 80) + rect(1, 0, 1, 0))
                    rct = rotatetoquad(rct, (random(50) - 25))
                    layer(lr).copypixels(member("hyacinthGraf"), rct, gtrect, D({"color": G.colr, "ink": 36}))
                    if not eq(G.colr, color(0, 255, 0)):
                        copypixelstoeffectcolor(G.gdLayer, lr, rct, "hyacinthGrad", gtrect, 0.5)
                elif case3 == "seed grass":
                    rnd = random(15)
                    rct = (rect(pnt, pnt) + rect(-10, -47, 10, 3))
                    flp = (random(2) - 1)
                    gtrect = (rect(((rnd - 1) * 20), 0, (rnd * 20), 50) + rect(0, 1, 0, 1))
                    rct = rotatetoquad(rct, (random(50) - 25))
                    layer(lr).copypixels(member("seedGrassGraf"), rct, gtrect, D({"color": G.colr, "ink": 36}))
                    if not eq(G.colr, color(0, 255, 0)):
                        copypixelstoeffectcolor(G.gdLayer, lr, rct, "seedGrassGrad", gtrect, 0.5)
                elif case3 == "orb plants":
                    rnd = random(15)
                    rct = (rect(pnt, pnt) + rect(-20, -57, 20, 3))
                    flp = (random(2) - 1)
                    gtrect = (rect(((rnd - 1) * 40), 0, (rnd * 40), 60) + rect(1, 0, 1, 0))
                    rct = rotatetoquad(rct, (random(50) - 25))
                    layer(lr).copypixels(member("orbPlantGraf"), rct, gtrect, D({"color": G.colr, "ink": 36}))
                    if not eq(G.colr, color(0, 255, 0)):
                        copypixelstoeffectcolor(G.gdLayer, lr, rct, "orbPlantGrad", gtrect, 0.5)
                elif case3 == "circuit plants":
                    if random(300) > amount(q2, c2):
                        rnd = random(restrict(toint(((20 * ((amount(q2, c2) - 11) + random(21))) * 0.01)), 1, 16))
                        sz = (0.15 + (0.85 * power((amount(q2, c2) * 0.01), 0.85)))
                        rct = (rect(pnt, pnt) + rect((-20 * sz), (-95 * sz), (20 * sz), 5))
                        flp = (random(2) - 1)
                        gtrect = (rect(((rnd - 1) * 40), 0, (rnd * 40), 100) + rect(1, 0, 1, 0))
                        if tb(flp):
                            rct = vertfliprect(rct)
                        layer(lr).copypixels(member("CircuitPlantGraf"), rct, gtrect, D({"color": G.colr, "ink": 36}))
                        if sz < 0.75:
                            layer(lr).copypixels(member("CircuitPlantGraf"), (rct + rect(1, 0, 1, 0)), gtrect, D({"color": G.colr, "ink": 36}))
                            layer(lr).copypixels(member("CircuitPlantGraf"), (rct + rect(0, 1, 0, 1)), gtrect, D({"color": G.colr, "ink": 36}))
                        if not eq(G.colr, color(0, 255, 0)):
                            rct = (rect(pnt, pnt) + rect((-20 * sz), (-95 * sz), (20 * sz), 5))
                            if tb(flp):
                                rct = vertfliprect(rct)
                            copypixelstoeffectcolor(G.gdLayer, lr, rct, "CircuitPlantGrad", gtrect, 0.5)
                elif case3 == "storm plants":
                    if random(300) > amount(q2, c2):
                        rnd = random(restrict(toint(((20 * ((amount(q2, c2) - 11) + random(21))) * 0.01)), 1, 16))
                        sz = (0.15 + (0.85 * power((amount(q2, c2) * 0.01), 0.85)))
                        rct = (rect(pnt, pnt) + rect((-20 * sz), (-95 * sz), (20 * sz), 5))
                        flp = (random(2) - 1)
                        gtrect = (rect(((rnd - 1) * 40), 0, (rnd * 40), 100) + rect(1, 0, 1, 0))
                        if tb(flp):
                            rct = vertfliprect(rct)
                        layer(lr).copypixels(member("StormPlantGraf"), rct, gtrect, D({"color": G.colr, "ink": 36}))
                        if sz < 0.75:
                            layer(lr).copypixels(member("StormPlantGraf"), (rct + rect(1, 0, 1, 0)), gtrect, D({"color": G.colr, "ink": 36}))
                            layer(lr).copypixels(member("StormPlantGraf"), (rct + rect(0, 1, 0, 1)), gtrect, D({"color": G.colr, "ink": 36}))
                        if not eq(G.colr, color(0, 255, 0)):
                            rct = (rect(pnt, pnt) + rect((-20 * sz), (-95 * sz), (20 * sz), 5))
                            if tb(flp):
                                rct = vertfliprect(rct)
                            copypixelstoeffectcolor(G.gdLayer, lr, rct, "StormPlantGrad", gtrect, 0.5)
                elif case3 == "feather plants":
                    if random(300) > amount(q2, c2):
                        leandir = 0
                        if q2 > 1:
                            if (not afamvlvledit(P((q2 - 1), c2), layer_)) & (afamvlvledit(P((q2 - 1), (c2 + 1)), layer_) == 1):
                                leandir = (leandir + amount((q2 - 1), c2))
                            elif afamvlvledit(P((q2 - 1), c2), layer_) == 1:
                                leandir = (leandir - 90)
                        if q2 < (G.gLOprops.size.loch - 1):
                            if (not afamvlvledit(P((q2 + 1), c2), layer_)) & (afamvlvledit(P((q2 + 1), (c2 + 1)), layer_) == 1):
                                leandir = (leandir - amount((q2 + 1), c2))
                            elif afamvlvledit(P((q2 + 1), c2), layer_) == 1:
                                leandir = (leandir + 90)
                        rnd = random(restrict(toint(((20 * ((amount(q2, c2) - 11) + random(21))) * 0.01)), 1, 16))
                        sz = 1
                        rct = (rect(pnt, pnt) + rect((-20 * sz), (-90 * sz), (20 * sz), (100 * sz)))
                        gtrect = (rect(((rnd - 1) * 40), 0, (rnd * 40), 190) + rect(1, 0, 1, 0))
                        rct = rotatetoquad(rct, ((65.0 * (((leandir - 11) + random(21)) / 100.0)) + 0.1))
                        checkforsolid = ((((rct[1] + rct[2]) + rct[3]) + rct[4]) / 4.0)
                        if not eq(layer(lr).getpixel(checkforsolid.loch, checkforsolid.locv), color(255, 255, 255)):
                            if ((leandir - 11) + random(21)) > 0:
                                rct = flipquadh(rct)
                            layer(lr).copypixels(member("FeatherPlantGraf"), rct, gtrect, D({"color": G.colr, "ink": 36}))
                            if not eq(G.colr, color(0, 255, 0)):
                                copypixelstoeffectcolor(G.gdLayer, lr, rct, "FeatherPlantGrad", gtrect, 0.5)
                elif case3 == "horse tails":
                    rnd = restrict(random((3 + toint(((20 * amount(q2, c2)) * 0.01)))), 1, 14)
                    rct = (rect(pnt, pnt) + rect(-10, -48, 10, 2))
                    flp = (random(2) - 1)
                    gtrect = (rect(((rnd - 1) * 20), 0, (rnd * 20), 50) + rect(1, 0, 1, 0))
                    if tb(flp):
                        rct = vertfliprect(rct)
                    layer(lr).copypixels(member("HorseTailGraf"), rct, gtrect, D({"color": G.colr, "ink": 36}))
                    if not eq(G.colr, color(0, 255, 0)):
                        rct = (rect(pnt, pnt) + rect(-10, -48, 10, 2))
                        if tb(flp):
                            rct = vertfliprect(rct)
                        copypixelstoeffectcolor(G.gdLayer, lr, rct, "HorseTailGrad", gtrect, 0.5)
                elif case3 == "cacti":
                    tmp_rep = 1
                    while tmp_rep <= random(random(3)):
                        rep = tmp_rep
                        sz = (0.5 + (random((amount(q2, c2) * 0.7)) * 0.01))
                        rotat = (-45 + random(90))
                        if (not solidafamv(P((q2 - 1), (c2 + 1)), layer_)) | (afamvlvledit(P(q2, c2), layer_) == 3):
                            rotat = ((rotat - 10) - random(30))
                        if (not solidafamv(P((q2 + 1), (c2 + 1)), layer_)) | (afamvlvledit(P(q2, c2), layer_) == 2):
                            rotat = ((rotat + 10) + random(30))
                        tppnt = (pnt + ((degtovec(rotat) * 15) * sz))
                        rct = rotatetoquad((rect(((pnt + tppnt) * 0.5), ((pnt + tppnt) * 0.5)) + rect((-4 * sz), (-7 * sz), (4 * sz), (8 * sz))), lookatpoint(pnt, tppnt))
                        layer(lr).copypixels(member("bigCircle"), rct, member("bigCircle").rect, D({"color": G.colr, "ink": 36}))
                        if not eq(G.colr, color(0, 255, 0)):
                            rct = ((rect(tppnt, tppnt) + rect((-9 * sz), (-6 * sz), (9 * sz), (13 * sz))) + rect(-3, -3, 3, 3))
                            copypixelstoeffectcolor(G.gdLayer, lr, rct, "softBrush1", member("softBrush1").rect, 0.5)
                        tmp_rep = toint(rep) + 1
                elif case3 == "rubble":
                    rct = ((rect(pnt, pnt) + rect(-3, -3, 3, 3)) + rect((-random(3)), (-random(3)), random(3), random(3)))
                    rct = rotatetoquad(rct, random(360))
                    rubbl = random(4)
                    for rep in span(1, 4):
                        if ((lr + rep) - 1) > 29:
                            break
                        else:
                            layer(((lr + rep) - 1)).copypixels(member(cat("rubbleGraf", string(rubbl))), rct, member(cat("rubbleGraf", string(rubbl))).rect, D({"color": color(0, 255, 0), "ink": 36}))
                elif case3 == "colored rubble":
                    rct = ((rect(pnt, pnt) + rect(-3, -3, 3, 3)) + rect((-random(3)), (-random(3)), random(3), random(3)))
                    rct = rotatetoquad(rct, random(360))
                    rubbl = random(4)
                    for rep in span(1, 4):
                        if ((lr + rep) - 1) > 29:
                            break
                        else:
                            layer(((lr + rep) - 1)).copypixels(member(cat("rubbleGraf", string(rubbl))), rct, member(cat("rubbleGraf", string(rubbl))).rect, D({"color": G.colrInd, "ink": 36}))
                            if low(G.gdIndLayer) != "c":
                                gradient(G.gdIndLayer, ((lr + rep) - 1)).copypixels(member(cat("rubbleGraf", string(rubbl))), rct, member(cat("rubbleGraf", string(rubbl))).rect, D({"ink": 39}))
                elif case3 == "rain moss":
                    pnt = (pnt + ((degtovec(random(360)) * random(random(100))) * 0.04))
                    rct = (rect(pnt, pnt) + rect(-12, -12, 13, 13))
                    rct = rotatetoquad(rct, (((random(4) - 1) * 90) + 1))
                    gtrect = random(4)
                    gtrect = rect(((gtrect - 1) * 25), 0, (gtrect * 25), 25)
                    layer(lr).copypixels(member("rainMossGraf"), rct, gtrect, D({"color": G.colr, "ink": 36}))
                    if not eq(G.colr, color(0, 255, 0)):
                        tppnt = (depthpnt(pnt, (lr - 5)) + (degtovec(random(360)) * random(6)))
                        rct = ((rect(tppnt, tppnt) + rect(-20, -20, 20, 20)) + rect(0, 0, -15, -15))
                        copypixelstoeffectcolor(G.gdLayer, lr, rct, "softBrush1", member("softBrush1").rect, 0.5)
                elif case3 == "lollipop mold":
                    if random(300) > amount(q2, c2):
                        grafsz = P(20, 20)
                        rnd = (random(3) - 1)
                        if amount(q2, c2) > 60:
                            rnd = (random(5) - 1)
                        sz = (0.5 + (random((amount(q2, c2) * 0.5)) * 0.01))
                        ang = (random(31) - 16.0)
                        len_ = ((random(8) + 12) / 2.0)
                        pnt = (pnt - P(0, len_))
                        rct = rotatetoquadfix((rect(pnt, pnt) + rect(-0.75, (-len_), 0.75, len_)), ang)
                        stemcolor = color(150, 0, 0)
                        if layer_ == 2:
                            stemcolor = color(255, 0, 0)
                        layer(lr).copypixels(G.DRPxl, rct, rect(0, 0, 1, 1), D({"color": color(150, 0, 0), "ink": 36}))
                        pnt = (pnt - (P(cos((((ang + 90) * pi) / 180.0)), sin((((ang + 90) * pi) / 180.0))) * ((len_ + (10 * sz)) - 2)))
                        rct = rotatetoquadfix((rect(pnt, pnt) + (rect(-10, -10, 10, 10) * sz)), ang)
                        layer(lr).copypixels(member("lollipopMoldGraf"), rct, rect((20 * rnd), 1, (20 * (rnd + 1)), 20), D({"color": G.colr, "ink": 36}))
                        if not eq(G.colr, color(0, 255, 0)):
                            copypixelstoeffectcolor(G.gdLayer, lr, rct, "lollipopMoldGraf", rect((20 * rnd), 21, (20 * (rnd + 1)), 39), 0.5, ((random(20) + 80.0) / 100.0))
                elif case3 == "og grass":
                    freesides = 0
                    if not solidafamv(P((q2 - 1), (c2 + 1)), layer_):
                        freesides = (freesides + 1)
                    if not solidafamv(P((q2 + 1), (c2 + 1)), layer_):
                        freesides = (freesides + 1)
                    rand = random(3)
                    rct = (rect(pnt, pnt) + rect((-5 * rand), (-17 * rand), (5 * rand), (3 * rand)))
                    if (freesides > 0) | (amount_ < 0.5):
                        rnd = (10 + random(5))
                    else:
                        rnd = random(15)
                    flp = (random(2) - 1)
                    if tb(flp):
                        rct = vertfliprect(rct)
                    gtrect = (rect(((rnd - 1) * 20), 0, (rnd * 19), 50) + rect(1, 0, 1, 0))
                    layer(lr).copypixels(member("grassoggraf"), rct, gtrect, D({"color": G.colr, "ink": 36}))
                    if not eq(G.colr, color(0, 255, 0)):
                        rct = (rect(pnt, pnt) + rect((-5 * rand), (-17 * rand), (5 * rand), (3 * rand)))
                        if tb(flp):
                            rct = vertfliprect(rct)
                        copypixelstoeffectcolor(G.gdLayer, lr, rct, "RootGrassGrad", gtrect, 0.5)
                tmp_cntr = toint(cntr) + 1


def standard_givegroundpos(q=None, c=None, l=None):
    q2 = None
    c2 = None
    mdpnt = None
    pnt = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    mdpnt = givemiddleoftile(P(q, c))
    pnt = (mdpnt + P((-11 + random(21)), 10))
    if kind(q2, c2, l) == 3:
        pnt.locv = ((pnt.locv - (pnt.loch - mdpnt.loch)) - 5)
    elif kind(q2, c2, l) == 2:
        pnt.locv = ((pnt.locv - (mdpnt.loch - pnt.loch)) - 5)
    return pnt


def standard_apply3dsprawler(q=None, c=None, effc=None):
    q2 = None
    c2 = None
    big = None
    lr = None
    layer_ = None
    lrrange = None
    sts = None
    pnt = None
    expectedlife = None
    branches = None
    pos = None
    lstpos = None
    generaldir = None
    lstaimpnt = None
    brlr = None
    brlrdir = None
    avoidwalls = None
    tiredness = None
    branch = None
    basethickness = None
    startlifetime = None
    step = None
    aimpnt = None
    dir = None
    lstlayer = None
    smllst = None
    wall = None
    bggst = None
    pstcolor = None
    fc = None
    lngth = None
    cntr = None
    rct = None
    ftness = None
    thickness = None
    rnd = None
    rct2 = None
    circlestep = None
    stumpradius = None
    circlepnt = None
    randangle = None
    randanglepos = None
    insidestep = None
    headsize = None
    headlampsprite = None
    overallrnd = None
    rctl = None
    rctr = None
    fruitrnd = None
    fruitrct = None
    fruitrctr = None
    fruitrctl = None
    fruitspriterct = None
    blnd = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    big = 0
    if (c > 1) & ((c2 - 1) > 0):
        big = (amount(q2, (c2 - 1)) > 0)
    lr = 1
    case4 = low(G.lrSup)
    if case4 == "all":
        layer_ = random(3)
        lrrange = L([0, 29])
    elif case4 == "1":
        layer_ = 1
    elif case4 == "2":
        layer_ = 2
        lrrange = L([6, 29])
    elif case4 == "3":
        layer_ = 3
        lrrange = L([6, 29])
    elif case4 == "1:st and 2:nd":
        layer_ = random(2)
        lrrange = L([0, 29])
    elif case4 == "2:nd and 3:rd":
        layer_ = (random(2) + 1)
        lrrange = L([6, 29])
    else:
        layer_ = random(3)
        lrrange = L([0, 29])
    lr = ((((layer_ - 1) * 10) + random(9)) - 1)
    if layer_ == 1:
        if lr < 5:
            lrrange = L([0, 5])
        else:
            lrrange = L([6, 29])
    case5 = low(effc)
    if case5 == "sprawlbush":
        sts = D({"branches": ((10 + random(10)) + (15 * big)), "expectedbranchlife": D({"small": 20, "big": 35, "smallrandom": 30, "bigrandom": 70}), "starttired": 0, "avoidwalls": 1.0, "generaldir": 0.6, "randomdir": 1.2, "step": 6.0})
    elif case5 == "featherfern":
        sts = D({"branches": ((3 + random(3)) + (3 * big)), "expectedbranchlife": D({"small": 130, "big": 200, "smallrandom": 50, "bigrandom": 100}), "starttired": (-77 - (77 * big)), "avoidwalls": 0.6, "generaldir": 1.2, "randomdir": 0.6, "step": 2.0, "feathercounter": 0, "airroots": 0})
    elif case5 == "fungus tree":
        sts = D({"branches": ((10 + random(10)) + (15 * big)), "expectedbranchlife": D({"small": 30, "big": 60, "smallrandom": 15, "bigrandom": 30}), "starttired": 0, "avoidwalls": 0.8, "generaldir": 0.8, "randomdir": 1.0, "step": 3.0, "thickness": ((6 + random(3)) * (1 + (big * 0.4))), "branchpoints": L([])})
    elif case5 == "head lamp":
        sts = D({"branches": 1, "expectedbranchlife": D({"small": 80, "big": 160, "smallrandom": 5, "bigrandom": 20}), "starttired": 0, "avoidwalls": 0.8, "generaldir": 3, "randomdir": 10, "step": 3.0, "thickness": ((10 + random(3)) * (1 + (big * 0.4))), "branchpoints": L([])})
    if (not afamvlvledit(P(q2, c2), layer_)) & (afamvlvledit(P(q2, (c2 + 1)), layer_) == 1):
        pnt = (givemiddleoftile(P(q, c)) + P((-10 + random(20)), 10))
        case6 = low(effc)
        if case6 in ("fungus tree", "head lamp"):
            if tb(big):
                expectedlife = (sts.expectedbranchlife.big + random(sts.expectedbranchlife.bigrandom))
            else:
                expectedlife = (sts.expectedbranchlife.small + random(sts.expectedbranchlife.smallrandom))
            sts.branchpoints = L([D({"pos": pnt, "dir": P(0, -1), "thickness": sts.thickness, "layer": lr, "lifeleft": expectedlife, "tired": sts.starttired})])
        for branches in span(1, sts.branches):
            pos = P(pnt.loch, pnt.locv)
            lstpos = P(pnt.loch, pnt.locv)
            generaldir = degtovec((-60 + random(120)))
            lstaimpnt = generaldir
            brlr = lr
            brlrdir = (101 + random(201))
            avoidwalls = 2.0
            tiredness = sts.starttired
            if tb(big):
                expectedlife = (sts.expectedbranchlife.big + random(sts.expectedbranchlife.bigrandom))
            else:
                expectedlife = (sts.expectedbranchlife.small + random(sts.expectedbranchlife.smallrandom))
            case7 = low(effc)
            if case7 == "featherfern":
                sts.airroots = (25 + (15 * big))
            elif case7 in ("fungus tree", "head lamp"):
                branch = sts.branchpoints[random(sts.branchpoints.count)]
                sts.branchpoints.deleteone(branch)
                basethickness = branch.thickness
                pos = branch.pos
                lstpos = branch.pos
                brlr = branch.layer
                generaldir = branch.dir
                lstaimpnt = branch.dir
                tiredness = branch.tired
                expectedlife = restrict(((branch.lifeleft - 11) + random(21)), 5, 200)
                startlifetime = expectedlife
            tmp_step = 1
            while tmp_step <= expectedlife:
                step = tmp_step
                lstpos = pos
                case8 = low(effc)
                if case8 == "featherfern":
                    tiredness = (((tiredness + 0.5) + abs((tiredness * 0.05))) - (0.3 * big))
                elif case8 in ("fungus tree", "head lamp"):
                    tiredness = (-90 * (1.0 - ((startlifetime - step) / tofloat(startlifetime))))
                aimpnt = (((generaldir * sts.generaldir) + (degtovec(random(360)) * sts.randomdir)) + P(0, (tiredness * 0.01)))
                for tmp_dir in list(L([P(-1, 0), P(-1, -1), P(0, -1), P(1, -1), P(1, 0), P(1, 1), P(0, 1), P(-1, 1)])):
                    dir = tmp_dir
                    if afamvlvledit(((givegridpos(lstpos) + dir) + G.gRenderCameraTilePos), (toint(((brlr / 10.0) - 0.4999)) + 1)) == 1:
                        aimpnt = (aimpnt - (dir * avoidwalls))
                        avoidwalls = restrict((avoidwalls - 0.06), 0.2, 2)
                        step = (step + (low(effc) != "fungus tree"))
                    else:
                        aimpnt = (aimpnt + (dir * 0.1))
                avoidwalls = restrict((avoidwalls + 0.03), 0.2, 2)
                lstlayer = brlr
                brlr = (brlr + (brlrdir * 0.01))
                smllst = lrrange[1]
                if (toint(((lstlayer / 10.0) - 0.4999)) + 1) > 1:
                    if afamvlvledit((givegridpos(pos) + G.gRenderCameraTilePos), ((toint(((lstlayer / 10.0) - 0.4999)) + 1) - 1)) == 1:
                        wall = (toint(((lstlayer / 10.0) - 0.4999)) * 10)
                        if wall > 0:
                            wall = (wall - 1)
                        smllst = restrict(smllst, wall, 0)
                bggst = lrrange[2]
                if (toint(((lstlayer / 10.0) - 0.4999)) + 1) < 3:
                    if afamvlvledit((givegridpos(pos) + G.gRenderCameraTilePos), ((toint(((lstlayer / 10.0) - 0.4999)) + 1) + 1)) == 1:
                        wall = ((toint(((restrict(lstlayer, 1, 29) / 10.0) + 0.4999)) * 10) - 1)
                        bggst = restrict(bggst, 0, wall)
                if brlr < smllst:
                    brlr = smllst
                    brlrdir = random(41)
                if brlr > bggst:
                    brlr = bggst
                    brlrdir = (-random(41))
                aimpnt = (((aimpnt + lstaimpnt) + lstaimpnt) / 3.0)
                lstaimpnt = aimpnt
                pos = (pos + movetopoint(P(0, 0), aimpnt, sts.step))
                pstcolor = 0
                case9 = low(effc)
                if case9 == "featherfern":
                    if sts.airroots > 0:
                        sts.feathercounter = 20
                        sts.airroots = (sts.airroots - 1)
                    sts.feathercounter = (((sts.feathercounter + (diag(pos, lstpos) * 0.5)) + abs((pos.loch - lstpos.loch))) + abs((lstlayer - brlr)))
                    if sts.feathercounter > (8 + (((expectedlife - step) / tofloat(expectedlife)) * 12)):
                        sts.feathercounter = (sts.feathercounter - (8 + (((expectedlife - step) / tofloat(expectedlife)) * 12)))
                        fc = ((expectedlife - step) / tofloat(expectedlife))
                        fc = (1.0 - fc)
                        fc = (fc * fc)
                        fc = (1.0 - fc)
                        lngth = ((sin((fc * pi)) * (abs((pos.locv - pnt.locv)) + 120)) / 3.0)
                        for cntr in span(1, sts.airroots):
                            lngth = (((lngth * 6.0) + (abs((pos.locv - pnt.locv)) + 4)) / 7.0)
                        for tmp_rct in list(L([(rect(pos, pos) + rect(0, 0, 1, lngth)), (rect(pos, pos) + rect(1, 0, 2, (lngth - random(random(random((toint(lngth) + 1)))))))])):
                            rct = tmp_rct
                            layer(toint(brlr)).copypixels(PXL, rct, PXL.rect, D({"ink": 36, "color": G.colr}))
                        copypixelstoeffectcolor(G.gdLayer, brlr, (rect(pos, pos) + rect(-6, 0, 6, (lngth + 2))), "featherFernGradient", member("featherFernGradient").rect, 0.5)
                        pstcolor = 1
                    fc = ((expectedlife - step) / tofloat(expectedlife))
                    fc = (fc * fc)
                    ftness = (sin((fc * pi)) * (4 + (1 * big)))
                    rct = ((rect(pos, pos) + rect(-1, -3, 1, 3)) + rect((-ftness), (-ftness), ftness, ftness))
                    rct = rotatetoquad(rct, lookatpoint(pos, lstpos))
                    brlrdir = ((brlrdir - 4) + random(7))
                elif case9 == "sprawlbush":
                    rct = (rect(pos, pos) + rect(-2, -5, 2, 5))
                    rct = rotatetoquad(rct, lookatpoint(pos, lstpos))
                    brlrdir = ((brlrdir - 11) + random(21))
                    pstcolor = 1
                elif case9 == "fungus tree":
                    thickness = (((startlifetime - step) / tofloat(startlifetime)) * basethickness)
                    sts.branchpoints.add(D({"pos": pos, "dir": movetopoint(P(0, 0), aimpnt, 1.0), "thickness": thickness, "layer": brlr, "lifeleft": (startlifetime - step), "tired": tiredness}))
                    if eq(step, expectedlife):
                        rnd = random(5)
                        rct = (rect(pos, pos) + rect(-5, -19, 5, 1))
                        if random(2) == 1:
                            rct = vertfliprect(rct)
                        layer(toint(brlr)).copypixels(member("fungusTreeTops"), rct, rect(((rnd - 1) * 10), 1, (rnd * 10), 21), D({"ink": 36, "color": G.colr}))
                        copypixelstoeffectcolor(G.gdLayer, brlr, (rect(pos, pos) + rect(-7, -11, 7, 3)), "softBrush1", member("softBrush1").rect, 0.5)
                    rct = ((rect(pos, pos) + rect(-1, -3, 1, 3)) + rect((-thickness), (-thickness), thickness, thickness))
                    rct = rotatetoquad(rct, lookatpoint(pos, lstpos))
                    brlrdir = ((brlrdir - 11) + random(21))
                    pstcolor = 1
                elif case9 == "head lamp":
                    thickness = (((startlifetime - step) / tofloat(startlifetime)) * basethickness)
                    sts.branchpoints.add(D({"pos": pos, "dir": movetopoint(P(0, 0), aimpnt, 1.0), "thickness": thickness, "layer": brlr, "lifeleft": (startlifetime - step), "tired": tiredness}))
                    if step <= 7:
                        rct = (thickness * 7)
                        rct2 = rect(-8, 0, 9, 17)
                        for circlestep in span(0, 3):
                            rct = (rct - div(rct, 10))
                            stumpradius = div(rct, 2)
                            rnd = stumpradius
                            for circlepnt in span(0, rnd):
                                randangle = random(180)
                                randangle = (randangle * (pi / 180))
                                randanglepos = P((sin(randangle) * 100), (cos(randangle) * 100))
                                randanglepos = (randanglepos * random(stumpradius))
                                randanglepos = div(randanglepos, 100)
                                for insidestep in span(0, 2):
                                    if ((brlr - (insidestep + circlestep)) < 29) & ((brlr - (insidestep + circlestep)) > 0):
                                        layer((toint(brlr) - (insidestep + circlestep))).copypixels(member("blob"), ((rct2 + rect(randanglepos, randanglepos)) + rect(pos, pos)), member("blob").rect, D({"ink": 36, "color": G.colr}))
                    if eq(step, expectedlife):
                        rnd = random(4)
                        headsize = (rect(-79, -9, 80, 10) + rect(pos, pos))
                        headlampsprite = rect((160 * (rnd - 1)), 0, (160 * rnd), 19)
                        rnd = (random(15) + 7)
                        overallrnd = (random(80) - 40)
                        rctl = rotatetoquadfix(headsize, (rnd + overallrnd))
                        rctr = rotatetoquadfix(headsize, (((-1 * rnd) + overallrnd) + random(5)))
                        fruitrnd = random(6)
                        fruitrct = rect(-17, -10, 18, 10)
                        fruitrctr = rotatetoquadfix((fruitrct + rect(rctr[3], rctr[3])), div((rnd + overallrnd), 2))
                        fruitrctl = rotatetoquadfix((fruitrct + rect(rctl[4], rctl[4])), div((rnd + overallrnd), 2))
                        fruitspriterct = rect((35 * (fruitrnd - 1)), 0, (35 * fruitrnd), 20)
                        if (toint(brlr) - 1) < 0:
                            brlr = (brlr + 1)
                        layer((toint(brlr) - 1)).copypixels(member("HeadLampFruitGraf"), fruitrctr, fruitspriterct, D({"ink": 36, "color": G.lampColr}))
                        copypixelstorooteffectcolor(G.lampLayer, (brlr - 1), fruitrctr, "HeadLampFruitGraf", fruitspriterct, 0.5, 1)
                        fruitrnd = random(6)
                        fruitspriterct = rect((35 * (fruitrnd - 1)), 0, (35 * fruitrnd), 20)
                        layer((toint(brlr) - 1)).copypixels(member("HeadLampFruitGraf"), (fruitrctl - rect(0, 0, 0, 3)), fruitspriterct, D({"ink": 36, "color": G.lampColr}))
                        copypixelstorooteffectcolor(G.lampLayer, (brlr - 1), (fruitrctl - rect(0, 0, 0, 3)), "HeadLampFruitGraf", fruitspriterct, 0.5, 1)
                        layer(toint(brlr)).copypixels(member("HeadLampGrafR"), rctr, headlampsprite, D({"ink": 36, "color": G.colr}))
                        layer(toint(brlr)).copypixels(member("HeadLampGrafL"), rctl, headlampsprite, D({"ink": 36, "color": G.colr}))
                        copypixelstoeffectcolor(G.gdLayer, brlr, rctr, "HeadLampGrafR", headlampsprite, 0.5, -1)
                        copypixelstoeffectcolor(G.gdLayer, brlr, rctl, "HeadLampGrafL", headlampsprite, 0.5, -1)
                        copypixelstoeffectcolor(G.gdLayer, brlr, rctr, "HeadLampGrad", member("HeadLampGrad").rect, 0.5, 1)
                        copypixelstoeffectcolor(G.gdLayer, brlr, rctl, "HeadLampGrad", member("HeadLampGrad").rect, 0.5, 1)
                    rct = ((rect(pos, pos) + rect(-1, -3, 1, 3)) + rect((-thickness), (-thickness), thickness, thickness))
                    rct = rotatetoquad(rct, lookatpoint(pos, lstpos))
                    brlrdir = ((brlrdir - 11) + random(21))
                    pstcolor = 1
                layer(toint(brlr)).copypixels(member("blob"), rct, member("blob").rect, D({"ink": 36, "color": G.colr}))
                layer(toint(lstlayer)).copypixels(member("blob"), rct, member("blob").rect, D({"ink": 36, "color": G.colr}))
                if tb(pstcolor):
                    blnd = (((1.0 - ((expectedlife - step) / tofloat(expectedlife))) * 25) + random(((1.0 - ((expectedlife - step) / tofloat(expectedlife))) * 75)))
                    if low(effc) == "fungus tree":
                        blnd = ((1.0 - ((expectedlife - step) / tofloat(expectedlife))) * 100)
                    if low(effc) == "head lamp":
                        blnd = ((1.0 - ((expectedlife - step) / tofloat(expectedlife))) * 50)
                    member("softbrush2").copypixels(PXL, member("softbrush2").rect, rect(0, 0, 1, 1), D({"color": color(255, 255, 255)}))
                    member("softbrush2").copypixels(member("softbrush1"), member("softbrush2").rect, member("softbrush1").rect, D({"blend": blnd}))
                    copypixelstoeffectcolor(G.gdLayer, brlr, rotatetoquad((rect(pos, pos) + rect(-17, -25, 17, 25)), lookatpoint(pos, lstpos)), "softBrush2", member("softBrush1").rect, 0.5)
                tmp_step = toint(step) + 1


def standard_applyinverse3dsprawler(q=None, c=None, effc=None):
    q2 = None
    c2 = None
    big = None
    lr = None
    layer_ = None
    lrrange = None
    sts = None
    pnt = None
    expectedlife = None
    branches = None
    pos = None
    lstpos = None
    generaldir = None
    lstaimpnt = None
    brlr = None
    brlrdir = None
    avoidwalls = None
    tiredness = None
    branch = None
    basethickness = None
    startlifetime = None
    step = None
    aimpnt = None
    dir = None
    lstlayer = None
    smllst = None
    wall = None
    bggst = None
    pstcolor = None
    rct = None
    thickness = None
    rnd = None
    rct2 = None
    circlestep = None
    stumpradius = None
    circlepnt = None
    randangle = None
    randanglepos = None
    insidestep = None
    headsize = None
    headlampsprite = None
    overallrnd = None
    rctl = None
    rctr = None
    fruitrnd = None
    fruitrct = None
    fruitrctr = None
    fruitrctl = None
    fruitspriterct = None
    blnd = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    big = 0
    if (c > 1) & ((c2 - 1) > 0):
        big = (amount(q2, (c2 + 1)) > 0)
    lr = 1
    case10 = low(G.lrSup)
    if case10 == "all":
        layer_ = random(3)
        lrrange = L([0, 29])
    elif case10 == "1":
        layer_ = 1
    elif case10 == "2":
        layer_ = 2
        lrrange = L([6, 29])
    elif case10 == "3":
        layer_ = 3
        lrrange = L([6, 29])
    elif case10 == "1:st and 2:nd":
        layer_ = random(2)
        lrrange = L([0, 29])
    elif case10 == "2:nd and 3:rd":
        layer_ = (random(2) + 1)
        lrrange = L([6, 29])
    else:
        layer_ = random(3)
        lrrange = L([0, 29])
    lr = ((((layer_ - 1) * 10) + random(9)) - 1)
    if layer_ == 1:
        if lr < 5:
            lrrange = L([0, 5])
        else:
            lrrange = L([6, 29])
    case11 = low(effc)
    if case11 == "sprawlroots":
        sts = D({"branches": ((10 + random(10)) + (15 * big)), "expectedbranchlife": D({"small": 20, "big": 35, "smallrandom": 30, "bigrandom": 70}), "starttired": 0, "avoidwalls": 1.0, "generaldir": 0.6, "randomdir": 1.2, "step": 6.0})
    elif case11 == "fungus roots":
        sts = D({"branches": ((10 + random(10)) + (15 * big)), "expectedbranchlife": D({"small": 30, "big": 60, "smallrandom": 15, "bigrandom": 30}), "starttired": 0, "avoidwalls": 0.8, "generaldir": 0.8, "randomdir": 1.0, "step": 3.0, "thickness": ((6 + random(3)) * (1 + (big * 0.4))), "branchpoints": L([])})
    elif case11 == "ceiling lamp":
        sts = D({"branches": 1, "expectedbranchlife": D({"small": 80, "big": 160, "smallrandom": 5, "bigrandom": 20}), "starttired": 0, "avoidwalls": 0.8, "generaldir": 3, "randomdir": 10, "step": 3.0, "thickness": ((10 + random(3)) * (1 + (big * 0.4))), "branchpoints": L([])})
    if (not afamvlvledit(P(q2, c2), layer_)) & (afamvlvledit(P(q2, (c2 - 1)), layer_) == 1):
        pnt = (givemiddleoftile(P(q, c)) + P((-10 + random(20)), -10))
        case12 = low(effc)
        if case12 in ("fungus roots", "ceiling lamp"):
            if tb(big):
                expectedlife = (sts.expectedbranchlife.big + random(sts.expectedbranchlife.bigrandom))
            else:
                expectedlife = (sts.expectedbranchlife.small + random(sts.expectedbranchlife.smallrandom))
            sts.branchpoints = L([D({"pos": pnt, "dir": P(0, 1), "thickness": sts.thickness, "layer": lr, "lifeleft": expectedlife, "tired": sts.starttired})])
        for branches in span(1, sts.branches):
            pos = P(pnt.loch, pnt.locv)
            lstpos = P(pnt.loch, pnt.locv)
            generaldir = degtovec(((-60 + random(120)) + 180))
            lstaimpnt = generaldir
            brlr = lr
            brlrdir = (101 + random(201))
            avoidwalls = 2.0
            tiredness = sts.starttired
            if tb(big):
                expectedlife = (sts.expectedbranchlife.big + random(sts.expectedbranchlife.bigrandom))
            else:
                expectedlife = (sts.expectedbranchlife.small + random(sts.expectedbranchlife.smallrandom))
            case13 = low(effc)
            if case13 in ("fungus roots", "ceiling lamp"):
                branch = sts.branchpoints[random(sts.branchpoints.count)]
                sts.branchpoints.deleteone(branch)
                basethickness = branch.thickness
                pos = branch.pos
                lstpos = branch.pos
                brlr = branch.layer
                generaldir = branch.dir
                lstaimpnt = branch.dir
                tiredness = branch.tired
                expectedlife = restrict(((branch.lifeleft - 11) + random(21)), 5, 200)
                startlifetime = expectedlife
            tmp_step = 1
            while tmp_step <= expectedlife:
                step = tmp_step
                lstpos = pos
                case14 = low(effc)
                if case14 in ("fungus roots", "ceiling lamp"):
                    tiredness = (-90 * (1.0 - ((startlifetime - step) / tofloat(startlifetime))))
                aimpnt = (((generaldir * sts.generaldir) + (degtovec(random(360)) * sts.randomdir)) - P(0, (tiredness * 0.01)))
                for tmp_dir in list(L([P(-1, 0), P(-1, -1), P(0, -1), P(1, -1), P(1, 0), P(1, 1), P(0, 1), P(-1, 1)])):
                    dir = tmp_dir
                    if afamvlvledit(((givegridpos(lstpos) + dir) + G.gRenderCameraTilePos), (toint(((brlr / 10.0) - 0.4999)) + 1)) == 1:
                        aimpnt = (aimpnt - (dir * avoidwalls))
                        avoidwalls = restrict((avoidwalls - 0.06), 0.2, 2)
                        step = (step + (low(effc) != "fungus roots"))
                    else:
                        aimpnt = (aimpnt + (dir * 0.1))
                avoidwalls = restrict((avoidwalls + 0.03), 0.2, 2)
                lstlayer = brlr
                brlr = (brlr + (brlrdir * 0.01))
                smllst = lrrange[1]
                if (toint(((lstlayer / 10.0) - 0.4999)) + 1) > 1:
                    if afamvlvledit((givegridpos(pos) + G.gRenderCameraTilePos), ((toint(((lstlayer / 10.0) - 0.4999)) + 1) - 1)) == 1:
                        wall = (toint(((lstlayer / 10.0) - 0.4999)) * 10)
                        if wall > 0:
                            wall = (wall - 1)
                        smllst = restrict(smllst, wall, 0)
                bggst = lrrange[2]
                if (toint(((lstlayer / 10.0) - 0.4999)) + 1) < 3:
                    if afamvlvledit((givegridpos(pos) + G.gRenderCameraTilePos), ((toint(((lstlayer / 10.0) - 0.4999)) + 1) + 1)) == 1:
                        wall = ((toint(((restrict(lstlayer, 1, 29) / 10.0) + 0.4999)) * 10) - 1)
                        bggst = restrict(bggst, 0, wall)
                if brlr < smllst:
                    brlr = smllst
                    brlrdir = random(41)
                if brlr > bggst:
                    brlr = bggst
                    brlrdir = (-random(41))
                aimpnt = (((aimpnt + lstaimpnt) + lstaimpnt) / 3.0)
                lstaimpnt = aimpnt
                pos = (pos + movetopoint(P(0, 0), aimpnt, sts.step))
                pstcolor = 0
                case15 = low(effc)
                if case15 == "sprawlroots":
                    rct = (rect(pos, pos) + rect(-2, -5, 2, 5))
                    rct = rotatetoquad(rct, lookatpoint(pos, lstpos))
                    brlrdir = ((brlrdir - 11) + random(21))
                    pstcolor = 1
                elif case15 == "fungus roots":
                    thickness = (((startlifetime - step) / tofloat(startlifetime)) * basethickness)
                    sts.branchpoints.add(D({"pos": pos, "dir": movetopoint(P(0, 0), aimpnt, 1.0), "thickness": thickness, "layer": brlr, "lifeleft": (startlifetime - step), "tired": tiredness}))
                    if eq(step, expectedlife):
                        rnd = random(5)
                        rct = (rect(pos, pos) + rect(-5, -19, 5, 1))
                        if random(2) == 1:
                            rct = vertfliprect(rct)
                        layer(toint(brlr)).copypixels(member("fungusTreeTops"), rct, rect(((rnd - 1) * 10), 1, (rnd * 10), 21), D({"ink": 36, "color": G.colr}))
                        copypixelstoeffectcolor(G.gdLayer, brlr, (rect(pos, pos) + rect(-7, -11, 7, 3)), "softBrush1", member("softBrush1").rect, 0.5)
                    rct = ((rect(pos, pos) + rect(-1, -3, 1, 3)) + rect((-thickness), (-thickness), thickness, thickness))
                    rct = rotatetoquad(rct, lookatpoint(pos, lstpos))
                    brlrdir = ((brlrdir - 11) + random(21))
                    pstcolor = 1
                elif case15 == "ceiling lamp":
                    thickness = (((startlifetime - step) / tofloat(startlifetime)) * basethickness)
                    sts.branchpoints.add(D({"pos": pos, "dir": movetopoint(P(0, 0), aimpnt, 1.0), "thickness": thickness, "layer": brlr, "lifeleft": (startlifetime - step), "tired": tiredness}))
                    if step <= 7:
                        rct = (thickness * 7)
                        rct2 = rect(-8, 0, 9, 17)
                        for circlestep in span(0, 3):
                            rct = (rct - div(rct, 10))
                            stumpradius = div(rct, 2)
                            rnd = stumpradius
                            for circlepnt in span(0, rnd):
                                randangle = random(180)
                                randangle = (randangle * (pi / 180))
                                randanglepos = P((sin(randangle) * 100), (cos(randangle) * 100))
                                randanglepos = (randanglepos * random(stumpradius))
                                randanglepos = div(randanglepos, 100)
                                for insidestep in span(0, 2):
                                    if ((brlr - (insidestep + circlestep)) < 29) & ((brlr - (insidestep + circlestep)) > 0):
                                        layer((toint(brlr) - (insidestep + circlestep))).copypixels(member("blob"), ((rct2 + rect(randanglepos, randanglepos)) + rect(pos, pos)), member("blob").rect, D({"ink": 36, "color": G.colr}))
                    if eq(step, expectedlife):
                        rnd = random(4)
                        headsize = (rect(-79, -9, 80, 10) + rect(pos, pos))
                        headlampsprite = rect((160 * (rnd - 1)), 0, (160 * rnd), 19)
                        rnd = (random(15) + 7)
                        overallrnd = (random(80) - 40)
                        rctl = rotatetoquadfix(headsize, (rnd + overallrnd))
                        rctr = rotatetoquadfix(headsize, (((-1 * rnd) + overallrnd) + random(5)))
                        fruitrnd = random(6)
                        fruitrct = rect(-17, -10, 18, 10)
                        fruitrctr = rotatetoquadfix((fruitrct + rect(rctr[3], rctr[3])), div((rnd + overallrnd), 2))
                        fruitrctl = rotatetoquadfix((fruitrct + rect(rctl[4], rctl[4])), div((rnd + overallrnd), 2))
                        fruitspriterct = rect((35 * (fruitrnd - 1)), 0, (35 * fruitrnd), 20)
                        if (toint(brlr) - 1) < 0:
                            brlr = (brlr + 1)
                        layer((toint(brlr) - 1)).copypixels(member("HeadLampFruitGraf"), fruitrctr, fruitspriterct, D({"ink": 36, "color": G.lampColr}))
                        copypixelstorooteffectcolor(G.lampLayer, (brlr - 1), fruitrctr, "HeadLampFruitGraf", fruitspriterct, 0.5, 1)
                        fruitrnd = random(6)
                        fruitspriterct = rect((35 * (fruitrnd - 1)), 0, (35 * fruitrnd), 20)
                        layer((toint(brlr) - 1)).copypixels(member("HeadLampFruitGraf"), (fruitrctl - rect(0, 0, 0, 3)), fruitspriterct, D({"ink": 36, "color": G.lampColr}))
                        copypixelstorooteffectcolor(G.lampLayer, (brlr - 1), (fruitrctl - rect(0, 0, 0, 3)), "HeadLampFruitGraf", fruitspriterct, 0.5, 1)
                        layer(toint(brlr)).copypixels(member("HeadLampGrafR"), rctr, headlampsprite, D({"ink": 36, "color": G.colr}))
                        layer(toint(brlr)).copypixels(member("HeadLampGrafL"), rctl, headlampsprite, D({"ink": 36, "color": G.colr}))
                        copypixelstoeffectcolor(G.gdLayer, brlr, rctr, "HeadLampGrafR", headlampsprite, 0.5, -1)
                        copypixelstoeffectcolor(G.gdLayer, brlr, rctl, "HeadLampGrafL", headlampsprite, 0.5, -1)
                        copypixelstoeffectcolor(G.gdLayer, brlr, rctr, "HeadLampGrad", member("HeadLampGrad").rect, 0.5, 1)
                        copypixelstoeffectcolor(G.gdLayer, brlr, rctl, "HeadLampGrad", member("HeadLampGrad").rect, 0.5, 1)
                    rct = ((rect(pos, pos) + rect(-1, -3, 1, 3)) + rect((-thickness), (-thickness), thickness, thickness))
                    rct = rotatetoquad(rct, lookatpoint(pos, lstpos))
                    brlrdir = ((brlrdir - 11) + random(21))
                    pstcolor = 1
                layer(toint(brlr)).copypixels(member("blob"), rct, member("blob").rect, D({"ink": 36, "color": G.colr}))
                layer(toint(lstlayer)).copypixels(member("blob"), rct, member("blob").rect, D({"ink": 36, "color": G.colr}))
                if tb(pstcolor):
                    blnd = (((1.0 - ((expectedlife - step) / tofloat(expectedlife))) * 25) + random(((1.0 - ((expectedlife - step) / tofloat(expectedlife))) * 75)))
                    if low(effc) == "fungus roots":
                        blnd = ((1.0 - ((expectedlife - step) / tofloat(expectedlife))) * 100)
                    member("softbrush2").copypixels(PXL, member("softbrush2").rect, rect(0, 0, 1, 1), D({"color": color(255, 255, 255)}))
                    member("softbrush2").copypixels(member("softbrush1"), member("softbrush2").rect, member("softbrush1").rect, D({"blend": blnd}))
                    copypixelstoeffectcolor(G.gdLayer, brlr, rotatetoquad((rect(pos, pos) + rect(-17, -25, 17, 25)), lookatpoint(pos, lstpos)), "softBrush2", member("softBrush1").rect, 0.5)
                tmp_step = toint(step) + 1


def joar_applyhugeflower(q=None, c=None, eftc=None):
    q2 = None
    c2 = None
    d = None
    lr = None
    mdpnt = None
    headpos = None
    pnt = None
    startquadtodraw = None
    quadstodraw = None
    h = None
    tlpos = None
    qdd = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    case1 = low(G.lrSup)
    if case1 == "all":
        d = (random(30) - 1)
    elif case1 == "1":
        d = (random(10) - 1)
    elif case1 == "2":
        d = ((random(10) - 1) + 10)
    elif case1 == "3":
        d = ((random(10) - 1) + 20)
    elif case1 == "1:st and 2:nd":
        d = (random(20) - 1)
    elif case1 == "2:nd and 3:rd":
        d = ((random(20) - 1) + 10)
    else:
        d = (random(30) - 1)
    lr = ((1 + (d > 9)) + (d > 19))
    if not kind(q2, c2, lr):
        mdpnt = givemiddleoftile(P(q, c))
        headpos = (mdpnt + P((-11 + random(21)), (-11 + random(21))))
        pnt = P(headpos.loch, headpos.locv)
        startquadtodraw = L([])
        quadstodraw = L([])
        startquadtodraw.add(rect((pnt.loch - 3), (pnt.locv - 3), (pnt.loch + 3), (mdpnt.locv + 3)))
        if not tb(G.skyRootsFix):
            layer(d).copypixels(member("flowerhead"), rect((pnt.loch - 3), (pnt.locv - 3), (pnt.loch + 3), (mdpnt.locv + 3)), member("flowerhead").rect, D({"color": G.colr, "ink": 36}))
        h = pnt.locv
        while h < 30000:
            h = (h + 1)
            pnt.loch = ((pnt.loch - 2) + random(3))
            if tb(G.skyRootsFix):
                quadstodraw.add(rect((pnt.loch - 1), h, (pnt.loch + 2), (h + 2)))
            else:
                layer(d).copypixels(PXL, rect((pnt.loch - 1), h, (pnt.loch + 2), (h + 2)), PXL.rect, D({"color": G.colr}))
            tlpos = (givegridpos(P(pnt.loch, h)) + G.gRenderCameraTilePos)
            if tb(G.skyRootsFix) & (not withinboundsoflevel(tlpos)):
                return
            if not tlpos.inside(rect(1, 1, (G.gLOprops.size.loch + 1), (G.gLOprops.size.locv + 1))):
                break
            elif solidafamv(tlpos, lr) == 1:
                break
        if tb(G.skyRootsFix):
            for tmp_qdd in list(quadstodraw):
                qdd = tmp_qdd
                layer(d).copypixels(PXL, qdd, PXL.rect, D({"color": G.colr}))
            layer(d).copypixels(member("flowerhead"), startquadtodraw[1], member("flowerhead").rect, D({"color": G.colr, "ink": 36}))
        copypixelstoeffectcolor(G.gdLayer, d, rect((headpos.loch - 37), (headpos.locv - 37), (headpos.loch + 37), (h + 10)), "hugeFlowerMaskMask", member("hugeFlowerMask").rect, 0.8)


def joar_applyarmgrower(q=None, c=None, eftc=None):
    q2 = None
    c2 = None
    d = None
    lr = None
    mdpnt = None
    headpos = None
    pnt = None
    lastdir = None
    points = None
    quadstodraw = None
    dir = None
    lastpnt = None
    rct = None
    qd = None
    var = None
    tlpos = None
    qdd = None
    p = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    case2 = low(G.lrSup)
    if case2 == "all":
        d = random(29)
    elif case2 == "1":
        d = random(9)
    elif case2 == "2":
        d = ((random(10) - 1) + 10)
    elif case2 == "3":
        d = ((random(10) - 1) + 20)
    elif case2 == "1:st and 2:nd":
        d = random(19)
    elif case2 == "2:nd and 3:rd":
        d = ((random(20) - 1) + 10)
    else:
        d = random(29)
    lr = ((1 + (d > 9)) + (d > 19))
    if not kind(q2, c2, lr):
        mdpnt = givemiddleoftile(P(q, c))
        headpos = (mdpnt + P((-11 + random(21)), (-11 + random(21))))
        pnt = P(headpos.loch, headpos.locv)
        lastdir = (79 + random(201))
        points = L([pnt])
        quadstodraw = L([])
        while pnt.locv < 30000:
            dir = (149 + random(61))
            dir = lerp(lastdir, dir, 0.75)
            lastpnt = pnt
            pnt = (pnt + (degtovec(dir) * 30.0))
            lastdir = dir
            rct = ((lastpnt + pnt) / 2.0)
            rct = rect(rct, rct)
            rct = (rct + rect(-10, -25, 10, 25))
            qd = rotatetoquad(rct, lookatpoint(lastpnt, pnt))
            if random(2) == 1:
                qd = flipquadh(qd)
            points.add(pnt)
            var = random(13)
            if tb(G.skyRootsFix):
                quadstodraw.add(L([qd, rect(((var - 1) * 20), 1, (var * 20), 51)]))
            else:
                layer(d).copypixels(member("ArmGrowerGraf"), qd, rect(((var - 1) * 20), 1, (var * 20), 51), D({"color": G.colr, "ink": 36}))
            tlpos = (givegridpos(pnt) + G.gRenderCameraTilePos)
            if tb(G.skyRootsFix) & (not withinboundsoflevel(tlpos)):
                return
            if not tlpos.inside(rect(1, 1, (G.gLOprops.size.loch + 1), (G.gLOprops.size.locv + 1))):
                break
            elif solidafamv(tlpos, lr) == 1:
                break
        if tb(G.skyRootsFix):
            for tmp_qdd in list(quadstodraw):
                qdd = tmp_qdd
                layer(d).copypixels(member("ArmGrowerGraf"), qdd[1], qdd[2], D({"color": G.colr, "ink": 36}))
        if points.count > 2:
            for p in span(1, (points.count - 1)):
                rct = ((points[p] + points[(p + 1)]) / 2.0)
                rct = rect(rct, rct)
                rct = (rct + rect(-12, -36, 12, 36))
                qd = rotatetoquad(rct, lookatpoint(points[p], points[(p + 1)]))
                copypixelstoeffectcolor(G.gdLayer, d, qd, "softBrush1", member("softBrush1").rect, 0.5, power((((points.count - tofloat(p)) + 1) / tofloat(points.count)), 1.5))


def joar_applythorngrower(q=None, c=None, eftc=None):
    q2 = None
    c2 = None
    d = None
    lr = None
    mdpnt = None
    headpos = None
    pnt = None
    lastdir = None
    blnd = None
    blnd2 = None
    wdth = None
    searchbase = None
    quadstodraw = None
    dir = None
    lastpnt = None
    movedir = None
    tst = None
    tstpnt = None
    rct = None
    qd = None
    var = None
    tlpos = None
    qdd = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    case3 = low(G.lrSup)
    if case3 == "all":
        d = random(29)
    elif case3 == "1":
        d = random(9)
    elif case3 == "2":
        d = ((random(10) - 1) + 10)
    elif case3 == "3":
        d = ((random(10) - 1) + 20)
    elif case3 == "1:st and 2:nd":
        d = random(19)
    elif case3 == "2:nd and 3:rd":
        d = ((random(20) - 1) + 10)
    else:
        d = random(29)
    lr = ((1 + (d > 9)) + (d > 19))
    if not kind(q2, c2, lr):
        mdpnt = givemiddleoftile(P(q, c))
        headpos = (mdpnt + P((-11 + random(21)), (-11 + random(21))))
        pnt = P(headpos.loch, headpos.locv)
        lastdir = (119 + random(121))
        blnd = 1
        blnd2 = 1
        wdth = 0.5
        searchbase = 50
        quadstodraw = L([])
        while pnt.locv < 30000:
            dir = (119 + random(121))
            dir = lerp(lastdir, dir, 0.35)
            lastpnt = pnt
            pnt = (pnt + (degtovec(dir) * 30.0))
            if searchbase > 0:
                movedir = P(0, 0)
                for tmp_tst in list(L([P(-1, 0), P(1, 0), P(1, 1), P(0, 1), P(-1, 1)])):
                    tst = tmp_tst
                    tstpnt = ((givegridpos(lastpnt) + G.gRenderCameraTilePos) + tst)
                    if (((tstpnt.loch > 0) & (tstpnt.loch < (G.gLOprops.size.loch - 1))) & (tstpnt.locv > 0)) & (tstpnt.locv < (G.gLOprops.size.locv - 1)):
                        movedir = (movedir + (tst * amount(tstpnt.loch, tstpnt.locv)))
                pnt = (pnt + ((movedir / 100.0) * searchbase))
                searchbase = (searchbase - 1.5)
                pnt = (lastpnt + movetopoint(lastpnt, pnt, 30.0))
            lastdir = dir
            rct = ((lastpnt + pnt) / 2.0)
            rct = rect(rct, rct)
            rct = (rct + rect((-10 * wdth), -25, (10 * wdth), 25))
            qd = rotatetoquad(rct, lookatpoint(lastpnt, pnt))
            if random(2) == 1:
                qd = flipquadh(qd)
            wdth = (wdth + ((random(1000) / 1000.0) / 5.0))
            if wdth > 1:
                wdth = 1
            var = random(13)
            if tb(G.skyRootsFix):
                quadstodraw.add(L([qd, rect(((var - 1) * 20), 1, (var * 20), 51), blnd]))
            else:
                layer(d).copypixels(member("thornBushGraf"), qd, rect(((var - 1) * 20), 1, (var * 20), 51), D({"color": G.colr, "ink": 36}))
                copypixelstoeffectcolor(G.gdLayer, d, qd, "thornBushGrad", rect(((var - 1) * 20), 1, (var * 20), 51), 0.5, blnd)
            blnd = (blnd * 0.85)
            if blnd2 > 0:
                rct = ((lastpnt + pnt) / 2.0)
                rct = rect(rct, rct)
                rct = (rct + rect(-12, -36, 12, 36))
                qd = rotatetoquad(rct, lookatpoint(lastpnt, pnt))
                copypixelstoeffectcolor(G.gdLayer, d, qd, "softBrush1", member("softBrush1").rect, 0.5, blnd2)
                blnd2 = (blnd2 - 0.15)
            tlpos = (givegridpos(pnt) + G.gRenderCameraTilePos)
            if tb(G.skyRootsFix) & (not withinboundsoflevel(tlpos)):
                return
            if not tlpos.inside(rect(1, 1, (G.gLOprops.size.loch + 1), (G.gLOprops.size.locv + 1))):
                break
            elif solidafamv(tlpos, lr) == 1:
                break
        if tb(G.skyRootsFix):
            for tmp_qdd in list(quadstodraw):
                qdd = tmp_qdd
                layer(d).copypixels(member("thornBushGraf"), qdd[1], qdd[2], D({"color": G.colr, "ink": 36}))
                copypixelstoeffectcolor(G.gdLayer, d, qdd[1], "thornBushGrad", qdd[2], 0.5, qdd[3])


def joar_applygarbagespiral(q=None, c=None, eftc=None):
    q2 = None
    c2 = None
    frontwall = None
    backwall = None
    d = None
    lr = None
    mdpnt = None
    headpos = None
    pnt = None
    dir = None
    diradd = None
    grav = None
    spiralwait = None
    spiral = None
    searchbase = None
    losespiraltime = None
    spiralfac = None
    dpthspeed = None
    conpoints = None
    points = None
    cntr = None
    lastpnt = None
    movedir = None
    dst = None
    tst = None
    tstpnt = None
    tlpos = None
    a = None
    blnd = None
    used = None
    qd = None
    b = None
    perp = None
    lastused = None
    rct = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    frontwall = 1
    backwall = 29
    case4 = low(G.lrSup)
    if case4 == "all":
        d = random(29)
        if d <= 5:
            backwall = 5
        elif d >= 6:
            frontwall = 6
    elif case4 == "1":
        d = random(9)
        if d <= 5:
            backwall = 5
        elif d >= 6:
            frontwall = 6
    elif case4 == "2":
        d = ((random(10) - 1) + 10)
    elif case4 == "3":
        d = ((random(10) - 1) + 20)
    elif case4 == "1:st and 2:nd":
        d = random(19)
        if d <= 5:
            backwall = 5
        elif d >= 6:
            frontwall = 6
    elif case4 == "2:nd and 3:rd":
        d = ((random(20) - 1) + 10)
    else:
        d = random(29)
        if d <= 5:
            backwall = 5
        elif d >= 6:
            frontwall = 6
    lr = ((1 + (d > 9)) + (d > 19))
    if not kind(q2, c2, lr):
        mdpnt = givemiddleoftile(P(q, c))
        headpos = (mdpnt + P((-11 + random(21)), (-11 + random(21))))
        pnt = P(headpos.loch, headpos.locv)
        dir = random(360)
        diradd = (40 + random(20))
        if random(2) == 1:
            diradd = (-diradd)
        grav = -0.7
        spiralwait = (15 + random(15))
        spiral = 1.0
        searchbase = -8
        losespiraltime = (60 + random(300))
        spiralfac = lerp(0.95, 0.91, ((amount(q2, c2) / 100.0) * (random(1000) / 1000.0)))
        dpthspeed = (lerp(-1.0, 1.0, (random(1000) / 1000.0)) / 20.0)
        conpoints = L([L([pnt, d, 0])])
        points = L([L([pnt, d, 1])])
        cntr = 0
        while pnt.locv < 30000:
            cntr = (cntr + 1)
            dir = (dir + diradd)
            diradd = (diradd * spiralfac)
            spiralfac = (spiralfac + 0.0013)
            if spiralfac > 0.993:
                spiralfac = 0.993
            lastpnt = pnt
            pnt = (pnt + ((degtovec(dir) * 3.0) * power(spiral, 0.5)))
            spiralwait = (spiralwait - 1)
            if spiralwait < 0:
                movedir = P(0, 0)
                for dst in span(1, 7):
                    for tmp_tst in list(L([P(-1, 0), P(1, 0), P(1, 1), P(0, 1), P(-1, 1)])):
                        tst = tmp_tst
                        tstpnt = ((givegridpos(lastpnt) + G.gRenderCameraTilePos) + (tst * dst))
                        if (((tstpnt.loch > 0) & (tstpnt.loch < (G.gLOprops.size.loch - 1))) & (tstpnt.locv > 0)) & (tstpnt.locv < (G.gLOprops.size.locv - 1)):
                            movedir = (movedir + (tst * amount(tstpnt.loch, tstpnt.locv)))
                pnt = (pnt + (((movedir / 4600.0) * searchbase) * (1.0 - power(spiral, 0.5))))
                searchbase = (searchbase + 0.15)
                if searchbase > 12:
                    searchbase = 12
                pnt.locv = (pnt.locv + (grav * (1.0 - power(spiral, 0.5))))
                grav = (grav + (0.2 * (1.0 - power(spiral, 0.5))))
                spiral = (spiral - (1.0 / tofloat(losespiraltime)))
                if spiral < 0:
                    spiral = 0
                    d = (d + dpthspeed)
                    if d < frontwall:
                        d = frontwall
                    elif d > backwall:
                        d = backwall
            if random(1000) < (power(spiral, 4.0) * 1000):
                conpoints.add(L([pnt, d, cntr]))
            pnt = (lastpnt + movetopoint(lastpnt, pnt, 3.0))
            points.add(L([pnt, d, spiral]))
            tlpos = (givegridpos(pnt) + G.gRenderCameraTilePos)
            if tb(G.skyRootsFix) & (not withinboundsoflevel(tlpos)):
                return
            if not tlpos.inside(rect(1, 1, (G.gLOprops.size.loch + 1), (G.gLOprops.size.locv + 1))):
                break
            elif solidafamv(tlpos, lr) == 1:
                break
        for cntr in span(1, conpoints.count):
            a = conpoints[random(conpoints.count)][1]
            blnd = (1.0 - power(restrict((tofloat(conpoints[cntr][3]) / points.count), 0, 1), 1.3))
            used = restrict(toint(conpoints[cntr][2]), frontwall, backwall)
            if random(10) == 1:
                qd = rect(a.loch, a.locv, (a.loch + 1), (a.locv + random(random(100))))
                layer(points[1][2]).copypixels(PXL, qd, rect(0, 0, 1, 1), D({"color": G.colr, "ink": 36}))
                copypixelstoeffectcolor(G.gdLayer, used, qd, "pxl", rect(0, 0, 1, 1), 0.5, blnd)
            else:
                b = conpoints[random(conpoints.count)][1]
                dir = movetopoint(a, b, 1.0)
                perp = (givedirfor90degrtoline((-dir), dir) * 0.5)
                qd = L([(a - perp), (a + perp), (b + perp), (b - perp)])
                layer(points[1][2]).copypixels(PXL, qd, rect(0, 0, 1, 1), D({"color": G.colr, "ink": 36}))
                copypixelstoeffectcolor(G.gdLayer, used, qd, "pxl", rect(0, 0, 1, 1), 0.5, blnd)
        lastpnt = points[1][1]
        lastused = points[1][2]
        for q in span(1, points.count):
            pnt = points[q][1]
            rct = ((lastpnt + pnt) / 2.0)
            rct = rect(rct, rct)
            rct = (rct + rect(-1, -2, 1, 2))
            qd = rotatetoquad(rct, lookatpoint(lastpnt, pnt))
            used = restrict(toint(points[q][2]), frontwall, backwall)
            blnd = (1.0 - power(restrict((tofloat(q) / points.count), 0, 1), 1.3))
            blnd = lerp(blnd, 0.5, points[q][3])
            layer(used).copypixels(PXL, qd, rect(0, 0, 1, 1), D({"color": G.colr, "ink": 36}))
            copypixelstoeffectcolor(G.gdLayer, used, qd, "pxl", rect(0, 0, 1, 1), 0.5, blnd)
            if not eq(lastused, used):
                layer(lastused).copypixels(PXL, qd, rect(0, 0, 1, 1), D({"color": G.colr, "ink": 36}))
                copypixelstoeffectcolor(G.gdLayer, lastused, qd, "pxl", rect(0, 0, 1, 1), 0.5, blnd)
            lastused = used
            lastpnt = pnt


def joar_applyroller(q=None, c=None, eftc=None):
    q2 = None
    c2 = None
    frontwall = None
    backwall = None
    d = None
    lr = None
    mdpnt = None
    headpos = None
    pnt = None
    dir = None
    diradd = None
    dspeed = None
    lastused = None
    grav = None
    points = None
    seedchance = None
    quadstodraw = None
    lastpnt = None
    rct = None
    qd = None
    used = None
    a = None
    seedpos = None
    seedlr = None
    quadtryadd = None
    tlpos = None
    qdd = None
    p = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    frontwall = 1
    backwall = 29
    case5 = low(G.lrSup)
    if case5 == "all":
        d = random(29)
        if d <= 5:
            backwall = 5
        elif d >= 6:
            frontwall = 6
    elif case5 == "1":
        d = random(9)
        if d <= 5:
            backwall = 5
        elif d >= 6:
            frontwall = 6
    elif case5 == "2":
        d = ((random(10) - 1) + 10)
    elif case5 == "3":
        d = ((random(10) - 1) + 20)
    elif case5 == "1:st and 2:nd":
        d = random(19)
        if d <= 5:
            backwall = 5
        elif d >= 6:
            frontwall = 6
    elif case5 == "2:nd and 3:rd":
        d = ((random(20) - 1) + 10)
    else:
        d = random(29)
        if d <= 5:
            backwall = 5
        elif d >= 6:
            frontwall = 6
    lr = ((1 + (d > 9)) + (d > 19))
    if not kind(q2, c2, lr):
        mdpnt = givemiddleoftile(P(q, c))
        headpos = (mdpnt + P((-11 + random(21)), (-11 + random(21))))
        pnt = P(headpos.loch, headpos.locv)
        dir = random(360)
        diradd = ((10 + random(30)) * 0.3)
        if random(2) == 1:
            diradd = (-diradd)
        dspeed = ((-11 + random(21)) / 100.0)
        lastused = d
        grav = 0.7
        points = L([L([pnt, d])])
        seedchance = 1.0
        quadstodraw = L([])
        while pnt.locv < 30000:
            dir = (((dir - 11) + random(21)) + diradd)
            dspeed = restrict((dspeed + ((-11 + random(21)) / 1000.0)), -0.1, 0.1)
            d = (d + dspeed)
            if d < frontwall:
                d = frontwall
                dspeed = (random(10) / 100.0)
            elif d > backwall:
                d = backwall
                dspeed = ((-random(10)) / 100.0)
            lastpnt = pnt
            pnt = (pnt + (degtovec(dir) * 5.0))
            pnt.locv = (pnt.locv + grav)
            grav = (grav + 0.001)
            rct = ((lastpnt + pnt) / 2.0)
            rct = rect(rct, rct)
            rct = (rct + rect(-1.5, -3.5, 1.5, 3.5))
            qd = rotatetoquad(rct, lookatpoint(lastpnt, pnt))
            used = restrict(toint(d), frontwall, backwall)
            if seedchance > 0:
                for a in span(1, 8):
                    if random(1000) < (power(seedchance, 1.5) * 1000):
                        seedpos = ((pnt + movetopoint(pnt, lastpnt, (tofloat((diag(pnt, lastpnt) * random(1000))) / 1000.0))) + (degtovec(random(360)) * random(3)))
                        seedlr = restrict(((used - 2) + random(3)), frontwall, backwall)
                        if tb(G.skyRootsFix):
                            quadtryadd = L([0, seedlr, rect(seedpos, seedpos), -1])
                            if random(3) > 1:
                                seedlr = restrict((seedlr - 1), frontwall, backwall)
                                quadtryadd[4] = seedlr
                            quadstodraw.add(quadtryadd)
                        else:
                            layer(seedlr).copypixels(member("rustDot"), (rect(seedpos, seedpos) + rect(-2, -2, 2, 2)), member("rustDot").rect, D({"color": G.colr, "ink": 36}))
                            copypixelstoeffectcolor(G.gdLayer, seedlr, (rect(seedpos, seedpos) + rect(-2, -2, 2, 2)), "rustDot", member("rustDot").rect, 0.8, 1)
                            if random(3) > 1:
                                seedlr = restrict((seedlr - 1), frontwall, backwall)
                                layer(seedlr).copypixels(PXL, (rect(seedpos, seedpos) + rect(-1, -1, 1, 1)), PXL.rect, D({"color": G.colr}))
                                copypixelstoeffectcolor(G.gdLayer, seedlr, (rect(seedpos, seedpos) + rect(-1, -1, 1, 1)), "pxl", PXL.rect, 0.8, 1)
                            else:
                                layer(seedlr).copypixels(PXL, (rect(seedpos, seedpos) + rect(-1, -1, 1, 1)), PXL.rect, D({"color": color(255, 0, 0)}))
            seedchance = (seedchance - (tofloat(random(100)) / 2200.0))
            points.add(L([pnt, used]))
            if tb(G.skyRootsFix):
                quadstodraw.add(L([1, used, qd]))
            else:
                layer(used).copypixels(PXL, qd, rect(0, 0, 1, 1), D({"color": G.colr}))
            if not eq(lastused, used):
                if tb(G.skyRootsFix):
                    quadstodraw.add(L([1, lastused, qd]))
                else:
                    layer(lastused).copypixels(PXL, qd, rect(0, 0, 1, 1), D({"color": G.colr}))
            lastused = used
            tlpos = (givegridpos(pnt) + G.gRenderCameraTilePos)
            if tb(G.skyRootsFix) & (not withinboundsoflevel(tlpos)):
                return
            if not tlpos.inside(rect(1, 1, (G.gLOprops.size.loch + 1), (G.gLOprops.size.locv + 1))):
                break
            elif solidafamv(tlpos, ((1 + (used > 9)) + (used > 19))) == 1:
                break
        if tb(G.skyRootsFix):
            for tmp_qdd in list(quadstodraw):
                qdd = tmp_qdd
                if tb(qdd[1]):
                    layer(qdd[2]).copypixels(PXL, qdd[3], rect(0, 0, 1, 1), D({"color": G.colr}))
                else:
                    layer(qdd[2]).copypixels(member("rustDot"), (qdd[3] + rect(-2, -2, 2, 2)), member("rustDot").rect, D({"color": G.colr, "ink": 36}))
                    copypixelstoeffectcolor(G.gdLayer, qdd[2], (qdd[3] + rect(-2, -2, 2, 2)), "rustDot", member("rustDot").rect, 0.8, 1)
                    if qdd[4] >= 0:
                        layer(qdd[4]).copypixels(PXL, (qdd[3] + rect(-1, -1, 1, 1)), PXL.rect, D({"color": G.colr}))
                        copypixelstoeffectcolor(G.gdLayer, qdd[4], (qdd[3] + rect(-1, -1, 1, 1)), "pxl", PXL.rect, 0.8, 1)
                    else:
                        layer(qdd[2]).copypixels(PXL, (qdd[3] + rect(-1, -1, 1, 1)), PXL.rect, D({"color": color(255, 0, 0)}))
        if points.count > 2:
            for p in span(1, (points.count - 1)):
                rct = ((points[p][1] + points[(p + 1)][1]) / 2.0)
                rct = rect(rct, rct)
                rct = (rct + rect(-1.5, -3.5, 1.5, 3.5))
                qd = rotatetoquad(rct, lookatpoint(points[p][1], points[(p + 1)][1]))
                copypixelstoeffectcolor(G.gdLayer, points[p][2], qd, "pxl", rect(0, 0, 1, 1), 0.8, power((((points.count - tofloat(p)) + 1) / tofloat(points.count)), 1.5))


def joar_applyhangroots(q=None, c=None, eftc=None):
    q2 = None
    c2 = None
    d = None
    lr = None
    mdpnt = None
    headpos = None
    pnt = None
    lftborder = None
    rgthborder = None
    quadstodraw = None
    lstpos = None
    dir = None
    crossdir = None
    qd = None
    qdd = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    case6 = low(G.lrSup)
    if case6 == "all":
        d = (random(30) - 1)
    elif case6 == "1":
        d = (random(10) - 1)
    elif case6 == "2":
        d = ((random(10) - 1) + 10)
    elif case6 == "3":
        d = ((random(10) - 1) + 20)
    elif case6 == "1:st and 2:nd":
        d = (random(20) - 1)
    elif case6 == "2:nd and 3:rd":
        d = ((random(20) - 1) + 10)
    else:
        d = (random(30) - 1)
    lr = ((1 + (d > 9)) + (d > 19))
    if not kind(q2, c2, lr):
        mdpnt = givemiddleoftile(P(q, c))
        headpos = (mdpnt + P((-11 + random(21)), (-11 + random(21))))
        pnt = P(headpos.loch, headpos.locv)
        lftborder = (mdpnt.loch - 10)
        rgthborder = (mdpnt.loch + 10)
        quadstodraw = L([])
        while (pnt.locv + (G.gRenderCameraTilePos.locv * 20)) > -100:
            lstpos = pnt
            pnt = (pnt + (degtovec((-45 + random(90))) * (2 + random(6))))
            pnt.loch = restrict(pnt.loch, lftborder, rgthborder)
            dir = movetopoint(pnt, lstpos, 1.0)
            crossdir = givedirfor90degrtoline((-dir), dir)
            qd = L([(pnt - crossdir), (pnt + crossdir), (lstpos + crossdir), (lstpos - crossdir)])
            if tb(G.skyRootsFix):
                quadstodraw.add(qd)
            else:
                layer(d).copypixels(PXL, qd, PXL.rect, D({"color": color(255, 0, 0)}))
            if solidafamv((givegridpos(lstpos) + G.gRenderCameraTilePos), lr) == 1:
                break
            if tb(G.skyRootsFix) & (not withinboundsoflevel((givegridpos(lstpos) + G.gRenderCameraTilePos))):
                return
        if tb(G.skyRootsFix):
            for tmp_qdd in list(quadstodraw):
                qdd = tmp_qdd
                layer(d).copypixels(PXL, qdd, PXL.rect, D({"color": color(255, 0, 0)}))


def joar_applythickroots(q=None, c=None, eftc=None):
    q2 = None
    c2 = None
    frontwall = None
    backwall = None
    d = None
    mdpnt = None
    headpos = None
    pnt = None
    health = None
    points = None
    dir = None
    floatdpth = None
    thickness = None
    lstpos = None
    lstgridpos = None
    gridpos = None
    tlt = None
    lastrad = None
    lastperp = None
    f = None
    perp = None
    rad = None
    qd = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    frontwall = 0
    backwall = 29
    case7 = low(G.lrSup)
    if case7 == "all":
        d = (random(30) - 1)
    elif case7 == "1":
        d = (random(10) - 1)
        backwall = 9
    elif case7 == "2":
        d = ((random(10) - 1) + 10)
        frontwall = 10
        backwall = 19
    elif case7 == "3":
        d = ((random(10) - 1) + 20)
        frontwall = 20
    elif case7 == "1:st and 2:nd":
        d = (random(20) - 1)
        backwall = 19
    elif case7 == "2:nd and 3:rd":
        d = ((random(20) - 1) + 10)
        frontwall = 10
    else:
        d = (random(30) - 1)
    if d > 5:
        frontwall = 8
        d = restrict(d, frontwall, 29)
    else:
        backwall = 5
    if not kind(q2, c2, ((1 + (d > 9)) + (d > 19))):
        mdpnt = givemiddleoftile(P(q, c))
        headpos = (mdpnt + P((-11 + random(21)), (-11 + random(21))))
        pnt = P(headpos.loch, headpos.locv)
        health = 6
        points = L([L([pnt, d, health])])
        dir = 0
        floatdpth = d
        thickness = ((amount(q2, c2) / 100.0) * power((random(10000) / 10000.0), 0.3))
        while (pnt.locv + (G.gRenderCameraTilePos.locv * 20)) > -100:
            floatdpth = (floatdpth + lerp(-0.3, 0.3, (random(1000) / 1000.0)))
            if floatdpth < frontwall:
                floatdpth = frontwall
            elif floatdpth > backwall:
                floatdpth = backwall
            d = restrict(toint(floatdpth), frontwall, backwall)
            lstpos = pnt
            dir = lerp(dir, (-45 + random(90)), 0.5)
            pnt = (pnt + (degtovec(dir) * (2 + random(6))))
            lstgridpos = (givegridpos(lstpos) + G.gRenderCameraTilePos)
            gridpos = (givegridpos(pnt) + G.gRenderCameraTilePos)
            tlt = 0
            for q in span(-1, 1):
                if (((((((bool(q) & ((gridpos.loch + q) > 0)) & ((gridpos.loch + q) < G.gEEprops.effects[G.r].mtrx.count)) & ((gridpos.locv - 1) > 0)) & ((gridpos.locv - 1) < G.gEEprops.effects[G.r].mtrx[1].count)) & ((lstgridpos.loch + q) > 0)) & ((lstgridpos.loch + q) < G.gEEprops.effects[G.r].mtrx.count)) & ((lstgridpos.locv - 1) > 0)) & ((lstgridpos.locv - 1) < G.gEEprops.effects[G.r].mtrx[1].count):
                    tlt = (tlt + (amount((lstgridpos.loch + q), (lstgridpos.locv - 1)) * q))
            pnt.loch = (pnt.loch + ((tlt / 100.0) * 2.0))
            gridpos = (givegridpos(pnt) + G.gRenderCameraTilePos)
            if not eq(lstgridpos.loch, gridpos.loch):
                if (((((((gridpos.loch > 0) & (gridpos.loch < G.gEEprops.effects[G.r].mtrx.count)) & (gridpos.locv > 0)) & (gridpos.locv < G.gEEprops.effects[G.r].mtrx[1].count)) & (lstgridpos.loch > 0)) & (lstgridpos.loch < G.gEEprops.effects[G.r].mtrx.count)) & (lstgridpos.locv > 0)) & (lstgridpos.locv < G.gEEprops.effects[G.r].mtrx[1].count):
                    if (not amount(gridpos.loch, gridpos.locv)) & (amount(lstgridpos.loch, lstgridpos.locv) > 0):
                        pnt.loch = restrict(pnt.loch, (givemiddleoftile(givegridpos(lstpos)).loch - 9), (givemiddleoftile(givegridpos(lstpos)).loch + 9))
            points.add(L([pnt, d, health]))
            if solidafamv(lstgridpos, ((1 + (d > 9)) + (d > 19))) == 1:
                health = (health - 1)
                if health < 1:
                    break
            else:
                health = restrict((health + 1), 0, 6)
            if tb(G.skyRootsFix) & (not withinboundsoflevel(lstgridpos)):
                return
        lstpos = (points[1][1] + P(0, 1))
        lastrad = 0
        lastperp = P(0, 0)
        for q in span(1, points.count):
            f = (tofloat(q) / tofloat(points.count))
            pnt = points[q][1]
            d = points[q][2]
            dir = movetopoint(pnt, lstpos, 1.0)
            perp = givedirfor90degrtoline((-dir), dir)
            rad = (0.6 + ((((f * 8.0) * (tofloat(points[q][3]) / 6.0)) * lerp(0.8, 1.2, (random(1000) / 1000.0))) * lerp(thickness, 0.5, 0.2)))
            for tmp_c in list(L([L([0, 1.0]), L([1, 0.7]), L([2, 0.3])])):
                c = tmp_c
                if ((d - c[1]) >= 0) & (((rad * c[2]) > 0.8) | (not c[1])):
                    qd = L([(pnt - ((perp * rad) * c[2])), (pnt + ((perp * rad) * c[2])), ((lstpos + dir) + ((lastperp * lastrad) * c[2])), ((lstpos + dir) - ((lastperp * lastrad) * c[2]))])
                    layer((d - c[1])).copypixels(PXL, qd, PXL.rect, D({"color": color(0, 255, 0)}))
            lstpos = pnt
            lastperp = perp
            lastrad = rad


def joar_applyshadowplants(q=None, c=None, eftc=None):
    q2 = None
    c2 = None
    frontwall = None
    backwall = None
    d = None
    mdpnt = None
    headpos = None
    pnt = None
    health = None
    points = None
    dir = None
    cycle = None
    cntr = None
    tltfac = None
    lstpos = None
    lstgridpos = None
    gridpos = None
    tlt = None
    fuzzlength = None
    thickness = None
    lastrad = None
    lastperp = None
    f = None
    perp = None
    rad = None
    qd = None
    f2 = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    frontwall = 0
    backwall = 29
    case8 = low(G.lrSup)
    if case8 == "all":
        d = (random(30) - 1)
    elif case8 == "1":
        d = (random(10) - 1)
        backwall = 9
    elif case8 == "2":
        d = ((random(10) - 1) + 10)
        frontwall = 10
        backwall = 19
    elif case8 == "3":
        d = ((random(10) - 1) + 20)
        frontwall = 20
    elif case8 == "1:st and 2:nd":
        d = (random(20) - 1)
        backwall = 19
    elif case8 == "2:nd and 3:rd":
        d = ((random(20) - 1) + 10)
        frontwall = 10
    else:
        d = (random(30) - 1)
    if d > 5:
        frontwall = 8
        d = restrict(d, frontwall, 29)
    else:
        backwall = 5
    if not kind(q2, c2, ((1 + (d > 9)) + (d > 19))):
        mdpnt = givemiddleoftile(P(q, c))
        headpos = (mdpnt + P((-11 + random(21)), (-11 + random(21))))
        pnt = P(headpos.loch, headpos.locv)
        health = 6
        points = L([L([pnt, d, health])])
        dir = 180
        cycle = lerp(6.0, 12.0, (random(10000) / 10000.0))
        cntr = random(50)
        tltfac = 0.0
        while (pnt.locv + (G.gRenderCameraTilePos.locv * 20)) > -100:
            cntr = (cntr + 1)
            lstpos = pnt
            dir = lerp(dir, (135 + random(90)), 0.1)
            dir = (dir + (sin(((div(cntr, cycle) * pi) * 2.0)) * 8))
            cycle = (cycle + 0.1)
            if cycle > 35:
                cycle = 35
            pnt = (pnt + (degtovec(dir) * 3))
            lstgridpos = (givegridpos(lstpos) + G.gRenderCameraTilePos)
            gridpos = (givegridpos(pnt) + G.gRenderCameraTilePos)
            tlt = 0
            for q in span(-1, 1):
                if (((bool(q) & ((lstgridpos.loch + q) > 0)) & ((lstgridpos.loch + q) < G.gEEprops.effects[G.r].mtrx.count)) & ((lstgridpos.locv + 1) > 0)) & ((lstgridpos.locv + 1) < G.gEEprops.effects[G.r].mtrx[1].count):
                    tlt = (tlt + (amount((lstgridpos.loch + q), (lstgridpos.locv + 1)) * q))
            pnt.loch = (pnt.loch + ((tlt / 100.0) * lerp(-2.0, 1.0, power(tltfac, 0.85))))
            gridpos = (givegridpos(pnt) + G.gRenderCameraTilePos)
            tltfac = (tltfac + 0.002)
            if tltfac > 1.0:
                tltfac = 1.0
            points.add(L([pnt, d, health]))
            if solidafamv(lstgridpos, ((1 + (d > 9)) + (d > 19))) == 1:
                health = (health - 1)
                if health < 1:
                    break
            else:
                health = restrict((health + 1), 0, 6)
            if tb(G.skyRootsFix) & (not withinboundsoflevel(lstgridpos)):
                return
        fuzzlength = (20 + random(50))
        thickness = ((amount(q2, c2) / 100.0) * power((random(10000) / 10000.0), 0.3))
        thickness = lerp(thickness, (restrict(tofloat(points.count), 20.0, 180.0) / 180.0), 0.5)
        lstpos = (points[1][1] + P(0, 1))
        lastrad = 0
        lastperp = P(0, 0)
        for q in span(1, points.count):
            f = (tofloat(q) / tofloat(points.count))
            pnt = points[q][1]
            d = points[q][2]
            dir = movetopoint(pnt, lstpos, 1.0)
            perp = givedirfor90degrtoline((-dir), dir)
            f = sin(((f * pi) * 0.5))
            rad = (1.1 + (((f * 7.0) * (tofloat(points[q][3]) / 6.0)) * lerp(thickness, 0.5, 0.2)))
            for tmp_c in list(L([L([0, 1.0]), L([1, 0.7]), L([2, 0.3])])):
                c = tmp_c
                if ((d - c[1]) >= 0) & (((rad * c[2]) > 0.8) | (not c[1])):
                    qd = L([(pnt - ((perp * rad) * c[2])), (pnt + ((perp * rad) * c[2])), ((lstpos + dir) + ((lastperp * lastrad) * c[2])), ((lstpos + dir) - ((lastperp * lastrad) * c[2]))])
                    layer((d - c[1])).copypixels(PXL, qd, PXL.rect, D({"color": color(0, 0, 255)}))
                    if random(30) == 1:
                        joar_sporegrower((pnt + movetopoint(pnt, lstpos, ((diag(pnt, lstpos) * random(10000)) / 10000.0))), (15 + (random(50) * (1.0 - f))), (d - c[1]), color(0, 0, 255))
                    if ((q < fuzzlength) & (random(fuzzlength) > q)) & (random(6) == 1):
                        f2 = (tofloat(q) / tofloat(fuzzlength))
                        joar_sporegrower((pnt + movetopoint(pnt, lstpos, ((diag(pnt, lstpos) * random(10000)) / 10000.0))), (65 + (random(50) * (1.0 - f2))), (d - c[1]), color(0, 0, 255))
            lstpos = pnt
            lastperp = perp
            lastrad = rad


def joar_sporegrower(pos=None, lngth=None, layer_=None, col=None):
    dir = None
    q = None
    othercol = None
    dir = P(0, -1)
    for q in span(1, lngth):
        othercol = member(cat("layer", layer_)).getpixel((pos.loch - 1), (pos.locv - 1))
        if (not eq(othercol, col)) & (not eq(othercol, color(255, 255, 255))):
            break
        else:
            member(cat("layer", layer_)).setpixel((pos.loch - 1), (pos.locv - 1), col)
            pos = (pos + dir)
            if (dir.locv == -1) & (random(2) == 1):
                if random(2) == 1:
                    dir = P(-1, 0)
                else:
                    dir = P(1, 0)
            else:
                dir = P(0, -1)


def joar_applydaddycorruption(q=None, c=None, amount_=None):
    q2 = None
    c2 = None
    mdpnt = None
    extraholechance = None
    dmin = None
    dmax = None
    dmax2 = None
    a = None
    dp = None
    lr = None
    rad = None
    startpos = None
    solid_ = None
    dr = None
    d = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    mdpnt = givemiddleoftile(P(q, c))
    extraholechance = 1
    case9 = low(G.lrSup)
    if case9 == "all":
        dmin = 0
        dmax = 29
        dmax2 = 26
    elif case9 == "1":
        dmin = 0
        dmax = 6
        dmax2 = 6
    elif case9 == "2":
        dmin = 10
        dmax = 16
        dmax2 = 16
    elif case9 == "3":
        dmin = 20
        dmax = 29
        dmax2 = 26
    elif case9 == "1:st and 2:nd":
        dmin = 0
        dmax = 16
        dmax2 = 16
    elif case9 == "2:nd and 3:rd":
        dmin = 10
        dmax = 29
        dmax2 = 26
    else:
        dmin = 0
        dmax = 29
        dmax2 = 26
    for a in span(1, div(amount_, 2)):
        dp = (random(28) - 1)
        if dp > 3:
            dp = (dp + 2)
        lr = 3
        rad = ((random(100) * 0.2) * lerp(0.2, 1.0, div(amount_, 100)))
        if dp < 10:
            lr = 1
        elif dp < 20:
            lr = 2
        startpos = (mdpnt + P((-11 + random(21)), (-11 + random(21))))
        solid_ = 0
        if solidafamv(P(q2, c2), lr) == 1:
            solid_ = 1
        if ((not solid_) & (lr < 3)) & ((dp - ((lr - 1) * 10)) > 6):
            if solidafamv(P(q2, c2), (lr + 1)) == 1:
                solid_ = 1
        if not solid_:
            for tmp_dr in list(L([P(-1, 0), P(0, -1), P(0, 1), P(1, 0)])):
                dr = tmp_dr
                if solidafamv((givegridpos((startpos + (dr * rad))) + G.gRenderCameraTilePos), lr) == 1:
                    solid_ = 1
                    break
        if ((not solid_) & (dp < 27)) & (rad > 1.2):
            for tmp_dr in list(L([P(0, 0), P(-1, 0), P(0, -1), P(0, 1), P(1, 0)])):
                dr = tmp_dr
                if not eq(layer((dp + 2)).getpixel((startpos.loch + ((dr.loch * rad) * 0.5)), (startpos.locv + ((dr.locv * rad) * 0.5))), color(255, 255, 255)):
                    rad = div(rad, 2)
                    solid_ = 1
                    break
        if solid_ == 1:
            for d in span(0, 2):
                if ((dp + d) <= dmax) & ((dp + d) >= dmin):
                    if rad <= 10:
                        layer((dp + d)).copypixels(member("DaddyBulb"), (rect(startpos, startpos) + rect((-rad), (-rad), rad, rad)), rect(0, (1 + (d * 20)), 20, (1 + ((d + 1) * 20))), D({"ink": 36}))
                    else:
                        layer((dp + d)).copypixels(member("DaddyBulb"), (rect(startpos, startpos) + rect((-rad), (-rad), rad, rad)), rect(20, (1 + (d * 40)), 60, (1 + ((d + 1) * 40))), D({"ink": 36}))
                else:
                    break
            if (((random(3) == 1) | (extraholechance == 1)) & (dp <= dmax2)) & (dp >= dmin):
                G.daddyCorruptionHoles.add(L([startpos, ((rad * (50 + random(50))) * 0.01), random(360), dp, amount_]))
                extraholechance = 0


def joar_applycorruptionnoeye(q=None, c=None, amount_=None):
    q2 = None
    c2 = None
    mdpnt = None
    dmin = None
    dmax = None
    a = None
    dp = None
    lr = None
    rad = None
    startpos = None
    solid_ = None
    dr = None
    d = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    mdpnt = givemiddleoftile(P(q, c))
    case10 = low(G.lrSup)
    if case10 == "all":
        dmin = 0
        dmax = 29
    elif case10 == "1":
        dmin = 0
        dmax = 6
    elif case10 == "2":
        dmin = 10
        dmax = 16
    elif case10 == "3":
        dmin = 20
        dmax = 29
    elif case10 == "1:st and 2:nd":
        dmin = 0
        dmax = 16
    elif case10 == "2:nd and 3:rd":
        dmin = 10
        dmax = 29
    else:
        dmin = 0
        dmax = 29
    for a in span(1, div(amount_, 2)):
        dp = (random(28) - 1)
        if dp > 3:
            dp = (dp + 2)
        lr = 3
        rad = ((random(100) * 0.2) * lerp(0.2, 1.0, div(amount_, 100)))
        if dp < 10:
            lr = 1
        elif dp < 20:
            lr = 2
        startpos = (mdpnt + P((-11 + random(21)), (-11 + random(21))))
        solid_ = 0
        if solidafamv(P(q2, c2), lr) == 1:
            solid_ = 1
        if ((not solid_) & (lr < 3)) & ((dp - ((lr - 1) * 10)) > 6):
            if solidafamv(P(q2, c2), (lr + 1)) == 1:
                solid_ = 1
        if not solid_:
            for tmp_dr in list(L([P(-1, 0), P(0, -1), P(0, 1), P(1, 0)])):
                dr = tmp_dr
                if solidafamv((givegridpos((startpos + (dr * rad))) + G.gRenderCameraTilePos), lr) == 1:
                    solid_ = 1
                    break
        if ((not solid_) & (dp < 27)) & (rad > 1.2):
            for tmp_dr in list(L([P(0, 0), P(-1, 0), P(0, -1), P(0, 1), P(1, 0)])):
                dr = tmp_dr
                if not eq(layer((dp + 2)).getpixel((startpos.loch + ((dr.loch * rad) * 0.5)), (startpos.locv + ((dr.locv * rad) * 0.5))), color(255, 255, 255)):
                    rad = div(rad, 2)
                    solid_ = 1
                    break
        if solid_ == 1:
            for d in span(0, 2):
                if ((dp + d) <= dmax) & ((dp + d) >= dmin):
                    if rad <= 10:
                        layer((dp + d)).copypixels(member("CNEBulb"), (rect(startpos, startpos) + rect((-rad), (-rad), rad, rad)), rect(0, (1 + (d * 20)), 20, (1 + ((d + 1) * 20))), D({"ink": 36}))
                    else:
                        layer((dp + d)).copypixels(member("CNEBulb"), (rect(startpos, startpos) + rect((-rad), (-rad), rad, rad)), rect(20, (1 + (d * 40)), 60, (1 + ((d + 1) * 40))), D({"ink": 36}))
                else:
                    break


def joar_applywire(q=None, c=None, eftc=None):
    q2 = None
    c2 = None
    d = None
    lr = None
    layerd = None
    wireimg = None
    mdpnt = None
    startpos = None
    mycamera = None
    fatness = None
    a = None
    keepitfromtoforty = None
    addnrct = None
    goodstops = None
    dir = None
    pnt = None
    lastpnt = None
    rep = None
    dr = None
    tlpos = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    case11 = low(G.lrSup)
    if case11 == "all":
        d = (random(30) - 1)
    elif case11 == "1":
        d = (random(10) - 1)
    elif case11 == "2":
        d = ((random(10) - 1) + 10)
    elif case11 == "3":
        d = ((random(10) - 1) + 20)
    elif case11 == "1:st and 2:nd":
        d = (random(20) - 1)
    elif case11 == "2:nd and 3:rd":
        d = ((random(20) - 1) + 10)
    else:
        d = (random(30) - 1)
    lr = ((1 + (d > 9)) + (d > 19))
    if not kind(q2, c2, lr):
        layerd = layer(d)
        replace_picture("wireImage", image(layerd.width, layerd.height, 1))
        wireimg = member("wireImage")
        mdpnt = givemiddleoftile(P(q, c))
        startpos = (mdpnt + P((-11 + random(21)), (-11 + random(21))))
        mycamera = joar_closestcamera((startpos + (G.gRenderCameraTilePos * 20)))
        if not mycamera:
            return
        fatness = 1
        case12 = low(G.fatOp)
        if case12 == "2px":
            fatness = 2
        elif case12 == "3px":
            fatness = 3
        elif case12 == "random":
            fatness = random(3)
        a = ((1.0 + random(100)) + random(random(random(900))))
        keepitfromtoforty = random(30)
        a = div(((a * keepitfromtoforty) + 40.0), (keepitfromtoforty + 1.0))
        addnrct = rect((-(fatness > 1)), (-(fatness > 1)), (fatness == 3), (fatness == 3))
        wireimg.copypixels(G.DRPxl, (rect(startpos.loch, (startpos.locv - 1), (startpos.loch + 1), (startpos.locv + 1)) + addnrct), rect(0, 0, 1, 1), D({"color": color(0, 0, 0)}))
        goodstops = 0
        for dir in span(0, 1):
            pnt = P(startpos.loch, startpos.locv)
            lastpnt = P(startpos.loch, startpos.locv)
            for rep in span(1, 1000):
                pnt.loch = (startpos.loch + ((-1 + (2 * dir)) * rep))
                pnt.locv = ((startpos.locv + a) - ((power(2.7183, div(rep, a)) + power(2.7183, div((-rep), a))) * (a / 2.0)))
                dr = movetopoint(lastpnt, pnt, tofloat(fatness))
                wireimg.copypixels(G.DRPxl, (rect(pnt.loch, pnt.locv, (pnt.loch + 1), (lastpnt.locv + 1)) + addnrct), rect(0, 0, 1, 1), D({"color": color(0, 0, 0)}))
                lastpnt = P(pnt.loch, pnt.locv)
                tlpos = (givegridpos(P(pnt.loch, pnt.locv)) + G.gRenderCameraTilePos)
                if not tlpos.inside(rect(1, 1, (G.gLOprops.size.loch + 1), (G.gLOprops.size.locv + 1))):
                    break
                else:
                    if (eq(mycamera, G.gCurrentRenderCamera)) & (joar_seenbycamera(mycamera, (pnt + G.gRenderCameraTilePos)) == 1):
                        if kind(tlpos.loch, tlpos.locv, lr) == 1:
                            if not eq(layerd.getpixel(pnt), G.DRWhite):
                                goodstops = (goodstops + 1)
                                break
                    else:
                        if tb(solidafamv(tlpos, lr)):
                            goodstops = (goodstops + 1)
                            break
        if goodstops == 2:
            layerd.copypixels(wireimg, wireimg.rect, wireimg.rect, D({"color": color(255, 0, 0), "ink": 36}))


def joar_applychain(q=None, c=None, eftc=None):
    q2 = None
    c2 = None
    d = None
    lr = None
    big = None
    mdpnt = None
    startpos = None
    mycamera = None
    a = None
    keepitfromtoforty = None
    origornt = None
    goodstops = None
    dir = None
    pnt = None
    lastpnt = None
    ornt = None
    rep = None
    checkterrain = None
    pos = None
    rct = None
    gtrect = None
    tlpos = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    case13 = low(G.lrSup)
    if case13 == "all":
        d = (random(30) - 1)
    elif case13 == "1":
        d = (random(10) - 1)
    elif case13 == "2":
        d = ((random(10) - 1) + 10)
    elif case13 == "3":
        d = ((random(10) - 1) + 20)
    elif case13 == "1:st and 2:nd":
        d = (random(20) - 1)
    elif case13 == "2:nd and 3:rd":
        d = ((random(20) - 1) + 10)
    else:
        d = (random(30) - 1)
    lr = ((1 + (d > 9)) + (d > 19))
    big = 0
    case14 = low(G.chOp)
    if case14 == "fat":
        big = 1
    if not kind(q2, c2, lr):
        replace_picture("wireImage", image(layer(d).width, layer(d).height, 1))
        mdpnt = givemiddleoftile(P(q, c))
        startpos = (mdpnt + P((-11 + random(21)), (-11 + random(21))))
        mycamera = joar_closestcamera((startpos + (G.gRenderCameraTilePos * 20)))
        if not mycamera:
            return
        a = ((1.0 + random(100)) + random(random(random(900))))
        keepitfromtoforty = random(30)
        a = div(((a * keepitfromtoforty) + 40.0), (keepitfromtoforty + 1.0))
        if tb(big):
            a = (a + 10)
        origornt = (random(2) - 1)
        goodstops = 0
        for dir in span(0, 1):
            pnt = P(startpos.loch, startpos.locv)
            lastpnt = P(startpos.loch, startpos.locv)
            if not dir:
                ornt = origornt
            else:
                ornt = (1 - origornt)
            for rep in span(1, 4000):
                checkterrain = 0
                pnt.loch = (startpos.loch + (((-1 + (2 * dir)) * rep) * 0.25))
                pnt.locv = ((startpos.locv + a) - ((power(2.7183, div((rep * 0.25), a)) + power(2.7183, div((-(rep * 0.25)), a))) * (a / 2.0)))
                if not big:
                    if diag(pnt, lastpnt) >= 7:
                        if tb(ornt):
                            pos = ((pnt + lastpnt) * 0.5)
                            rct = (rect(pos, pos) + rect(-3, -5, 3, 5))
                            gtrect = rect(0, 0, 6, 10)
                            ornt = 0
                        else:
                            pos = ((pnt + lastpnt) * 0.5)
                            rct = (rect(pos, pos) + rect(-1, -5, 1, 5))
                            gtrect = rect(7, 0, 8, 10)
                            ornt = 1
                        member("wireImage").copypixels(member("chainSegment"), rotatetoquad(rct, lookatpoint(lastpnt, pnt)), gtrect, D({"color": color(0, 0, 0), "ink": 36}))
                        lastpnt = P(pnt.loch, pnt.locv)
                        checkterrain = 1
                else:
                    if diag(pnt, lastpnt) >= 12:
                        if tb(ornt):
                            pos = ((pnt + lastpnt) * 0.5)
                            rct = (rect(pos, pos) + rect(-6, -10, 6, 10))
                            gtrect = rect(0, 0, 12, 20)
                            ornt = 0
                        else:
                            pos = ((pnt + lastpnt) * 0.5)
                            rct = (rect(pos, pos) + rect(-2, -10, 2, 10))
                            gtrect = rect(13, 0, 16, 20)
                            ornt = 1
                        member("wireImage").copypixels(member("bigChainSegment"), rotatetoquad(rct, lookatpoint(lastpnt, pnt)), gtrect, D({"color": color(0, 0, 0), "ink": 36}))
                        lastpnt = P(pnt.loch, pnt.locv)
                        checkterrain = 1
                if tb(checkterrain):
                    tlpos = (givegridpos(P(pnt.loch, pnt.locv)) + G.gRenderCameraTilePos)
                    if not tlpos.inside(rect(1, 1, (G.gLOprops.size.loch + 1), (G.gLOprops.size.locv + 1))):
                        break
                    else:
                        if (eq(mycamera, G.gCurrentRenderCamera)) & (joar_seenbycamera(mycamera, (pnt + G.gRenderCameraTilePos)) == 1):
                            if kind(tlpos.loch, tlpos.locv, lr) == 1:
                                if not eq(layer(d).getpixel(pnt), color(255, 255, 255)):
                                    goodstops = (goodstops + 1)
                                    break
                        else:
                            if tb(solidafamv(tlpos, lr)):
                                goodstops = (goodstops + 1)
                                break
        if goodstops == 2:
            layer(d).copypixels(member("wireImage"), member("wireImage").rect, member("wireImage").rect, D({"color": color(255, 0, 0), "ink": 36}))


def joar_applyfungiflower(q=None, c=None):
    q2 = None
    c2 = None
    lr = None
    layer_ = None
    rnd = None
    flp = None
    closestedge = None
    a = None
    pnt = None
    rct = None
    gtrect = None
    l = None
    l2 = None
    val = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    lr = 1
    case15 = low(G.lrSup)
    if case15 == "all":
        layer_ = random(3)
    elif case15 == "1":
        layer_ = 1
    elif case15 == "2":
        layer_ = 2
    elif case15 == "3":
        layer_ = 3
    elif case15 == "1:st and 2:nd":
        layer_ = random(2)
    elif case15 == "2:nd and 3:rd":
        layer_ = (random(2) + 1)
    else:
        layer_ = random(3)
    lr = ((((layer_ - 1) * 10) + random(9)) - 1)
    if not afamvlvledit(P(q2, c2), layer_):
        rnd = 0
        if afamvlvledit(P(q2, (c2 + 1)), layer_) == 1:
            rnd = G.gEffectProps.list[G.gEffectProps.listpos]
            flp = (random(2) - 1)
            closestedge = 1000
            for a in span(-5, 5):
                if afamvlvledit(P((q2 + a), (c2 + 1)), layer_) != 1:
                    if abs(a) <= abs(closestedge):
                        flp = (a > 0)
                        closestedge = a
                        if not a:
                            flp = (random(2) - 1)
            pnt = (givemiddleoftile(P(q, c)) + P((-10 + random(20)), 10))
        elif afamvlvledit(P((q2 + 1), c2), layer_) == 1:
            rnd = 1
            flp = 0
            pnt = (givemiddleoftile(P(q, c)) + P(10, (-random(10))))
        elif afamvlvledit(P((q2 - 1), c2), layer_) == 1:
            rnd = 1
            flp = 1
            pnt = (strayed(P(q2, c2)) + P(-10, (-random(10))))
        if bool(rnd):
            rct = (rect(pnt, pnt) + rect(-80, -80, 80, 80))
            gtrect = (rect(((rnd - 1) * 160), 0, (rnd * 160), 160) + rect(1, 0, 1, 0))
            if tb(flp):
                rct = vertfliprect(rct)
            layer(lr).copypixels(member("fungiFlowersGraf"), rct, gtrect, D({"ink": 36}))
    G.gEffectProps.listpos = (G.gEffectProps.listpos + 1)
    if G.gEffectProps.listpos > G.gEffectProps.list.count:
        l = L([2, 3, 4, 5])
        l2 = L([])
        for a in span(1, 4):
            val = l[random(l.count)]
            l2.add(val)
            l.deleteone(val)
        G.gEffectProps = D({"list": l2, "listpos": 1})


def joar_applylhflower(q=None, c=None):
    q2 = None
    c2 = None
    lr = None
    layer_ = None
    rnd = None
    flp = None
    pnt = None
    rct = None
    gtrect = None
    l = None
    l2 = None
    a = None
    val = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    lr = 1
    case16 = low(G.lrSup)
    if case16 == "all":
        layer_ = random(3)
    elif case16 == "1":
        layer_ = 1
    elif case16 == "2":
        layer_ = 2
    elif case16 == "3":
        layer_ = 3
    elif case16 == "1:st and 2:nd":
        layer_ = random(2)
    elif case16 == "2:nd and 3:rd":
        layer_ = (random(2) + 1)
    else:
        layer_ = random(3)
    lr = ((((layer_ - 1) * 10) + random(9)) - 1)
    if not afamvlvledit(P(q2, c2), layer_):
        rnd = G.gEffectProps.list[G.gEffectProps.listpos]
        flp = (random(2) - 1)
        pnt = (givemiddleoftile(P(q, c)) + P((-10 + random(20)), 10))
        rct = (rect(pnt, pnt) + rect(-40, -160, 40, 20))
        gtrect = (rect(((rnd - 1) * 80), 0, (rnd * 80), 180) + rect(1, 0, 1, 0))
        if tb(flp):
            rct = vertfliprect(rct)
        layer(lr).copypixels(member("lightHouseFlowersGraf"), rct, gtrect, D({"ink": 36}))
    G.gEffectProps.listpos = (G.gEffectProps.listpos + 1)
    if G.gEffectProps.listpos > G.gEffectProps.list.count:
        l = L([1, 2, 3, 4, 5, 6, 7, 8])
        l2 = L([])
        for a in span(1, 8):
            val = l[random(l.count)]
            l2.add(val)
            l.deleteone(val)
        G.gEffectProps = D({"list": l2, "listpos": 1})


def joar_applyrestoreeffect(q=None, c=None, q2=None, c2=None, eftc=None):
    layers = None
    layer_ = None
    mdpoint = None
    tlrct = None
    a = None
    b = None
    u = None
    lr = None
    case17 = low(G.lrSup)
    if case17 == "all":
        layers = L([1, 2, 3])
    elif case17 == "1":
        layers = L([1])
    elif case17 == "2":
        layers = L([2])
    elif case17 == "3":
        layers = L([3])
    elif case17 == "1:st and 2:nd":
        layers = L([1, 2])
    elif case17 == "2:nd and 3:rd":
        layers = L([2, 3])
    else:
        layers = L([1, 2, 3])
    for tmp_layer in list(layers):
        layer_ = tmp_layer
        if afamvlvledit(P(q2, c2), layer_) == 1:
            mdpoint = givemiddleoftile(P(q, c))
            tlrct = rect((mdpoint + P(-10, -10)), (mdpoint + P(10, 10)))
            a = 2
            b = 1
            u = a
            if joar_istilesolidandaffected(P((q2 - 1), c2), layer_) == 1:
                u = b
            for lr in span(toint((((layer_ - 1) * 10) + 4)), (((layer_ - 1) * 10) + 6)):
                member(cat("layer", lr)).copypixels(PXL, rect((mdpoint + P(-10, -10)), (mdpoint + P((-10 + u), 10))), rect(0, 0, 1, 1), D({"color": color(255, 0, 0)}))
            joar_draw3dbeams(q2, c2, layer_, tlrct, L([1, 4]), u)
            u = a
            if joar_istilesolidandaffected(P((q2 + 1), c2), layer_) == 1:
                u = b
            for lr in span(toint((((layer_ - 1) * 10) + 4)), (((layer_ - 1) * 10) + 6)):
                member(cat("layer", lr)).copypixels(PXL, rect((mdpoint + P((10 - u), -10)), (mdpoint + P(10, 10))), rect(0, 0, 1, 1), D({"color": color(255, 0, 0)}))
            joar_draw3dbeams(q2, c2, layer_, tlrct, L([2, 3]), u)
            u = a
            if joar_istilesolidandaffected(P(q2, (c2 - 1)), layer_) == 1:
                u = b
            for lr in span(toint((((layer_ - 1) * 10) + 4)), (((layer_ - 1) * 10) + 6)):
                member(cat("layer", lr)).copypixels(PXL, rect((mdpoint + P(-10, -10)), (mdpoint + P(10, (-10 + u)))), rect(0, 0, 1, 1), D({"color": color(255, 0, 0)}))
            joar_draw3dbeams(q2, c2, layer_, tlrct, L([1, 2]), u)
            u = a
            if joar_istilesolidandaffected(P(q2, (c2 + 1)), layer_) == 1:
                u = b
            for lr in span(toint((((layer_ - 1) * 10) + 4)), (((layer_ - 1) * 10) + 6)):
                member(cat("layer", lr)).copypixels(PXL, rect((mdpoint + P(-10, (10 - u))), (mdpoint + P(10, 10))), rect(0, 0, 1, 1), D({"color": color(255, 0, 0)}))
            joar_draw3dbeams(q2, c2, layer_, tlrct, L([3, 4]), u)
        joar_redrawpoles(P(q2, c2), layer_, q, c, (((layer_ - 1) * 10) + 4))


def joar_draw3dbeams(q2=None, c2=None, layer_=None, tlrct=None, crnrs=None, u=None):
    crnr = None
    rct = None
    lr = None
    if layer_ > 1:
        if joar_istilesolidandaffected(P(q2, c2), (layer_ - 1)) == 1:
            for tmp_crnr in list(crnrs):
                crnr = tmp_crnr
                rct = joar_cornerrect(tlrct, crnr, u)
                for lr in span(toint((((layer_ - 1) * 10) - 5)), (((layer_ - 1) * 10) + 5)):
                    member(cat("layer", lr)).copypixels(PXL, rct, rect(0, 0, 1, 1), D({"color": color(255, 0, 0)}))
    if layer_ < 3:
        if joar_istilesolidandaffected(P(q2, c2), (layer_ + 1)) == 1:
            rct = joar_cornerrect(tlrct, crnr, u)
            for tmp_crnr in list(crnrs):
                crnr = tmp_crnr
                for lr in span(toint((((layer_ - 1) * 10) + 5)), (((layer_ - 1) * 10) + 15)):
                    member(cat("layer", lr)).copypixels(PXL, rct, rect(0, 0, 1, 1), D({"color": color(255, 0, 0)}))


def joar_cornerrect(tlrct=None, crnr=None, u=None):
    case18 = (crnr if crnr is not None else 2147483647)
    if case18 == 1:
        return rect(tlrct.left, tlrct.top, (tlrct.left + u), (tlrct.top + u))
    elif case18 == 2:
        return rect((tlrct.right - u), tlrct.top, tlrct.right, (tlrct.top + u))
    elif case18 == 3:
        return rect((tlrct.right - u), (tlrct.bottom - u), tlrct.right, tlrct.bottom)
    elif case18 == 4:
        return rect(tlrct.left, (tlrct.bottom - u), (tlrct.left + u), tlrct.bottom)


def joar_istilesolidandaffected(tl=None, layer_=None):
    if ((((afamvlvledit(P(tl.loch, tl.locv), layer_) != 1) | (tl.loch < 1)) | (tl.locv < 1)) | (tl.loch > G.gLOprops.size.loch)) | (tl.locv > G.gLOprops.size.locv):
        return 0
    elif amount(tl.loch, tl.locv) > 0:
        return 1
    else:
        return 0


def joar_redrawpoles(pos=None, layer_=None, q=None, c=None, drawlayer=None):
    t = None
    rct = None
    if tb(pos.inside(rect(1, 1, (G.gLOprops.size.loch + 1), (G.gLOprops.size.locv + 1)))):
        for tmp_t in list(things(pos.loch, pos.locv, layer_)):
            t = tmp_t
            case19 = (t if t is not None else 2147483647)
            if case19 == 1:
                rct = (rect(((q - 1) * 20), ((c - 1) * 20), (q * 20), (c * 20)) + rect(0, 8, 0, -8))
                member(cat("layer", drawlayer)).copypixels(PXL, rct, PXL.rect, D({"color": color(255, 0, 0)}))
            elif case19 == 2:
                rct = (rect(((q - 1) * 20), ((c - 1) * 20), (q * 20), (c * 20)) + rect(8, 0, -8, 0))
                member(cat("layer", drawlayer)).copypixels(PXL, rct, PXL.rect, D({"color": color(255, 0, 0)}))


def joar_closestcamera(pos=None):
    closest = None
    bestcam = None
    camnum = None
    closest = 1000
    bestcam = 0
    for camnum in span(1, G.gCameraProps.cameras.count):
        if (joar_seenbycamera(camnum, pos) == 1) & (diag(pos, (G.gCameraProps.cameras[camnum] + P(div(1400, 2), div(800, 2)))) < closest):
            closest = diag(pos, (G.gCameraProps.cameras[camnum] + P(div(1400, 2), div(800, 2))))
            bestcam = camnum
    return bestcam


def joar_seenbycamera(camnum=None, pos=None):
    camerapos = None
    camerapos = G.gCameraProps.cameras[camnum]
    if tb(pos.inside((rect(camerapos.loch, camerapos.locv, (camerapos.loch + 1400), (camerapos.locv + 800)) + (rect(-15, -10, 15, 10) * 20)))):
        return 1
    else:
        return 0


def joar_applybigplant(q=None, c=None):
    q2 = None
    c2 = None
    lr = None
    layer_ = None
    mem = None
    rnd = None
    flp = None
    pnt = None
    rct = None
    gtrect = None
    l = None
    l2 = None
    a = None
    val = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    lr = 1
    case20 = low(G.lrSup)
    if case20 == "all":
        layer_ = random(3)
    elif case20 == "1":
        layer_ = 1
    elif case20 == "2":
        layer_ = 2
    elif case20 == "3":
        layer_ = 3
    elif case20 == "1:st and 2:nd":
        layer_ = random(2)
    elif case20 == "2:nd and 3:rd":
        layer_ = (random(2) + 1)
    else:
        layer_ = random(3)
    mem = "fern"
    case21 = low(G.gEEprops.effects[G.r].nm)
    if case21 == "fern":
        pass
    elif case21 == "giant mushroom":
        mem = "giantMushroom"
    lr = ((((layer_ - 1) * 10) + random(9)) - 1)
    if not afamvlvledit(P(q2, c2), layer_):
        rnd = G.gEffectProps.list[G.gEffectProps.listpos]
        flp = (random(2) - 1)
        pnt = (givemiddleoftile(P(q, c)) + P((-10 + random(20)), 10))
        rct = (rect(pnt, pnt) + rect(-50, -80, 50, 20))
        gtrect = (rect(((rnd - 1) * 100), 0, (rnd * 100), 100) + rect(1, 1, 1, 1))
        if tb(flp):
            rct = vertfliprect(rct)
        layer(lr).copypixels(member(cat(mem, "Graf")), rct, gtrect, D({"ink": 36, "color": G.colr}))
        pnt = depthpnt(pnt, (lr - 5))
        rct = (rect(pnt, pnt) + rect(-50, -80, 50, 20))
        if tb(flp):
            rct = vertfliprect(rct)
        copypixelstoeffectcolor(G.gdLayer, lr, rct, cat(mem, "Grad"), (rect(((rnd - 1) * 100), 0, (rnd * 100), 100) + rect(1, 1, 1, 1)), 0.5)
    G.gEffectProps.listpos = (G.gEffectProps.listpos + 1)
    if G.gEffectProps.listpos > G.gEffectProps.list.count:
        l = L([1, 2, 3, 4, 5, 6, 7, 8])
        l2 = L([])
        for a in span(1, 8):
            val = l[random(l.count)]
            l2.add(val)
            l.deleteone(val)
        G.gEffectProps = D({"list": l2, "listpos": 1})


def lb_applywlplant(q=None, c=None):
    q2 = None
    c2 = None
    amount_ = None
    lsl = None
    bldr = None
    layer_ = None
    editm = None
    cntr = None
    pnt = None
    edit = None
    bttmr = None
    tpr = None
    rghtr = None
    lftr = None
    slp1 = None
    rand2 = None
    baserect = None
    rep = None
    rct = None
    rubbl = None
    varlr = None
    rand = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    amount_ = 20
    case1 = low(G.lrSup)
    if case1 == "all":
        lsl = L([1, 2, 3])
    elif case1 == "1":
        lsl = L([1])
    elif case1 == "2":
        lsl = L([2])
    elif case1 == "3":
        lsl = L([3])
    elif case1 == "1:st and 2:nd":
        lsl = L([1, 2])
    elif case1 == "2:nd and 3:rd":
        lsl = L([2, 3])
    else:
        lsl = L([1, 2, 3])
    bldr = (amount(q2, c2) * 1.5)
    for tmp_layer in list(lsl):
        layer_ = tmp_layer
        editm = afamvlvledit(P(q2, c2), layer_)
        if (((((editm == 1) | (editm == 2)) | (editm == 3)) | (editm == 4)) | (editm == 5)) | (editm == 6):
            for cntr in span(1, ((amount(q2, c2) * 0.01) * amount_)):
                pnt = (givemiddleoftile(P(q, c)) - P(L([-1, 1, -2, 2])[random(4)], L([-1, 1, -2, 2])[random(4)]))
                edit = afamvlvledit(P(q2, (c2 + 1)), layer_)
                bttmr = ((((((not edit) | (edit == 7)) | (edit == 8)) | (edit == 9)) | (edit == -1)) | (edit == 6))
                edit = afamvlvledit(P(q2, (c2 - 1)), layer_)
                tpr = ((((((not edit) | (edit == 7)) | (edit == 8)) | (edit == 9)) | (edit == -1)) | (edit == 6))
                edit = afamvlvledit(P((q2 + 1), c2), layer_)
                rghtr = ((((((not edit) | (edit == 7)) | (edit == 8)) | (edit == 9)) | (edit == -1)) | (edit == 6))
                edit = afamvlvledit(P((q2 - 1), c2), layer_)
                lftr = ((((((not edit) | (edit == 7)) | (edit == 8)) | (edit == 9)) | (edit == -1)) | (edit == 6))
                case2 = (editm if editm is not None else 2147483647)
                if case2 == 2:
                    tpr = 0
                    rghtr = 0
                    slp1 = (random(21) - 11)
                    rand2 = random(2)
                    baserect = ((rect(pnt, pnt) + rect((-1 + slp1), (-1 + slp1), (1 + slp1), (1 + slp1))) + rect((-rand2), (-rand2), rand2, rand2))
                    for rep in span(2, 9):
                        rct = rotatetoquad(baserect, random(360))
                        rubbl = random(4)
                        varlr = (((layer_ - 1) * 10) + rep)
                        layer(varlr).copypixels(member("denseMoldGraf"), rct, rect((0 + (10 * rubbl)), 1, (10 + (10 * rubbl)), 11), D({"color": G.colr, "ink": 36}))
                        if low(G.gdLayer) != "c":
                            gradient(G.gdLayer, varlr).copypixels(member("denseMoldGrad"), rct, rect((0 + (10 * rubbl)), 1, (10 + (10 * rubbl)), 11), D({"ink": 39, "blend": bldr}))
                elif case2 == 3:
                    tpr = 0
                    lftr = 0
                    slp1 = (random(21) - 11)
                    rand2 = random(2)
                    baserect = ((rect(pnt, pnt) + rect((-1 + slp1), (-1 - slp1), (1 + slp1), (1 - slp1))) + rect((-rand2), (-rand2), rand2, rand2))
                    for rep in span(2, 9):
                        rct = rotatetoquad(baserect, random(360))
                        rubbl = random(4)
                        varlr = (((layer_ - 1) * 10) + rep)
                        layer(varlr).copypixels(member("denseMoldGraf"), rct, rect((0 + (10 * rubbl)), 1, (10 + (10 * rubbl)), 11), D({"color": G.colr, "ink": 36}))
                        if low(G.gdLayer) != "c":
                            gradient(G.gdLayer, varlr).copypixels(member("denseMoldGrad"), rct, rect((0 + (10 * rubbl)), 1, (10 + (10 * rubbl)), 11), D({"ink": 39, "blend": bldr}))
                elif case2 == 4:
                    bttmr = 0
                    rghtr = 0
                    slp1 = (random(21) - 11)
                    rand2 = random(2)
                    baserect = ((rect(pnt, pnt) + rect((-1 - slp1), (-1 + slp1), (1 - slp1), (1 + slp1))) + rect((-rand2), (-rand2), rand2, rand2))
                    for rep in span(2, 9):
                        rct = rotatetoquad(baserect, random(360))
                        rubbl = random(4)
                        varlr = (((layer_ - 1) * 10) + rep)
                        layer(varlr).copypixels(member("denseMoldGraf"), rct, rect((0 + (10 * rubbl)), 1, (10 + (10 * rubbl)), 11), D({"color": G.colr, "ink": 36}))
                        if low(G.gdLayer) != "c":
                            gradient(G.gdLayer, varlr).copypixels(member("denseMoldGrad"), rct, rect((0 + (10 * rubbl)), 1, (10 + (10 * rubbl)), 11), D({"ink": 39, "blend": bldr}))
                elif case2 == 5:
                    bttmr = 0
                    lftr = 0
                    slp1 = (random(21) - 11)
                    rand2 = random(2)
                    baserect = ((rect(pnt, pnt) + rect((-1 - slp1), (-1 - slp1), (1 - slp1), (1 - slp1))) + rect((-rand2), (-rand2), rand2, rand2))
                    for rep in span(2, 9):
                        rct = rotatetoquad(baserect, random(360))
                        rubbl = random(4)
                        varlr = (((layer_ - 1) * 10) + rep)
                        layer(varlr).copypixels(member("denseMoldGraf"), rct, rect((0 + (10 * rubbl)), 1, (10 + (10 * rubbl)), 11), D({"color": G.colr, "ink": 36}))
                        if low(G.gdLayer) != "c":
                            gradient(G.gdLayer, varlr).copypixels(member("denseMoldGrad"), rct, rect((0 + (10 * rubbl)), 1, (10 + (10 * rubbl)), 11), D({"ink": 39, "blend": bldr}))
                elif case2 == 6:
                    tpr = 0
                    lftr = 0
                    bttmr = 0
                    rghtr = 0
                    rand = (random(10) - random(10))
                    rand2 = random(2)
                    baserect = ((rect(pnt, pnt) + rect((-1 + rand), -11, (1 + rand), -9)) + rect((-rand2), (-rand2), rand2, rand2))
                    for rep in span(7, 9):
                        rct = rotatetoquad(baserect, random(360))
                        rubbl = random(4)
                        varlr = (((layer_ - 1) * 10) + rep)
                        layer(varlr).copypixels(member("denseMoldGraf"), rct, rect((0 + (10 * rubbl)), 1, (10 + (10 * rubbl)), 11), D({"color": G.colr, "ink": 36}))
                        if low(G.gdLayer) != "c":
                            gradient(G.gdLayer, varlr).copypixels(member("denseMoldGrad"), rct, rect((0 + (10 * rubbl)), 1, (10 + (10 * rubbl)), 11), D({"ink": 39, "blend": bldr}))
                if rghtr == 1:
                    rand = (random(10) - random(10))
                    rand2 = random(2)
                    baserect = ((rect(pnt, pnt) + rect(9, (-1 + rand), 11, (1 + rand))) + rect((-rand2), (-rand2), rand2, rand2))
                    for rep in span(2, 9):
                        rct = rotatetoquad(baserect, random(360))
                        rubbl = random(4)
                        varlr = (((layer_ - 1) * 10) + rep)
                        layer(varlr).copypixels(member("denseMoldGraf"), rct, rect((0 + (10 * rubbl)), 1, (10 + (10 * rubbl)), 11), D({"color": G.colr, "ink": 36}))
                        if low(G.gdLayer) != "c":
                            gradient(G.gdLayer, varlr).copypixels(member("denseMoldGrad"), rct, rect((0 + (10 * rubbl)), 1, (10 + (10 * rubbl)), 11), D({"ink": 39, "blend": bldr}))
                if lftr == 1:
                    rand = (random(10) - random(10))
                    rand2 = random(2)
                    baserect = ((rect(pnt, pnt) + rect(-11, (-1 + rand), -9, (1 + rand))) + rect((-rand2), (-rand2), rand2, rand2))
                    for rep in span(2, 9):
                        rct = rotatetoquad(baserect, random(360))
                        rubbl = (random(4) - 1)
                        varlr = (((layer_ - 1) * 10) + rep)
                        layer(varlr).copypixels(member("denseMoldGraf"), rct, rect((0 + (10 * rubbl)), 1, (10 + (10 * rubbl)), 11), D({"color": G.colr, "ink": 36}))
                        if low(G.gdLayer) != "c":
                            gradient(G.gdLayer, varlr).copypixels(member("denseMoldGrad"), rct, rect((0 + (10 * rubbl)), 1, (10 + (10 * rubbl)), 11), D({"ink": 39, "blend": bldr}))
                if bttmr == 1:
                    rand = (random(10) - random(10))
                    rand2 = random(2)
                    baserect = ((rect(pnt, pnt) + rect((-1 + rand), 9, (1 + rand), 11)) + rect((-rand2), (-rand2), rand2, rand2))
                    for rep in span(2, 9):
                        rct = rotatetoquad(baserect, random(360))
                        rubbl = random(4)
                        varlr = (((layer_ - 1) * 10) + rep)
                        layer(varlr).copypixels(member("denseMoldGraf"), rct, rect((0 + (10 * rubbl)), 1, (10 + (10 * rubbl)), 11), D({"color": G.colr, "ink": 36}))
                        if low(G.gdLayer) != "c":
                            gradient(G.gdLayer, varlr).copypixels(member("denseMoldGrad"), rct, rect((0 + (10 * rubbl)), 1, (10 + (10 * rubbl)), 11), D({"ink": 39, "blend": bldr}))
                if tpr == 1:
                    rand = (random(10) - random(10))
                    rand2 = random(2)
                    baserect = ((rect(pnt, pnt) + rect((-1 + rand), -11, (1 + rand), -9)) + rect((-rand2), (-rand2), rand2, rand2))
                    for rep in span(2, 9):
                        rct = rotatetoquad(baserect, random(360))
                        rubbl = random(4)
                        varlr = (((layer_ - 1) * 10) + rep)
                        layer(varlr).copypixels(member("denseMoldGraf"), rct, rect((0 + (10 * rubbl)), 1, (10 + (10 * rubbl)), 11), D({"color": G.colr, "ink": 36}))
                        if low(G.gdLayer) != "c":
                            gradient(G.gdLayer, varlr).copypixels(member("denseMoldGrad"), rct, rect((0 + (10 * rubbl)), 1, (10 + (10 * rubbl)), 11), D({"ink": 39, "blend": bldr}))


def lb_applyminigrowers(q=None, c=None, eftc=None):
    q2 = None
    c2 = None
    d = None
    lr = None
    mdpnt = None
    headpos = None
    pnt = None
    quadstodraw = None
    h = None
    tlpos = None
    qdd = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    case3 = low(G.lrSup)
    if case3 == "all":
        d = (random(30) - 1)
    elif case3 == "1":
        d = (random(10) - 1)
    elif case3 == "2":
        d = ((random(10) - 1) + 10)
    elif case3 == "3":
        d = ((random(10) - 1) + 20)
    elif case3 == "1:st and 2:nd":
        d = (random(20) - 1)
    elif case3 == "2:nd and 3:rd":
        d = ((random(20) - 1) + 10)
    else:
        d = (random(30) - 1)
    lr = ((1 + (d > 9)) + (d > 19))
    if not kind(q2, c2, lr):
        mdpnt = givemiddleoftile(P(q, c))
        headpos = (mdpnt + P((-11 + random(21)), (-11 + random(21))))
        pnt = P(headpos.loch, headpos.locv)
        quadstodraw = L([])
        h = pnt.locv
        while h < 30000:
            h = (h + 1)
            pnt.loch = ((pnt.loch - 2) + random(3))
            if tb(G.skyRootsFix):
                quadstodraw.add(rect((pnt.loch - 1), h, pnt.loch, (h + 2)))
            else:
                layer(d).copypixels(PXL, rect((pnt.loch - 1), h, pnt.loch, (h + 2)), PXL.rect, D({"color": G.colr}))
            tlpos = (givegridpos(P(pnt.loch, h)) + G.gRenderCameraTilePos)
            if tb(G.skyRootsFix) & (not withinboundsoflevel(tlpos)):
                return
            if not tlpos.inside(rect(1, 1, (G.gLOprops.size.loch + 1), (G.gLOprops.size.locv + 1))):
                break
            elif solidafamv(tlpos, lr) == 1:
                break
        if tb(G.skyRootsFix):
            for tmp_qdd in list(quadstodraw):
                qdd = tmp_qdd
                layer(d).copypixels(PXL, qdd, PXL.rect, D({"color": G.colr}))
        copypixelstoeffectcolor(G.gdLayer, d, rect((headpos.loch - 37), (headpos.locv - 37), (headpos.loch + 37), (h + 10)), "hugeFlowerMaskMask", member("hugeFlowerMask").rect, 0.8)


def lb_applyspinets(q=None, c=None, eftc=None):
    q2 = None
    c2 = None
    d = None
    lr = None
    mdpnt = None
    headpos = None
    pnt = None
    lastdir = None
    blnd = None
    blnd2 = None
    wdth = None
    searchbase = None
    quadstodraw = None
    dir = None
    lastpnt = None
    movedir = None
    tst = None
    tstpnt = None
    rct = None
    qd = None
    var = None
    tlpos = None
    qdd = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    case4 = low(G.lrSup)
    if case4 == "all":
        d = random(29)
    elif case4 == "1":
        d = random(9)
    elif case4 == "2":
        d = ((random(10) - 1) + 10)
    elif case4 == "3":
        d = ((random(10) - 1) + 20)
    elif case4 == "1:st and 2:nd":
        d = random(19)
    elif case4 == "2:nd and 3:rd":
        d = ((random(20) - 1) + 10)
    else:
        d = random(29)
    lr = ((1 + (d > 9)) + (d > 19))
    if not kind(q2, c2, lr):
        mdpnt = givemiddleoftile(P(q, c))
        headpos = (mdpnt + P((-11 + random(21)), (-11 + random(21))))
        pnt = P(headpos.loch, headpos.locv)
        lastdir = (119 + random(121))
        blnd = 1
        blnd2 = 1
        wdth = 0.5
        searchbase = 50
        quadstodraw = L([])
        while pnt.locv < 30000:
            dir = (119 + random(121))
            dir = lerp(lastdir, dir, 0.35)
            lastpnt = pnt
            pnt = (pnt + (degtovec(dir) * 30.0))
            if searchbase > 0:
                movedir = P(0, 0)
                for tmp_tst in list(L([P(-1, 0), P(1, 0), P(1, 1), P(0, 1), P(-1, 1)])):
                    tst = tmp_tst
                    tstpnt = ((givegridpos(lastpnt) + G.gRenderCameraTilePos) + tst)
                    if (((tstpnt.loch > 0) & (tstpnt.loch < (G.gLOprops.size.loch - 1))) & (tstpnt.locv > 0)) & (tstpnt.locv < (G.gLOprops.size.locv - 1)):
                        movedir = (movedir + (tst * amount(tstpnt.loch, tstpnt.locv)))
                pnt = (pnt + ((movedir / 100.0) * searchbase))
                searchbase = (searchbase - 1.5)
                pnt = (lastpnt + movetopoint(lastpnt, pnt, 30.0))
            lastdir = dir
            rct = ((lastpnt + pnt) / 2.0)
            rct = rect(rct, rct)
            rct = (rct + rect((-10 * wdth), -25, (10 * wdth), 25))
            qd = rotatetoquad(rct, lookatpoint(lastpnt, pnt))
            if random(2) == 1:
                qd = flipquadh(qd)
            wdth = (wdth + ((random(1000) / 1000.0) / 5.0))
            if wdth > 1:
                wdth = 1
            var = random(13)
            if tb(G.skyRootsFix):
                quadstodraw.add(L([qd, rect(((var - 1) * 20), 1, (var * 20), 51), blnd]))
            else:
                layer(d).copypixels(member("spinetsGraf"), qd, rect(((var - 1) * 20), 1, (var * 20), 51), D({"color": G.colr, "ink": 36}))
                copypixelstorooteffectcolor(G.gdLayer, d, qd, "spinetsGrad", rect(((var - 1) * 20), 1, (var * 20), 51), 0.5, blnd)
            blnd = (blnd * 0.85)
            if blnd2 > 0:
                rct = ((lastpnt + pnt) / 2.0)
                rct = rect(rct, rct)
                rct = (rct + rect(-12, -36, 12, 36))
                qd = rotatetoquad(rct, lookatpoint(lastpnt, pnt))
                copypixelstoeffectcolor(G.gdLayer, d, qd, "softBrush1", member("softBrush1").rect, 0.5, blnd2)
                blnd2 = (blnd2 - 0.15)
            tlpos = (givegridpos(pnt) + G.gRenderCameraTilePos)
            if tb(G.skyRootsFix) & (not withinboundsoflevel(tlpos)):
                return
            if not tlpos.inside(rect(1, 1, (G.gLOprops.size.loch + 1), (G.gLOprops.size.locv + 1))):
                break
            elif solidafamv(tlpos, lr) == 1:
                break
        if tb(G.skyRootsFix):
            for tmp_qdd in list(quadstodraw):
                qdd = tmp_qdd
                layer(d).copypixels(member("spinetsGraf"), qdd[1], qdd[2], D({"color": G.colr, "ink": 36}))
                copypixelstorooteffectcolor(G.gdLayer, d, qdd[1], "spinetsGrad", qdd[2], 0.5, qdd[3])


def lb_applycoloredhangroots(q=None, c=None, eftc=None):
    q2 = None
    c2 = None
    frontwall = None
    backwall = None
    d = None
    lr = None
    quadstodraw = None
    mdpnt = None
    headpos = None
    pnt = None
    lftborder = None
    rgthborder = None
    lstpos = None
    dir = None
    crossdir = None
    qd = None
    qdd = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    frontwall = 0
    backwall = 29
    case5 = low(G.lrSup)
    if case5 == "all":
        d = (random(30) - 1)
    elif case5 == "1":
        d = (random(10) - 1)
    elif case5 == "2":
        d = ((random(10) - 1) + 10)
    elif case5 == "3":
        d = ((random(10) - 1) + 20)
    elif case5 == "1:st and 2:nd":
        d = (random(20) - 1)
    elif case5 == "2:nd and 3:rd":
        d = ((random(20) - 1) + 10)
    else:
        d = (random(30) - 1)
    lr = ((1 + (d > 9)) + (d > 19))
    quadstodraw = L([])
    if not kind(q2, c2, lr):
        mdpnt = givemiddleoftile(P(q, c))
        headpos = (mdpnt + P((-11 + random(21)), (-11 + random(21))))
        pnt = P(headpos.loch, headpos.locv)
        lftborder = (mdpnt.loch - 10)
        rgthborder = (mdpnt.loch + 10)
        while (pnt.locv + (G.gRenderCameraTilePos.locv * 20)) > -100:
            lstpos = pnt
            pnt = (pnt + (degtovec((-45 + random(90))) * (2 + random(6))))
            pnt.loch = restrict(pnt.loch, lftborder, rgthborder)
            dir = movetopoint(pnt, lstpos, 1.0)
            crossdir = givedirfor90degrtoline((-dir), dir)
            qd = L([(pnt - crossdir), (pnt + crossdir), (lstpos + crossdir), (lstpos - crossdir)])
            if tb(G.skyRootsFix):
                quadstodraw.add(qd)
            else:
                layer(d).copypixels(PXL, qd, PXL.rect, D({"color": G.colr, "ink": 10}))
                if low(G.gdLayer) != "c":
                    gradient(G.gdLayer, d).copypixels(member("pxlDR200"), qd, member("pxlDR200").rect, D({"ink": 39}))
            if solidafamv((givegridpos(lstpos) + G.gRenderCameraTilePos), lr) == 1:
                break
            if tb(G.skyRootsFix) & (not withinboundsoflevel((givegridpos(lstpos) + G.gRenderCameraTilePos))):
                return
        if tb(G.skyRootsFix):
            for tmp_qdd in list(quadstodraw):
                qdd = tmp_qdd
                layer(d).copypixels(PXL, qdd, PXL.rect, D({"color": G.colr, "ink": 10}))
                if low(G.gdLayer) != "c":
                    gradient(G.gdLayer, d).copypixels(member("pxlDR200"), qdd, member("pxlDR200").rect, D({"ink": 39}))


def lb_applycoloredthickroots(q=None, c=None, eftc=None):
    q2 = None
    c2 = None
    frontwall = None
    backwall = None
    d = None
    mdpnt = None
    headpos = None
    pnt = None
    health = None
    points = None
    dir = None
    floatdpth = None
    thickness = None
    lstpos = None
    lstgridpos = None
    gridpos = None
    tlt = None
    lastrad = None
    lastperp = None
    f = None
    perp = None
    rad = None
    qd = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    frontwall = 0
    backwall = 29
    case6 = low(G.lrSup)
    if case6 == "all":
        d = (random(30) - 1)
    elif case6 == "1":
        d = (random(10) - 1)
        backwall = 9
    elif case6 == "2":
        d = ((random(10) - 1) + 10)
        frontwall = 10
        backwall = 19
    elif case6 == "3":
        d = ((random(10) - 1) + 20)
        frontwall = 20
    elif case6 == "1:st and 2:nd":
        d = (random(20) - 1)
        backwall = 19
    elif case6 == "2:nd and 3:rd":
        d = ((random(20) - 1) + 10)
        frontwall = 10
    else:
        d = (random(30) - 1)
    if d > 5:
        frontwall = 8
        d = restrict(d, frontwall, 29)
    else:
        backwall = 5
    if not kind(q2, c2, ((1 + (d > 9)) + (d > 19))):
        mdpnt = givemiddleoftile(P(q, c))
        headpos = (mdpnt + P((-11 + random(21)), (-11 + random(21))))
        pnt = P(headpos.loch, headpos.locv)
        health = 6
        points = L([L([pnt, d, health])])
        dir = 0
        floatdpth = d
        thickness = ((amount(q2, c2) / 100.0) * power((random(10000) / 10000.0), 0.3))
        while (pnt.locv + (G.gRenderCameraTilePos.locv * 20)) > -100:
            floatdpth = (floatdpth + lerp(-0.3, 0.3, (random(1000) / 1000.0)))
            if floatdpth < frontwall:
                floatdpth = frontwall
            elif floatdpth > backwall:
                floatdpth = backwall
            d = restrict(toint(floatdpth), frontwall, backwall)
            lstpos = pnt
            dir = lerp(dir, (-45 + random(90)), 0.5)
            pnt = (pnt + (degtovec(dir) * (2 + random(6))))
            lstgridpos = (givegridpos(lstpos) + G.gRenderCameraTilePos)
            gridpos = (givegridpos(pnt) + G.gRenderCameraTilePos)
            tlt = 0
            for q in span(-1, 1):
                if (((((((bool(q) & ((gridpos.loch + q) > 0)) & ((gridpos.loch + q) < G.gEEprops.effects[G.r].mtrx.count)) & ((gridpos.locv - 1) > 0)) & ((gridpos.locv - 1) < G.gEEprops.effects[G.r].mtrx[1].count)) & ((lstgridpos.loch + q) > 0)) & ((lstgridpos.loch + q) < G.gEEprops.effects[G.r].mtrx.count)) & ((lstgridpos.locv - 1) > 0)) & ((lstgridpos.locv - 1) < G.gEEprops.effects[G.r].mtrx[1].count):
                    tlt = (tlt + (amount((lstgridpos.loch + q), (lstgridpos.locv - 1)) * q))
            pnt.loch = (pnt.loch + ((tlt / 100.0) * 2.0))
            gridpos = (givegridpos(pnt) + G.gRenderCameraTilePos)
            if not eq(lstgridpos.loch, gridpos.loch):
                if (((((((gridpos.loch > 0) & (gridpos.loch < G.gEEprops.effects[G.r].mtrx.count)) & (gridpos.locv > 0)) & (gridpos.locv < G.gEEprops.effects[G.r].mtrx[1].count)) & (lstgridpos.loch > 0)) & (lstgridpos.loch < G.gEEprops.effects[G.r].mtrx.count)) & (lstgridpos.locv > 0)) & (lstgridpos.locv < G.gEEprops.effects[G.r].mtrx[1].count):
                    if (not amount(gridpos.loch, gridpos.locv)) & (amount(lstgridpos.loch, lstgridpos.locv) > 0):
                        pnt.loch = restrict(pnt.loch, (givemiddleoftile(givegridpos(lstpos)).loch - 9), (givemiddleoftile(givegridpos(lstpos)).loch + 9))
            points.add(L([pnt, d, health]))
            if solidafamv(lstgridpos, ((1 + (d > 9)) + (d > 19))) == 1:
                health = (health - 1)
                if health < 1:
                    break
            else:
                health = restrict((health + 1), 0, 6)
            if tb(G.skyRootsFix) & (not withinboundsoflevel(lstgridpos)):
                return
        lstpos = (points[1][1] + P(0, 1))
        lastrad = 0
        lastperp = P(0, 0)
        for q in span(1, points.count):
            f = (tofloat(q) / tofloat(points.count))
            pnt = points[q][1]
            d = points[q][2]
            dir = movetopoint(pnt, lstpos, 1.0)
            perp = givedirfor90degrtoline((-dir), dir)
            rad = (0.6 + ((((f * 8.0) * (tofloat(points[q][3]) / 6.0)) * lerp(0.8, 1.2, (random(1000) / 1000.0))) * lerp(thickness, 0.5, 0.2)))
            for tmp_c in list(L([L([0, 1.0]), L([1, 0.7]), L([2, 0.3])])):
                c = tmp_c
                if ((d - c[1]) >= 0) & (((rad * c[2]) > 0.8) | (not c[1])):
                    qd = L([(pnt - ((perp * rad) * c[2])), (pnt + ((perp * rad) * c[2])), ((lstpos + dir) + ((lastperp * lastrad) * c[2])), ((lstpos + dir) - ((lastperp * lastrad) * c[2]))])
                    layer((d - c[1])).copypixels(PXL, qd, PXL.rect, D({"color": G.colr, "ink": 36}))
                    if low(G.gdLayer) != "c":
                        gradient(G.gdLayer, (d - c[1])).copypixels(member("pxlDR200"), qd, member("pxlDR200").rect, D({"ink": 39}))
            lstpos = pnt
            lastperp = perp
            lastrad = rad


def lb_applycoloredshadowplants(q=None, c=None, eftc=None):
    q2 = None
    c2 = None
    frontwall = None
    backwall = None
    d = None
    mdpnt = None
    headpos = None
    pnt = None
    health = None
    points = None
    dir = None
    cycle = None
    cntr = None
    tltfac = None
    lstpos = None
    lstgridpos = None
    gridpos = None
    tlt = None
    fuzzlength = None
    thickness = None
    lastrad = None
    lastperp = None
    f = None
    perp = None
    rad = None
    qd = None
    f2 = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    frontwall = 0
    backwall = 29
    case7 = low(G.lrSup)
    if case7 == "all":
        d = (random(30) - 1)
    elif case7 == "1":
        d = (random(9) - 1)
        backwall = 9
    elif case7 == "2":
        d = ((random(10) - 1) + 10)
        frontwall = 10
        backwall = 19
    elif case7 == "3":
        d = ((random(10) - 1) + 20)
        frontwall = 20
    elif case7 == "1:st and 2:nd":
        d = (random(20) - 1)
        backwall = 19
    elif case7 == "2:nd and 3:rd":
        d = ((random(20) - 1) + 10)
        frontwall = 10
    else:
        d = (random(30) - 1)
    if d > 5:
        frontwall = 8
        d = restrict(d, frontwall, 29)
    else:
        backwall = 5
    if not kind(q2, c2, ((1 + (d > 9)) + (d > 19))):
        mdpnt = givemiddleoftile(P(q, c))
        headpos = (mdpnt + P((-11 + random(21)), (-11 + random(21))))
        pnt = P(headpos.loch, headpos.locv)
        health = 6
        points = L([L([pnt, d, health])])
        dir = 180
        cycle = lerp(6.0, 12.0, (random(10000) / 10000.0))
        cntr = random(50)
        tltfac = 0.0
        while (pnt.locv + (G.gRenderCameraTilePos.locv * 20)) > -100:
            cntr = (cntr + 1)
            lstpos = pnt
            dir = lerp(dir, (135 + random(90)), 0.1)
            dir = (dir + (sin(((div(cntr, cycle) * pi) * 2.0)) * 8))
            cycle = (cycle + 0.1)
            if cycle > 35:
                cycle = 35
            pnt = (pnt + (degtovec(dir) * 3))
            lstgridpos = (givegridpos(lstpos) + G.gRenderCameraTilePos)
            gridpos = (givegridpos(pnt) + G.gRenderCameraTilePos)
            tlt = 0
            for q in span(-1, 1):
                if (((bool(q) & ((lstgridpos.loch + q) > 0)) & ((lstgridpos.loch + q) < G.gEEprops.effects[G.r].mtrx.count)) & ((lstgridpos.locv + 1) > 0)) & ((lstgridpos.locv + 1) < G.gEEprops.effects[G.r].mtrx[1].count):
                    tlt = (tlt + (amount((lstgridpos.loch + q), (lstgridpos.locv + 1)) * q))
            pnt.loch = (pnt.loch + ((tlt / 100.0) * lerp(-2.0, 1.0, power(tltfac, 0.85))))
            gridpos = (givegridpos(pnt) + G.gRenderCameraTilePos)
            tltfac = (tltfac + 0.002)
            if tltfac > 1.0:
                tltfac = 1.0
            points.add(L([pnt, d, health]))
            if solidafamv(lstgridpos, ((1 + (d > 9)) + (d > 19))) == 1:
                health = (health - 1)
                if health < 1:
                    break
            else:
                health = restrict((health + 1), 0, 6)
            if tb(G.skyRootsFix) & (not withinboundsoflevel(lstgridpos)):
                return
        fuzzlength = (20 + random(50))
        thickness = ((amount(q2, c2) / 100.0) * power((random(10000) / 10000.0), 0.3))
        thickness = lerp(thickness, (restrict(tofloat(points.count), 20.0, 180.0) / 180.0), 0.5)
        lstpos = (points[1][1] + P(0, 1))
        lastrad = 0
        lastperp = P(0, 0)
        for q in span(1, points.count):
            f = (tofloat(q) / tofloat(points.count))
            pnt = points[q][1]
            d = points[q][2]
            dir = movetopoint(pnt, lstpos, 1.0)
            perp = givedirfor90degrtoline((-dir), dir)
            f = sin(((f * pi) * 0.5))
            rad = (1.1 + (((f * 7.0) * (tofloat(points[q][3]) / 6.0)) * lerp(thickness, 0.5, 0.2)))
            for tmp_c in list(L([L([0, 1.0]), L([1, 0.7]), L([2, 0.3])])):
                c = tmp_c
                if ((d - c[1]) >= 0) & (((rad * c[2]) > 0.8) | (not c[1])):
                    qd = L([(pnt - ((perp * rad) * c[2])), (pnt + ((perp * rad) * c[2])), ((lstpos + dir) + ((lastperp * lastrad) * c[2])), ((lstpos + dir) - ((lastperp * lastrad) * c[2]))])
                    layer((d - c[1])).copypixels(PXL, qd, PXL.rect, D({"color": G.colr, "ink": 36}))
                    if low(G.gdLayer) != "c":
                        gradient(G.gdLayer, (d - c[1])).copypixels(member("pxlDR200"), qd, member("pxlDR200").rect, D({"ink": 39}))
                    if random(30) == 1:
                        lb_coloredsporegrower((pnt + movetopoint(pnt, lstpos, ((diag(pnt, lstpos) * random(10000)) / 10000.0))), (15 + (random(50) * (1.0 - f))), (d - c[1]), G.colr)
                    if ((q < fuzzlength) & (random(fuzzlength) > q)) & (random(6) == 1):
                        f2 = (tofloat(q) / tofloat(fuzzlength))
                        lb_coloredsporegrower((pnt + movetopoint(pnt, lstpos, ((diag(pnt, lstpos) * random(10000)) / 10000.0))), (65 + (random(50) * (1.0 - f2))), (d - c[1]), G.colr)
            lstpos = pnt
            lastperp = perp
            lastrad = rad


def lb_coloredsporegrower(pos=None, lngth=None, layer_=None, col=None):
    dir = None
    q = None
    othercol = None
    dir = P(0, -1)
    for q in span(1, lngth):
        othercol = member(cat("layer", layer_)).getpixel((pos.loch - 1), (pos.locv - 1))
        if (not eq(othercol, col)) & (not eq(othercol, color(255, 255, 255))):
            break
        else:
            member(cat("layer", layer_)).setpixel((pos.loch - 1), (pos.locv - 1), col)
            if low(G.gdLayer) != "c":
                member(cat("gradient", G.gdLayer, layer_)).setpixel((pos.loch - 1), (pos.locv - 1), color(50, 50, 50))
            pos = (pos + dir)
            if (dir.locv == -1) & (random(2) == 1):
                if random(2) == 1:
                    dir = P(-1, 0)
                else:
                    dir = P(1, 0)
            else:
                dir = P(0, -1)


def lb_applyrootplants(q=None, c=None, eftc=None):
    q2 = None
    c2 = None
    frontwall = None
    backwall = None
    d = None
    mdpnt = None
    headpos = None
    pnt = None
    health = None
    points = None
    dir = None
    cycle = None
    cntr = None
    tltfac = None
    lstpos = None
    lstgridpos = None
    gridpos = None
    tlt = None
    fuzzlength = None
    thickness = None
    lastrad = None
    lastperp = None
    f = None
    perp = None
    rad = None
    qd = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    frontwall = 0
    backwall = 29
    case8 = low(G.lrSup)
    if case8 == "all":
        d = (random(30) - 1)
    elif case8 == "1":
        d = (random(9) - 1)
        backwall = 9
    elif case8 == "2":
        d = ((random(10) - 1) + 10)
        frontwall = 10
        backwall = 19
    elif case8 == "3":
        d = ((random(10) - 1) + 20)
        frontwall = 20
    elif case8 == "1:st and 2:nd":
        d = (random(20) - 1)
        backwall = 19
    elif case8 == "2:nd and 3:rd":
        d = ((random(20) - 1) + 10)
        frontwall = 10
    else:
        d = (random(30) - 1)
    if d > 5:
        frontwall = 8
        d = restrict(d, frontwall, 29)
    else:
        backwall = 5
    if not kind(q2, c2, ((1 + (d > 9)) + (d > 19))):
        mdpnt = givemiddleoftile(P(q, c))
        headpos = (mdpnt + P((-11 + random(21)), (-11 + random(21))))
        pnt = P(headpos.loch, headpos.locv)
        health = 6
        points = L([L([pnt, d, health])])
        dir = 180
        cycle = lerp(6.0, 12.0, (random(10000) / 10000.0))
        cntr = random(50)
        tltfac = 0.0
        while (pnt.locv + (G.gRenderCameraTilePos.locv * 20)) > -100:
            cntr = (cntr + 1)
            lstpos = pnt
            dir = lerp(dir, (135 + random(90)), 0.1)
            dir = (dir + (sin(((div(cntr, cycle) * pi) * 2.0)) * 8))
            cycle = (cycle + 0.1)
            if cycle > 35:
                cycle = 35
            pnt = (pnt + (degtovec(dir) * 3))
            lstgridpos = (givegridpos(lstpos) + G.gRenderCameraTilePos)
            gridpos = (givegridpos(pnt) + G.gRenderCameraTilePos)
            tlt = 0
            for q in span(-1, 1):
                if (((bool(q) & ((lstgridpos.loch + q) > 0)) & ((lstgridpos.loch + q) < G.gEEprops.effects[G.r].mtrx.count)) & ((lstgridpos.locv + 1) > 0)) & ((lstgridpos.locv + 1) < G.gEEprops.effects[G.r].mtrx[1].count):
                    tlt = (tlt + (amount((lstgridpos.loch + q), (lstgridpos.locv + 1)) * q))
            pnt.loch = (pnt.loch + ((tlt / 100.0) * lerp(-2.0, 1.0, power(tltfac, 0.85))))
            gridpos = (givegridpos(pnt) + G.gRenderCameraTilePos)
            tltfac = (tltfac + 0.002)
            if tltfac > 1.0:
                tltfac = 1.0
            points.add(L([pnt, d, health]))
            if solidafamv(lstgridpos, ((1 + (d > 9)) + (d > 19))) == 1:
                health = (health - 1)
                if health < 1:
                    break
            else:
                health = restrict((health + 1), 0, 6)
            if tb(G.skyRootsFix) & (not withinboundsoflevel(lstgridpos)):
                return
        fuzzlength = (20 + random(50))
        thickness = ((amount(q2, c2) / 100.0) * power((random(10000) / 10000.0), 0.3))
        thickness = lerp(thickness, (restrict(tofloat(points.count), 20.0, 180.0) / 180.0), 0.5)
        lstpos = (points[1][1] + P(0, 1))
        lastrad = 0
        lastperp = P(0, 0)
        for q in span(1, points.count):
            f = (tofloat(q) / tofloat(points.count))
            pnt = points[q][1]
            d = points[q][2]
            dir = movetopoint(pnt, lstpos, 1.0)
            perp = givedirfor90degrtoline((-dir), dir)
            f = sin(((f * pi) * 0.5))
            rad = (1.1 + (((f * 7.0) * (tofloat(points[q][3]) / 6.0)) * lerp(thickness, 0.5, 0.2)))
            for tmp_c in list(L([L([0, 1.0]), L([1, 0.7]), L([2, 0.3])])):
                c = tmp_c
                if ((d - c[1]) >= 0) & (((rad * c[2]) > 0.8) | (not c[1])):
                    qd = L([(pnt - ((perp * rad) * c[2])), (pnt + ((perp * rad) * c[2])), ((lstpos + dir) + ((lastperp * lastrad) * c[2])), ((lstpos + dir) - ((lastperp * lastrad) * c[2]))])
                    layer((d - c[1])).copypixels(PXL, qd, PXL.rect, D({"color": G.colr}))
                    if low(G.gdLayer) != "c":
                        gradient(G.gdLayer, (d - c[1])).copypixels(member("pxlDR200"), qd, member("pxlDR200").rect, D({"ink": 39}))
            lstpos = pnt
            lastperp = perp
            lastrad = rad


def lb_applywastewatermold(q=None, c=None, amount_=None):
    q2 = None
    c2 = None
    mdpnt = None
    dmin = None
    dmax = None
    a = None
    dp = None
    lr = None
    rad = None
    startpos = None
    solid_ = None
    dr = None
    d = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    mdpnt = givemiddleoftile(P(q, c))
    case9 = low(G.lrSup)
    if case9 == "all":
        dmin = 0
        dmax = 29
    elif case9 == "1":
        dmin = 0
        dmax = 6
    elif case9 == "2":
        dmin = 10
        dmax = 16
    elif case9 == "3":
        dmin = 20
        dmax = 29
    elif case9 == "1:st and 2:nd":
        dmin = 0
        dmax = 16
    elif case9 == "2:nd and 3:rd":
        dmin = 10
        dmax = 29
    else:
        dmin = 0
        dmax = 29
    for a in span(1, div(amount_, 2)):
        dp = (random(28) - 1)
        if dp > 3:
            dp = (dp + 2)
        lr = 3
        rad = ((random(100) * 0.2) * lerp(0.2, 1.0, div(amount_, 100)))
        if dp < 10:
            lr = 1
        elif dp < 20:
            lr = 2
        startpos = (mdpnt + P((-11 + random(21)), (-11 + random(21))))
        solid_ = 0
        if solidafamv(P(q2, c2), lr) == 1:
            solid_ = 1
        if ((not solid_) & (lr < 3)) & ((dp - ((lr - 1) * 10)) > 6):
            if solidafamv(P(q2, c2), (lr + 1)) == 1:
                solid_ = 1
        if not solid_:
            for tmp_dr in list(L([P(-1, 0), P(0, -1), P(0, 1), P(1, 0)])):
                dr = tmp_dr
                if solidafamv((givegridpos((startpos + (dr * rad))) + G.gRenderCameraTilePos), lr) == 1:
                    solid_ = 1
                    break
        if ((not solid_) & (dp < 27)) & (rad > 1.2):
            for tmp_dr in list(L([P(0, 0), P(-1, 0), P(0, -1), P(0, 1), P(1, 0)])):
                dr = tmp_dr
                if not eq(layer((dp + 2)).getpixel((startpos.loch + ((dr.loch * rad) * 0.5)), (startpos.locv + ((dr.locv * rad) * 0.5))), color(255, 255, 255)):
                    rad = div(rad, 2)
                    solid_ = 1
                    break
        if solid_ == 1:
            for d in span(0, 2):
                if ((dp + d) <= dmax) & ((dp + d) >= dmin):
                    if rad <= 10:
                        layer((dp + d)).copypixels(member("wastewaterMoldGraf"), (rect(startpos, startpos) + rect((-rad), (-rad), rad, rad)), rect(0, (1 + (d * 20)), 20, (1 + ((d + 1) * 20))), D({"color": G.colr, "ink": 36}))
                        if low(G.gdLayer) != "c":
                            gradient(G.gdLayer, (dp + d)).copypixels(member("wastewaterMoldGrad"), (rect(startpos, startpos) + rect((-rad), (-rad), rad, rad)), rect(0, (1 + (d * 20)), 20, (1 + ((d + 1) * 20))), D({"ink": 39}))
                    else:
                        layer((dp + d)).copypixels(member("wastewaterMoldGraf"), (rect(startpos, startpos) + rect((-rad), (-rad), rad, rad)), rect(20, (1 + (d * 40)), 60, (1 + ((d + 1) * 40))), D({"color": G.colr, "ink": 36}))
                        if low(G.gdLayer) != "c":
                            gradient(G.gdLayer, (dp + d)).copypixels(member("wastewaterMoldGrad"), (rect(startpos, startpos) + rect((-rad), (-rad), rad, rad)), rect(20, (1 + (d * 40)), 60, (1 + ((d + 1) * 40))), D({"ink": 39}))
                else:
                    break


def lb_applyflowers(q=None, c=None, amount_=None):
    q2 = None
    c2 = None
    mdpnt = None
    dmin = None
    dmax = None
    a = None
    dp = None
    lr = None
    rad = None
    startpos = None
    solid_ = None
    dr = None
    randrot1 = None
    randrot2 = None
    d = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    mdpnt = givemiddleoftile(P(q, c))
    case10 = low(G.lrSup)
    if case10 == "all":
        dmin = 0
        dmax = 29
    elif case10 == "1":
        dmin = 0
        dmax = 6
    elif case10 == "2":
        dmin = 10
        dmax = 16
    elif case10 == "3":
        dmin = 20
        dmax = 29
    elif case10 == "1:st and 2:nd":
        dmin = 0
        dmax = 16
    elif case10 == "2:nd and 3:rd":
        dmin = 10
        dmax = 29
    else:
        dmin = 0
        dmax = 29
    for a in span(1, div(amount_, 2)):
        dp = (random(28) - 1)
        if dp > 3:
            dp = (dp + 2)
        lr = 3
        rad = ((random(100) * 0.2) * lerp(0.2, 1.0, div(amount_, 100)))
        if dp < 10:
            lr = 1
        elif dp < 20:
            lr = 2
        startpos = (mdpnt + P((-11 + random(21)), (-11 + random(21))))
        solid_ = 0
        if solidafamv(P(q2, c2), lr) == 1:
            solid_ = 1
        if ((not solid_) & (lr < 3)) & ((dp - ((lr - 1) * 10)) > 6):
            if solidafamv(P(q2, c2), (lr + 1)) == 1:
                solid_ = 1
        if not solid_:
            for tmp_dr in list(L([P(-1, 0), P(0, -1), P(0, 1), P(1, 0)])):
                dr = tmp_dr
                if solidafamv((givegridpos((startpos + (dr * rad))) + G.gRenderCameraTilePos), lr) == 1:
                    solid_ = 1
                    break
        if ((not solid_) & (dp < 27)) & (rad > 1.2):
            for tmp_dr in list(L([P(0, 0), P(-1, 0), P(0, -1), P(0, 1), P(1, 0)])):
                dr = tmp_dr
                if not eq(layer((dp + 2)).getpixel((startpos.loch + ((dr.loch * rad) * 0.5)), (startpos.locv + ((dr.locv * rad) * 0.5))), color(255, 255, 255)):
                    rad = div(rad, 2)
                    solid_ = 1
                    break
        randrot1 = (rect(startpos, startpos) + rect((-rad), (-rad), rad, rad))
        randrot2 = (rect(startpos, startpos) + rect((-rad), (-rad), rad, rad))
        if tb(G.gRotOp):
            randrot1 = rotatetoquad(randrot1, random(360))
            randrot2 = rotatetoquad(randrot2, random(360))
        if solid_ == 1:
            for d in span(0, 2):
                if ((dp + d) <= dmax) & ((dp + d) >= dmin):
                    if rad <= 10:
                        layer((dp + d)).copypixels(member("flowerGraf2"), randrot1, rect(0, (1 + (d * 20)), 20, (1 + ((d + 1) * 20))), D({"color": G.colr, "ink": 36}))
                        if low(G.gdLayer) != "c":
                            gradient(G.gdLayer, (dp + d)).copypixels(member("flowerGrad2"), randrot1, rect(0, (1 + (d * 20)), 20, (1 + ((d + 1) * 20))), D({"ink": 39}))
                        layer((dp + d)).copypixels(member("flowerGraf1"), randrot2, rect(0, (1 + (d * 20)), 20, (1 + ((d + 1) * 20))), D({"color": G.colrDetail, "ink": 36}))
                        if low(G.gdDetailLayer) != "c":
                            gradient(G.gdDetailLayer, (dp + d)).copypixels(member("flowerGrad1"), randrot2, rect(0, (1 + (d * 20)), 20, (1 + ((d + 1) * 20))), D({"ink": 39}))
                    else:
                        layer((dp + d)).copypixels(member("flowerGraf2"), randrot1, rect(20, (1 + (d * 40)), 60, (1 + ((d + 1) * 40))), D({"color": G.colr, "ink": 36}))
                        if low(G.gdLayer) != "c":
                            gradient(G.gdLayer, (dp + d)).copypixels(member("flowerGrad2"), randrot1, rect(20, (1 + (d * 40)), 60, (1 + ((d + 1) * 40))), D({"ink": 39}))
                        layer((dp + d)).copypixels(member("flowerGraf1"), randrot2, rect(20, (1 + (d * 40)), 60, (1 + ((d + 1) * 40))), D({"color": G.colrDetail, "ink": 36}))
                        if low(G.gdDetailLayer) != "c":
                            gradient(G.gdDetailLayer, (dp + d)).copypixels(member("flowerGrad1"), randrot2, rect(20, (1 + (d * 40)), 60, (1 + ((d + 1) * 40))), D({"ink": 39}))
                else:
                    break


def lb_applycoloredwires(q=None, c=None, eftc=None):
    q2 = None
    c2 = None
    d = None
    lr = None
    mdpnt = None
    startpos = None
    mycamera = None
    fatness = None
    a = None
    keepitfromtoforty = None
    goodstops = None
    dir = None
    pnt = None
    lastpnt = None
    rep = None
    dr = None
    tlpos = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    case11 = low(G.lrSup)
    if case11 == "all":
        d = (random(30) - 1)
    elif case11 == "1":
        d = (random(10) - 1)
    elif case11 == "2":
        d = ((random(10) - 1) + 10)
    elif case11 == "3":
        d = ((random(10) - 1) + 20)
    elif case11 == "1:st and 2:nd":
        d = (random(20) - 1)
    elif case11 == "2:nd and 3:rd":
        d = ((random(20) - 1) + 10)
    else:
        d = (random(30) - 1)
    lr = ((1 + (d > 9)) + (d > 19))
    if not kind(q2, c2, lr):
        replace_picture("wireImage", image(layer(d).width, layer(d).height, 1))
        mdpnt = givemiddleoftile(P(q, c))
        startpos = (mdpnt + P((-11 + random(21)), (-11 + random(21))))
        mycamera = lb_closestcamera((startpos + (G.gRenderCameraTilePos * 20)))
        if not mycamera:
            return
        fatness = 1
        case12 = low(G.fatOp)
        if case12 == "2px":
            fatness = 2
        elif case12 == "3px":
            fatness = 3
        elif case12 == "random":
            fatness = random(3)
        a = ((1.0 + random(100)) + random(random(random(900))))
        keepitfromtoforty = random(30)
        a = div(((a * keepitfromtoforty) + 40.0), (keepitfromtoforty + 1.0))
        member("wireImage").copypixels(PXL, (rect(startpos.loch, (startpos.locv - 1), (startpos.loch + 1), (startpos.locv + 1)) + rect((-(fatness > 1)), (-(fatness > 1)), (fatness == 3), (fatness == 3))), rect(0, 0, 1, 1), D({"color": color(0, 0, 0)}))
        goodstops = 0
        for dir in span(0, 1):
            pnt = P(startpos.loch, startpos.locv)
            lastpnt = P(startpos.loch, startpos.locv)
            for rep in span(1, 1000):
                pnt.loch = (startpos.loch + ((-1 + (2 * dir)) * rep))
                pnt.locv = ((startpos.locv + a) - ((power(2.7183, div(rep, a)) + power(2.7183, div((-rep), a))) * (a / 2.0)))
                dr = movetopoint(lastpnt, pnt, tofloat(fatness))
                member("wireImage").copypixels(PXL, (rect(pnt.loch, pnt.locv, (pnt.loch + 1), (lastpnt.locv + 1)) + rect((-(fatness > 1)), (-(fatness > 1)), (fatness == 3), (fatness == 3))), rect(0, 0, 1, 1), D({"color": color(0, 0, 0)}))
                lastpnt = P(pnt.loch, pnt.locv)
                tlpos = (givegridpos(P(pnt.loch, pnt.locv)) + G.gRenderCameraTilePos)
                if not tlpos.inside(rect(1, 1, (G.gLOprops.size.loch + 1), (G.gLOprops.size.locv + 1))):
                    break
                else:
                    if (eq(mycamera, G.gCurrentRenderCamera)) & (lb_seenbycamera(mycamera, (pnt + G.gRenderCameraTilePos)) == 1):
                        if kind(tlpos.loch, tlpos.locv, lr) == 1:
                            if not eq(layer(d).getpixel(pnt), color(255, 255, 255)):
                                goodstops = (goodstops + 1)
                                break
                    else:
                        if tb(solidafamv(tlpos, lr)):
                            goodstops = (goodstops + 1)
                            break
        if goodstops == 2:
            layer(d).copypixels(member("wireImage"), member("wireImage").rect, member("wireImage").rect, D({"color": G.colrInd, "ink": 36}))
            gradient(G.gdIndLayer, d).copypixels(member("wireImage"), member("wireImage").rect, member("wireImage").rect, D({"ink": 39}))


def lb_applycoloredchains(q=None, c=None, eftc=None):
    q2 = None
    c2 = None
    d = None
    lr = None
    big = None
    mdpnt = None
    startpos = None
    mycamera = None
    a = None
    keepitfromtoforty = None
    origornt = None
    goodstops = None
    dir = None
    pnt = None
    lastpnt = None
    ornt = None
    rep = None
    checkterrain = None
    pos = None
    rct = None
    gtrect = None
    tlpos = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    case13 = low(G.lrSup)
    if case13 == "all":
        d = (random(30) - 1)
    elif case13 == "1":
        d = (random(10) - 1)
    elif case13 == "2":
        d = ((random(10) - 1) + 10)
    elif case13 == "3":
        d = ((random(10) - 1) + 20)
    elif case13 == "1:st and 2:nd":
        d = (random(20) - 1)
    elif case13 == "2:nd and 3:rd":
        d = ((random(20) - 1) + 10)
    else:
        d = (random(30) - 1)
    lr = ((1 + (d > 9)) + (d > 19))
    big = 0
    case14 = low(G.chOp)
    if case14 == "fat":
        big = 1
    if not kind(q2, c2, lr):
        replace_picture("wireImage", image(layer(d).width, layer(d).height, 1))
        mdpnt = givemiddleoftile(P(q, c))
        startpos = (mdpnt + P((-11 + random(21)), (-11 + random(21))))
        mycamera = lb_closestcamera((startpos + (G.gRenderCameraTilePos * 20)))
        if not mycamera:
            return
        a = ((1.0 + random(100)) + random(random(random(900))))
        keepitfromtoforty = random(30)
        a = div(((a * keepitfromtoforty) + 40.0), (keepitfromtoforty + 1.0))
        if tb(big):
            a = (a + 10)
        origornt = (random(2) - 1)
        goodstops = 0
        for dir in span(0, 1):
            pnt = P(startpos.loch, startpos.locv)
            lastpnt = P(startpos.loch, startpos.locv)
            if not dir:
                ornt = origornt
            else:
                ornt = (1 - origornt)
            for rep in span(1, 4000):
                checkterrain = 0
                pnt.loch = (startpos.loch + (((-1 + (2 * dir)) * rep) * 0.25))
                pnt.locv = ((startpos.locv + a) - ((power(2.7183, div((rep * 0.25), a)) + power(2.7183, div((-(rep * 0.25)), a))) * (a / 2.0)))
                if not big:
                    if diag(pnt, lastpnt) >= 7:
                        if tb(ornt):
                            pos = ((pnt + lastpnt) * 0.5)
                            rct = (rect(pos, pos) + rect(-3, -5, 3, 5))
                            gtrect = rect(0, 0, 6, 10)
                            ornt = 0
                        else:
                            pos = ((pnt + lastpnt) * 0.5)
                            rct = (rect(pos, pos) + rect(-1, -5, 1, 5))
                            gtrect = rect(7, 0, 8, 10)
                            ornt = 1
                        member("wireImage").copypixels(member("chainSegment"), rotatetoquad(rct, lookatpoint(lastpnt, pnt)), gtrect, D({"color": color(0, 0, 0), "ink": 36}))
                        lastpnt = P(pnt.loch, pnt.locv)
                        checkterrain = 1
                else:
                    if diag(pnt, lastpnt) >= 12:
                        if tb(ornt):
                            pos = ((pnt + lastpnt) * 0.5)
                            rct = (rect(pos, pos) + rect(-6, -10, 6, 10))
                            gtrect = rect(0, 0, 12, 20)
                            ornt = 0
                        else:
                            pos = ((pnt + lastpnt) * 0.5)
                            rct = (rect(pos, pos) + rect(-2, -10, 2, 10))
                            gtrect = rect(13, 0, 16, 20)
                            ornt = 1
                        member("wireImage").copypixels(member("bigChainSegment"), rotatetoquad(rct, lookatpoint(lastpnt, pnt)), gtrect, D({"color": color(0, 0, 0), "ink": 36}))
                        lastpnt = P(pnt.loch, pnt.locv)
                        checkterrain = 1
                if tb(checkterrain):
                    tlpos = (givegridpos(P(pnt.loch, pnt.locv)) + G.gRenderCameraTilePos)
                    if not tlpos.inside(rect(1, 1, (G.gLOprops.size.loch + 1), (G.gLOprops.size.locv + 1))):
                        break
                    else:
                        if (eq(mycamera, G.gCurrentRenderCamera)) & (lb_seenbycamera(mycamera, (pnt + G.gRenderCameraTilePos)) == 1):
                            if kind(tlpos.loch, tlpos.locv, lr) == 1:
                                if not eq(layer(d).getpixel(pnt), color(255, 255, 255)):
                                    goodstops = (goodstops + 1)
                                    break
                        else:
                            if tb(solidafamv(tlpos, lr)):
                                goodstops = (goodstops + 1)
                                break
        if goodstops == 2:
            layer(d).copypixels(member("wireImage"), member("wireImage").rect, member("wireImage").rect, D({"color": G.colrInd, "ink": 36}))
            gradient(G.gdIndLayer, d).copypixels(member("wireImage"), member("wireImage").rect, member("wireImage").rect, D({"ink": 39}))


def lb_applyringchains(q=None, c=None, eftc=None):
    q2 = None
    c2 = None
    d = None
    lr = None
    big = None
    mdpnt = None
    startpos = None
    mycamera = None
    a = None
    keepitfromtoforty = None
    origornt = None
    goodstops = None
    dir = None
    pnt = None
    lastpnt = None
    ornt = None
    rep = None
    checkterrain = None
    pos = None
    rct = None
    gtrect = None
    tlpos = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    case15 = low(G.lrSup)
    if case15 == "all":
        d = (random(30) - 1)
    elif case15 == "1":
        d = (random(10) - 1)
    elif case15 == "2":
        d = ((random(10) - 1) + 10)
    elif case15 == "3":
        d = ((random(10) - 1) + 20)
    elif case15 == "1:st and 2:nd":
        d = (random(20) - 1)
    elif case15 == "2:nd and 3:rd":
        d = ((random(20) - 1) + 10)
    else:
        d = (random(30) - 1)
    lr = ((1 + (d > 9)) + (d > 19))
    big = 0
    if not kind(q2, c2, lr):
        replace_picture("wireImage", image(layer(d).width, layer(d).height, 1))
        mdpnt = givemiddleoftile(P(q, c))
        startpos = (mdpnt + P((-11 + random(21)), (-11 + random(21))))
        mycamera = lb_closestcamera((startpos + (G.gRenderCameraTilePos * 20)))
        if not mycamera:
            return
        a = ((1.0 + random(100)) + random(random(random(900))))
        keepitfromtoforty = random(30)
        a = div(((a * keepitfromtoforty) + 40.0), (keepitfromtoforty + 1.0))
        if tb(big):
            a = (a + 10)
        origornt = (random(2) - 1)
        goodstops = 0
        for dir in span(0, 1):
            pnt = P(startpos.loch, startpos.locv)
            lastpnt = P(startpos.loch, startpos.locv)
            if not dir:
                ornt = origornt
            else:
                ornt = (1 - origornt)
            for rep in span(1, 4000):
                checkterrain = 0
                pnt.loch = (startpos.loch + (((-1 + (2 * dir)) * rep) * 0.25))
                pnt.locv = ((startpos.locv + a) - ((power(2.7183, div((rep * 0.25), a)) + power(2.7183, div((-(rep * 0.25)), a))) * (a / 2.0)))
                if diag(pnt, lastpnt) >= 12:
                    if tb(ornt):
                        pos = ((pnt + lastpnt) * 0.5)
                        rct = (rect(pos, pos) + rect(-7, -9, 7, 9))
                        gtrect = rect(0, 0, 14, 14)
                        ornt = 0
                    else:
                        pos = ((pnt + lastpnt) * 0.5)
                        rct = (rect(pos, pos) + rect(-2, -9, 2, 9))
                        gtrect = rect(15, 0, 18, 14)
                        ornt = 1
                    member("wireImage").copypixels(member("ringChainSegment"), rotatetoquad(rct, lookatpoint(lastpnt, pnt)), gtrect, D({"color": color(0, 0, 0), "ink": 36}))
                    lastpnt = P(pnt.loch, pnt.locv)
                    checkterrain = 1
                if tb(checkterrain):
                    tlpos = (givegridpos(P(pnt.loch, pnt.locv)) + G.gRenderCameraTilePos)
                    if not tlpos.inside(rect(1, 1, (G.gLOprops.size.loch + 1), (G.gLOprops.size.locv + 1))):
                        break
                    else:
                        if (eq(mycamera, G.gCurrentRenderCamera)) & (lb_seenbycamera(mycamera, (pnt + G.gRenderCameraTilePos)) == 1):
                            if kind(tlpos.loch, tlpos.locv, lr) == 1:
                                if not eq(layer(d).getpixel(pnt), color(255, 255, 255)):
                                    goodstops = (goodstops + 1)
                                    break
                        else:
                            if tb(solidafamv(tlpos, lr)):
                                goodstops = (goodstops + 1)
                                break
        if goodstops == 2:
            if low(G.gdIndLayer) != "c":
                layer(d).copypixels(member("wireImage"), member("wireImage").rect, member("wireImage").rect, D({"color": G.colrInd, "ink": 36}))
                gradient(G.gdIndLayer, d).copypixels(member("wireImage"), member("wireImage").rect, member("wireImage").rect, D({"ink": 39}))
            else:
                layer(d).copypixels(member("wireImage"), member("wireImage").rect, member("wireImage").rect, D({"color": color(255, 0, 0), "ink": 36}))


def lb_closestcamera(pos=None):
    closest = None
    bestcam = None
    camnum = None
    closest = 1000
    bestcam = 0
    for camnum in span(1, G.gCameraProps.cameras.count):
        if (lb_seenbycamera(camnum, pos) == 1) & (diag(pos, (G.gCameraProps.cameras[camnum] + P(div(1400, 2), div(800, 2)))) < closest):
            closest = diag(pos, (G.gCameraProps.cameras[camnum] + P(div(1400, 2), div(800, 2))))
            bestcam = camnum
    return bestcam


def lb_seenbycamera(camnum=None, pos=None):
    camerapos = None
    camerapos = G.gCameraProps.cameras[camnum]
    if tb(pos.inside((rect(camerapos.loch, camerapos.locv, (camerapos.loch + 1400), (camerapos.locv + 800)) + (rect(-15, -10, 15, 10) * 20)))):
        return 1
    else:
        return 0


def lb_applycoloredfungiflower(q=None, c=None):
    q2 = None
    c2 = None
    lr = None
    layer_ = None
    rnd = None
    flp = None
    closestedge = None
    a = None
    pnt = None
    rct = None
    gtrect = None
    l = None
    l2 = None
    val = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    lr = 1
    case16 = low(G.lrSup)
    if case16 == "all":
        layer_ = random(3)
    elif case16 == "1":
        layer_ = 1
    elif case16 == "2":
        layer_ = 2
    elif case16 == "3":
        layer_ = 3
    elif case16 == "1:st and 2:nd":
        layer_ = random(2)
    elif case16 == "2:nd and 3:rd":
        layer_ = (random(2) + 1)
    else:
        layer_ = random(3)
    lr = ((((layer_ - 1) * 10) + random(9)) - 1)
    if not afamvlvledit(P(q2, c2), layer_):
        rnd = 0
        if afamvlvledit(P(q2, (c2 + 1)), layer_) == 1:
            rnd = G.gEffectProps.list[G.gEffectProps.listpos]
            flp = (random(2) - 1)
            closestedge = 1000
            for a in span(-5, 5):
                if afamvlvledit(P((q2 + a), (c2 + 1)), layer_) != 1:
                    if abs(a) <= abs(closestedge):
                        flp = (a > 0)
                        closestedge = a
                        if not a:
                            flp = (random(2) - 1)
            pnt = (givemiddleoftile(P(q, c)) + P((-10 + random(20)), 10))
        elif afamvlvledit(P((q2 + 1), c2), layer_) == 1:
            rnd = 1
            flp = 0
            pnt = (givemiddleoftile(P(q, c)) + P(10, (-random(10))))
        elif afamvlvledit(P((q2 - 1), c2), layer_) == 1:
            rnd = 1
            flp = 1
            pnt = (strayed(P(q2, c2)) + P(-10, (-random(10))))
        if bool(rnd):
            rct = (rect(pnt, pnt) + rect(-80, -80, 80, 80))
            gtrect = (rect(((rnd - 1) * 160), 0, (rnd * 160), 160) + rect(1, 0, 1, 0))
            if tb(flp):
                rct = vertfliprect(rct)
            layer(lr).copypixels(member("fungiFlowersGraf2"), rct, gtrect, D({"color": G.colr, "ink": 36}))
            copypixelstorooteffectcolor(G.gdLayer, lr, rct, "fungiFlowersGrad", gtrect, 0.5)
    G.gEffectProps.listpos = (G.gEffectProps.listpos + 1)
    if G.gEffectProps.listpos > G.gEffectProps.list.count:
        l = L([2, 3, 4, 5])
        l2 = L([])
        for a in span(1, 4):
            val = l[random(l.count)]
            l2.add(val)
            l.deleteone(val)
        G.gEffectProps = D({"list": l2, "listpos": 1})


def lb_applycoloredlhflower(q=None, c=None):
    q2 = None
    c2 = None
    lr = None
    layer_ = None
    rnd = None
    flp = None
    pnt = None
    rct = None
    gtrect = None
    l = None
    l2 = None
    a = None
    val = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    lr = 1
    case17 = low(G.lrSup)
    if case17 == "all":
        layer_ = random(3)
    elif case17 == "1":
        layer_ = 1
    elif case17 == "2":
        layer_ = 2
    elif case17 == "3":
        layer_ = 3
    elif case17 == "1:st and 2:nd":
        layer_ = random(2)
    elif case17 == "2:nd and 3:rd":
        layer_ = (random(2) + 1)
    else:
        layer_ = random(3)
    lr = ((((layer_ - 1) * 10) + random(9)) - 1)
    if not afamvlvledit(P(q2, c2), layer_):
        rnd = G.gEffectProps.list[G.gEffectProps.listpos]
        flp = (random(2) - 1)
        pnt = (givemiddleoftile(P(q, c)) + P((-10 + random(20)), 10))
        rct = (rect(pnt, pnt) + rect(-40, -160, 40, 20))
        gtrect = (rect(((rnd - 1) * 80), 0, (rnd * 80), 180) + rect(1, 0, 1, 0))
        if tb(flp):
            rct = vertfliprect(rct)
        layer(lr).copypixels(member("lightHouseFlowersGraf2"), rct, gtrect, D({"color": G.colr, "ink": 36}))
        copypixelstorooteffectcolor(G.gdLayer, lr, rct, "lightHouseFlowersGrad", gtrect, 0.5)
    G.gEffectProps.listpos = (G.gEffectProps.listpos + 1)
    if G.gEffectProps.listpos > G.gEffectProps.list.count:
        l = L([1, 2, 3, 4, 5, 6, 7, 8])
        l2 = L([])
        for a in span(1, 8):
            val = l[random(l.count)]
            l2.add(val)
            l.deleteone(val)
        G.gEffectProps = D({"list": l2, "listpos": 1})


def lb_applyassortedtrash(q=None, c=None):
    q2 = None
    c2 = None
    lr = None
    layer_ = None
    varattr = None
    rnd = None
    flp = None
    pnt = None
    rct = None
    rct2 = None
    gtrect = None
    l = None
    l2 = None
    a = None
    val = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    lr = 1
    case18 = low(G.lrSup)
    if case18 == "all":
        layer_ = random(3)
    elif case18 == "1":
        layer_ = 1
    elif case18 == "2":
        layer_ = 2
    elif case18 == "3":
        layer_ = 3
    elif case18 == "1:st and 2:nd":
        layer_ = random(2)
    elif case18 == "2:nd and 3:rd":
        layer_ = (random(2) + 1)
    else:
        layer_ = random(3)
    lr = ((((layer_ - 1) * 10) + random(9)) - 1)
    for varattr in span(0, 2):
        if not afamvlvledit(P(q2, c2), layer_):
            rnd = G.gEffectProps.list[G.gEffectProps.listpos]
            flp = (random(2) - 1)
            pnt = (givemiddleoftile(P(q, c)) + P((-10 + random(20)), 10))
            rct = (rect(pnt, pnt) + rect(-25, -25, 25, 25))
            rct2 = rotatetoquad(rct, random(360))
            gtrect = (rect(((rnd - 1) * 50), 0, (rnd * 50), 50) + rect(1, 0, 1, 0))
            if low(G.gdIndLayer) == "c":
                layer(lr).copypixels(member("assortedTrash"), rct2, gtrect, D({"color": L([color(255, 0, 0), color(0, 255, 0), color(0, 0, 255)])[random(3)], "ink": 36}))
            else:
                layer(lr).copypixels(member("assortedTrash"), rct2, gtrect, D({"color": G.colrInd, "ink": 36}))
                gradient(G.gdIndLayer, lr).copypixels(member("assortedTrash"), rct2, gtrect, D({"ink": 39}))
    G.gEffectProps.listpos = (G.gEffectProps.listpos + 1)
    if G.gEffectProps.listpos > G.gEffectProps.list.count:
        l = L([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48])
        l2 = L([])
        for a in span(1, 48):
            val = l[random(l.count)]
            l2.add(val)
            l.deleteone(val)
        G.gEffectProps = D({"list": l2, "listpos": 1})


def lb_applyresroots(q=None, c=None):
    q2 = None
    c2 = None
    lrmin = None
    lrmax = None
    sourcerect = None
    tr = None
    pnt = None
    rct = None
    rct2 = None
    rct3 = None
    lay = None
    var1 = None
    var2 = None
    var3 = None
    var4 = None
    strtr = None
    grd = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    case19 = low(G.lrSup)
    if case19 == "all":
        lrmin = 1
        lrmax = 3
    elif case19 == "1":
        lrmin = 1
        lrmax = 1
    elif case19 == "2":
        lrmin = 2
        lrmax = 2
    elif case19 == "3":
        lrmin = 3
        lrmax = 3
    elif case19 == "1:st and 2:nd":
        lrmin = 1
        lrmax = 2
    elif case19 == "2:nd and 3:rd":
        lrmin = 2
        lrmax = 3
    else:
        lrmin = 1
        lrmax = 3
    sourcerect = member("CloverRoot1").rect
    if low(G.gdLayer) == "c":
        for tr in span(toint(lrmin), lrmax):
            if bool(afamvlvledit(P(q2, c2), tr)) & (amount(q2, c2) >= 50):
                pnt = givemiddleoftile(P(q, c))
                rct = (rect(pnt, pnt) + rect(-10, -10, 10, 10))
                rct2 = (rect(pnt, pnt) + L([rect(-15, -15, 5, 5), rect(-5, -5, 15, 15)])[random(2)])
                rct3 = (rect(pnt, pnt) + rect(-5, -5, 15, 15))
                lay = layer(((tr - 1) * 10))
                lay.copypixels(member(cat("CloverRoot", string(random(6)))), rct, sourcerect, D({"color": color(0, 0, 255), "ink": 36}))
                lay.copypixels(member(cat("CloverRoot", string(random(6)))), rct2, sourcerect, D({"color": color(0, 0, 255), "ink": 36}))
                lay = layer((((tr - 1) * 10) + 5))
                lay.copypixels(member(cat("CloverRoot", string(random(6)))), rct, sourcerect, D({"color": color(0, 0, 255), "ink": 36}))
                lay.copypixels(member(cat("CloverRoot", string(random(6)))), rct2, sourcerect, D({"color": color(0, 0, 255), "ink": 36}))
    else:
        for tr in span(toint(lrmin), lrmax):
            if bool(afamvlvledit(P(q2, c2), tr)) & (amount(q2, c2) >= 15):
                pnt = givemiddleoftile(P(q, c))
                rct = (rect(pnt, pnt) + rect(-10, -10, 10, 10))
                rct2 = (rect(pnt, pnt) + L([rect(-15, -15, 5, 5), rect(-5, -5, 15, 15)])[random(2)])
                rct3 = (rect(pnt, pnt) + rect(-5, -5, 15, 15))
                var1 = cat("CloverRoot", string(random(6)))
                var2 = cat("CloverRoot", string(random(6)))
                var3 = cat("CloverRoot", string(random(6)))
                var4 = cat("CloverRoot", string(random(6)))
                strtr = string(((tr - 1) * 10))
                lay = member(cat("layer", strtr))
                grd = member(cat("gradient", G.gdLayer, strtr))
                lay.copypixels(member(var1), rct, sourcerect, D({"color": G.colr, "ink": 36}))
                grd.copypixels(member(cat(var1, "G")), rct, sourcerect, D({"ink": 39}))
                lay.copypixels(member(var2), rct2, sourcerect, D({"color": G.colr, "ink": 36}))
                grd.copypixels(member(cat(var2, "G")), rct2, sourcerect, D({"ink": 39}))
                strtr = string((((tr - 1) * 10) + 5))
                lay = member(cat("layer", strtr))
                grd = member(cat("gradient", G.gdLayer, strtr))
                lay.copypixels(member(var3), rct, sourcerect, D({"color": G.colr, "ink": 36}))
                grd.copypixels(member(cat(var3, "G")), rct, sourcerect, D({"ink": 39}))
                lay.copypixels(member(var4), rct2, sourcerect, D({"color": G.colr, "ink": 36}))
                grd.copypixels(member(cat(var4, "G")), rct2, sourcerect, D({"ink": 39}))


def lb_applyfoliage(q=None, c=None):
    q2 = None
    c2 = None
    lr = None
    layer_ = None
    rnd = None
    flp = None
    pnt = None
    rct = None
    gtrect = None
    l = None
    l2 = None
    a = None
    val = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    lr = 1
    case20 = low(G.lrSup)
    if case20 == "all":
        layer_ = random(3)
    elif case20 == "1":
        layer_ = 1
    elif case20 == "2":
        layer_ = 2
    elif case20 == "3":
        layer_ = 3
    elif case20 == "1:st and 2:nd":
        layer_ = random(2)
    elif case20 == "2:nd and 3:rd":
        layer_ = (random(2) + 1)
    else:
        layer_ = random(3)
    lr = ((((layer_ - 1) * 10) + random(9)) - 1)
    if not afamvlvledit(P(q2, c2), layer_):
        rnd = G.gEffectProps.list[G.gEffectProps.listpos]
        flp = (random(2) - 1)
        pnt = (givemiddleoftile(P(q, c)) + P((-10 + random(20)), 10))
        rct = (rect(pnt, pnt) + rect(-80, -320, 80, 40))
        gtrect = (rect(((rnd - 1) * 160), 0, (rnd * 160), 360) + rect(1, 0, 1, 0))
        if tb(flp):
            rct = vertfliprect(rct)
        layer(lr).copypixels(member("foliageGraf3"), rct, gtrect, D({"color": G.colr, "ink": 36}))
        copypixelstorooteffectcolor(G.gdLayer, lr, rct, "foliageGrad3", gtrect, 0.5)
    G.gEffectProps.listpos = (G.gEffectProps.listpos + 1)
    if G.gEffectProps.listpos > G.gEffectProps.list.count:
        l = L([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28])
        l2 = L([])
        for a in span(1, 28):
            val = l[random(l.count)]
            l2.add(val)
            l.deleteone(val)
        G.gEffectProps = D({"list": l2, "listpos": 1})


def lb_applymistletoe(q=None, c=None):
    q2 = None
    c2 = None
    lr = None
    layer_ = None
    rnd = None
    flp = None
    pnt = None
    rct = None
    gtrect = None
    l = None
    l2 = None
    a = None
    val = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    lr = 1
    case21 = low(G.lrSup)
    if case21 == "all":
        layer_ = random(3)
    elif case21 == "1":
        layer_ = 1
    elif case21 == "2":
        layer_ = 2
    elif case21 == "3":
        layer_ = 3
    elif case21 == "1:st and 2:nd":
        layer_ = random(2)
    elif case21 == "2:nd and 3:rd":
        layer_ = (random(2) + 1)
    else:
        layer_ = random(3)
    lr = ((((layer_ - 1) * 10) + random(9)) - 1)
    if not afamvlvledit(P(q2, c2), layer_):
        rnd = G.gEffectProps.list[G.gEffectProps.listpos]
        flp = (random(2) - 1)
        pnt = (givemiddleoftile(P(q, c)) + P((-10 + random(20)), 10))
        rct = (rect(pnt, pnt) + rect(-80, -320, 80, 40))
        gtrect = (rect(((rnd - 1) * 160), 0, (rnd * 160), 360) + rect(1, 0, 1, 0))
        if tb(flp):
            rct = vertfliprect(rct)
        layer(lr).copypixels(member("mistletoeGraf2"), rct, gtrect, D({"color": G.colr, "ink": 36}))
        copypixelstorooteffectcolor(G.gdLayer, lr, rct, "mistletoeGrad2", gtrect, 0.5)
    G.gEffectProps.listpos = (G.gEffectProps.listpos + 1)
    if G.gEffectProps.listpos > G.gEffectProps.list.count:
        l = L([1, 2, 3, 4, 5, 6])
        l2 = L([])
        for a in span(1, 6):
            val = l[random(l.count)]
            l2.add(val)
            l.deleteone(val)
        G.gEffectProps = D({"list": l2, "listpos": 1})


def lb_applyhighfern(q=None, c=None):
    q2 = None
    c2 = None
    lr = None
    layer_ = None
    rnd = None
    flp = None
    pnt = None
    rct = None
    gtrect = None
    l = None
    l2 = None
    a = None
    val = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    lr = 1
    case22 = low(G.lrSup)
    if case22 == "all":
        layer_ = random(3)
    elif case22 == "1":
        layer_ = 1
    elif case22 == "2":
        layer_ = 2
    elif case22 == "3":
        layer_ = 3
    elif case22 == "1:st and 2:nd":
        layer_ = random(2)
    elif case22 == "2:nd and 3:rd":
        layer_ = (random(2) + 1)
    else:
        layer_ = random(3)
    lr = ((((layer_ - 1) * 10) + random(9)) - 1)
    if not afamvlvledit(P(q2, c2), layer_):
        rnd = G.gEffectProps.list[G.gEffectProps.listpos]
        flp = (random(2) - 1)
        pnt = (givemiddleoftile(P(q, c)) + P((-10 + random(20)), 10))
        rct = (rect(pnt, pnt) + rect(-40, -160, 40, 20))
        gtrect = (rect(((rnd - 1) * 80), 0, (rnd * 80), 180) + rect(1, 0, 1, 0))
        if tb(flp):
            rct = vertfliprect(rct)
        layer(lr).copypixels(member("highFernGraf"), rct, gtrect, D({"color": G.colr, "ink": 36}))
        copypixelstorooteffectcolor(G.gdLayer, lr, rct, "highFernGrad3", gtrect, 0.5)
    G.gEffectProps.listpos = (G.gEffectProps.listpos + 1)
    if G.gEffectProps.listpos > G.gEffectProps.list.count:
        l = L([1, 2])
        l2 = L([])
        for a in span(1, 2):
            val = l[random(l.count)]
            l2.add(val)
            l.deleteone(val)
        G.gEffectProps = D({"list": l2, "listpos": 1})


def lb_applyhighgrass(q=None, c=None):
    q2 = None
    c2 = None
    lr = None
    layer_ = None
    rnd = None
    flp = None
    pnt = None
    rct = None
    gtrect = None
    l = None
    l2 = None
    a = None
    val = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    lr = 1
    case23 = low(G.lrSup)
    if case23 == "all":
        layer_ = random(3)
    elif case23 == "1":
        layer_ = 1
    elif case23 == "2":
        layer_ = 2
    elif case23 == "3":
        layer_ = 3
    elif case23 == "1:st and 2:nd":
        layer_ = random(2)
    elif case23 == "2:nd and 3:rd":
        layer_ = (random(2) + 1)
    else:
        layer_ = random(3)
    lr = ((((layer_ - 1) * 10) + random(9)) - 1)
    if not afamvlvledit(P(q2, c2), layer_):
        rnd = G.gEffectProps.list[G.gEffectProps.listpos]
        flp = (random(2) - 1)
        pnt = (givemiddleoftile(P(q, c)) + P((-10 + random(20)), 10))
        rct = (rect(pnt, pnt) + rect(-40, -160, 40, 20))
        gtrect = (rect(((rnd - 1) * 80), 0, (rnd * 80), 180) + rect(1, 0, 1, 0))
        if tb(flp):
            rct = vertfliprect(rct)
        layer(lr).copypixels(member("highGrassGraf"), rct, gtrect, D({"color": G.colr, "ink": 36}))
        copypixelstorooteffectcolor(G.gdLayer, lr, rct, "highGrassGrad3", gtrect, 0.5)
    G.gEffectProps.listpos = (G.gEffectProps.listpos + 1)
    if G.gEffectProps.listpos > G.gEffectProps.list.count:
        l = L([1, 2, 3, 4])
        l2 = L([])
        for a in span(1, 4):
            val = l[random(l.count)]
            l2.add(val)
            l.deleteone(val)
        G.gEffectProps = D({"list": l2, "listpos": 1})


def lb_applysmallsprings(q=None, c=None):
    q2 = None
    c2 = None
    lr = None
    layer_ = None
    rnd = None
    flp = None
    pnt = None
    rct = None
    gtrect = None
    l = None
    l2 = None
    a = None
    val = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    lr = 1
    case24 = low(G.lrSup)
    if case24 == "all":
        layer_ = random(3)
    elif case24 == "1":
        layer_ = 1
    elif case24 == "2":
        layer_ = 2
    elif case24 == "3":
        layer_ = 3
    elif case24 == "1:st and 2:nd":
        layer_ = random(2)
    elif case24 == "2:nd and 3:rd":
        layer_ = (random(2) + 1)
    else:
        layer_ = random(3)
    lr = ((((layer_ - 1) * 10) + random(9)) - 1)
    if not afamvlvledit(P(q2, c2), layer_):
        rnd = G.gEffectProps.list[G.gEffectProps.listpos]
        flp = (random(2) - 1)
        pnt = (givemiddleoftile(P(q, c)) + P((-10 + random(20)), 10))
        rct = (rect(pnt, pnt) + rect(-40, -160, 40, 20))
        gtrect = (rect(((rnd - 1) * 80), 0, (rnd * 80), 180) + rect(1, 0, 1, 0))
        if tb(flp):
            rct = vertfliprect(rct)
        layer(lr).copypixels(member("smallSpringsGraf"), rct, gtrect, D({"color": G.colr, "ink": 36}))
        copypixelstorooteffectcolor(G.gdLayer, lr, rct, "smallSpringsGrad", gtrect, 0.5)
    G.gEffectProps.listpos = (G.gEffectProps.listpos + 1)
    if G.gEffectProps.listpos > G.gEffectProps.list.count:
        l = L([1, 2, 3, 4, 5, 6, 7])
        l2 = L([])
        for a in span(1, 7):
            val = l[random(l.count)]
            l2.add(val)
            l.deleteone(val)
        G.gEffectProps = D({"list": l2, "listpos": 1})


def addy_applyripcords(q=None, c=None):
    q2 = None
    c2 = None
    lr = None
    dmax = None
    dmin = None
    midpoint = None
    qd = None
    plantangle = None
    points = None
    repeatflag = None
    plantoffset = None
    zigzagcounter = None
    stemvariation = None
    layer_ = None
    totaldist = None
    totali = None
    i2 = None
    thicknessamp = None
    maxthickness = None
    i = None
    dist = None
    percent = None
    totalpercent = None
    thickness = None
    qd2 = None
    qd3 = None
    ripcordrandom = None
    ripcordqd = None
    ripcordintensity = None
    thickness2 = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    case1 = low(G.lrSup)
    if case1 == "all":
        lr = random(3)
    elif case1 == "1":
        lr = 1
    elif case1 == "2":
        lr = 2
    elif case1 == "3":
        lr = 3
    elif case1 == "1:st and 2:nd":
        lr = random(2)
    elif case1 == "2:nd and 3:rd":
        lr = (random(2) + 1)
    else:
        lr = random(3)
    dmax = ((lr * 10) - 1)
    dmin = ((lr * 10) - 9)
    if not kind(q2, c2, lr):
        midpoint = givemiddleoftile(P(q, c))
        midpoint = (midpoint + P(lerp(-10, 10, (tofloat(random(100)) / 100)), lerp(-10, 10, (tofloat(random(100)) / 100))))
        qd = midpoint
        plantangle = lerp(160, 200, (tofloat(random(100)) / 100))
        points = L([])
        points.add(midpoint)
        repeatflag = 1
        plantoffset = lerp(10, 20, (tofloat(random(100)) / 100))
        zigzagcounter = toint(lerp(5, 10, (tofloat(random(100)) / 100)))
        while repeatflag == 1:
            qd = (qd + degtovecfac2(plantangle, plantoffset, plantoffset))
            points.add(qd)
            if zigzagcounter > 1:
                if plantangle > 180:
                    plantangle = (plantangle - lerp(90, 130, (tofloat(random(100)) / 100)))
                else:
                    plantangle = (plantangle + lerp(90, 130, (tofloat(random(100)) / 100)))
                plantoffset = lerp(25, 40, (tofloat(random(100)) / 100))
            elif zigzagcounter == 1:
                if plantangle > 180:
                    plantangle = (plantangle - lerp(40, 90, (tofloat(random(100)) / 100)))
                else:
                    plantangle = (plantangle + lerp(40, 90, (tofloat(random(100)) / 100)))
                plantoffset = lerp(15, 25, (tofloat(random(100)) / 100))
            else:
                stemvariation = (tofloat(random(100)) / 100)
                if random(2) == 1:
                    plantangle = lerp(180, 220, (stemvariation * stemvariation))
                else:
                    plantangle = lerp(180, 140, (stemvariation * stemvariation))
                plantoffset = lerp(10, 20, (tofloat(random(100)) / 100))
            if not withinboundsoflevel((givegridpos(qd) + G.gRenderCameraTilePos)):
                if tb(G.skyRootsFix):
                    return
                repeatflag = 0
            if afamvlvledit((givegridpos(qd) + G.gRenderCameraTilePos), lr) == 1:
                repeatflag = 0
            zigzagcounter = (zigzagcounter - 1)
        layer_ = toint(lerp(dmin, dmax, (tofloat(random(100)) / 100)))
        if layer_ == 5:
            layer_ = (layer_ + 1)
        if layer_ < 5:
            if random(2) == 2:
                return
        totaldist = 0
        totali = 0
        for i2 in span(1, points.count):
            if i2 > 1:
                totaldist = (totaldist + lsqrt((power((points[i2].locv - points[(i2 - 1)].locv), 2) + power((points[i2].loch - points[(i2 - 1)].loch), 2))))
        thicknessamp = (1 + random(3))
        maxthickness = lerp(5, 13, div(((thicknessamp * div(restrict(totaldist, 100, 400), 4)) + tofloat(random(100))), (thicknessamp + 1)))
        if totaldist < 100:
            return
        for i in span(1, points.count):
            if i > 1:
                dist = lsqrt((power((points[i].locv - points[(i - 1)].locv), 2) + power((points[i].loch - points[(i - 1)].loch), 2)))
                for i2 in span(1, dist):
                    percent = (tofloat(i2) / dist)
                    totalpercent = (tofloat(totali) / totaldist)
                    thickness = lerp(2, maxthickness, (totalpercent * totalpercent))
                    qd = lerppnt(points[(i - 1)], points[i], percent)
                    qd2 = rect((qd.loch - thickness), (qd.locv - thickness), (qd.loch + thickness), (qd.locv + thickness))
                    if (i == 2) & (i2 == 2):
                        qd3 = rect(-16, -24, 16, 0)
                        qd3 = rotaterectaroundpoint(qd3, qd, lerp(-20, 20, (tofloat(random(100)) / 100)))
                        ripcordrandom = random(4)
                        ripcordqd = (rect(((ripcordrandom - 1) * 32), 0, (ripcordrandom * 32), 24) + rect(1, 0, 1, 0))
                        layer(layer_).copypixels(member("RipcordGraf"), qd3, ripcordqd, D({"color": G.colr, "ink": 36}))
                        copypixelstoeffectcolor(G.gdLayer, layer_, qd3, "RipcordGrad", ripcordqd, 0.5, 1)
                    layer(layer_).copypixels(member("blob"), qd2, member("blob").rect, D({"color": G.colr, "ink": 36}))
                    ripcordintensity = lerp(0.25, 0, totalpercent)
                    thickness2 = (thickness * 2)
                    qd2 = rect((qd.loch - thickness2), (qd.locv - thickness2), (qd.loch + thickness2), (qd.locv + thickness2))
                    copypixelstoeffectcolor(G.gdLayer, layer_, qd2, "softBrush1", rect(0, 0, 15, 16), 0.5, ripcordintensity)
                    if thickness > 6:
                        thickness = (thickness * 0.6)
                        qd2 = rect((qd.loch - thickness), (qd.locv - thickness), (qd.loch + thickness), (qd.locv + thickness))
                        layer(restrict((layer_ - 1), dmin, dmax)).copypixels(member("blob"), qd2, member("blob").rect, D({"color": G.colr, "ink": 36}))
                        thickness2 = (thickness * 2)
                        qd2 = rect((qd.loch - thickness2), (qd.locv - thickness2), (qd.loch + thickness2), (qd.locv + thickness2))
                        copypixelstoeffectcolor(G.gdLayer, restrict((layer_ - 1), dmin, dmax), qd2, "softBrush1", rect(0, 0, 15, 16), 0.5, (ripcordintensity * 0.7))
                    totali = (totali + 1)


def addy_applyspudbuds(q=None, c=None):
    q2 = None
    c2 = None
    lr = None
    dmax = None
    dmin = None
    frondsize = None
    frondcl = None
    frondweight = None
    plantangle = None
    frondangle = None
    rootpoint = None
    midpoint = None
    qd = None
    points = None
    repeatflag = None
    plantoffset = None
    plantwigglecounter = None
    plantwiggler = None
    wigglerrandom = None
    previousplantangle = None
    wiggledside = None
    wiggledsidebuffer = None
    rootangle = None
    layer_ = None
    totaldist = None
    totali = None
    i2 = None
    maxthickness = None
    i = None
    dist = None
    percent = None
    totalpercent = None
    thickness = None
    qd2 = None
    budstemintensity = None
    thickness2 = None
    frondrandomamp = None
    frondcount = None
    frondarticulation = None
    frondcountrepetition = None
    frondflag = None
    frondspacing = None
    frondclamp = None
    frondrandom = None
    qd3 = None
    frondqd = None
    rootamp = None
    rootoffset = None
    qd4 = None
    qd5 = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    case2 = low(G.lrSup)
    if case2 == "all":
        lr = random(3)
    elif case2 == "1":
        lr = 1
    elif case2 == "2":
        lr = 2
    elif case2 == "3":
        lr = 3
    elif case2 == "1:st and 2:nd":
        lr = random(2)
    elif case2 == "2:nd and 3:rd":
        lr = (random(2) + 1)
    else:
        lr = random(3)
    dmax = ((lr * 10) - 1)
    dmin = ((lr * 10) - 9)
    case3 = low(G.frondSz)
    if case3 == "n":
        frondsize = 0
    elif case3 == "s":
        frondsize = 1
    elif case3 == "l":
        frondsize = 2
    else:
        frondsize = 1
    case4 = low(G.gdFrondLayer)
    if case4 == "a":
        frondcl = color(150, 0, 150)
    elif case4 == "b":
        frondcl = color(0, 150, 150)
    else:
        frondcl = color(0, 0, 255)
    if not kind(q2, c2, lr):
        frondweight = frondsize
        if frondweight == 1:
            frondweight = (lerp(frondweight, 0, (tofloat(random(100)) / 100)) * 45)
        elif frondweight == 2:
            frondweight = (lerp(frondweight, 0, power((tofloat(random(100)) / 100), 2)) * 45)
        plantangle = lerp((180 - frondweight), (180 + frondweight), (tofloat(random(100)) / 100))
        frondangle = plantangle
        rootpoint = P(0.0, 0.0)
        midpoint = givemiddleoftile(P(q, c))
        midpoint = (midpoint + P(lerp(-10, 10, (tofloat(random(100)) / 100)), lerp(-10, 10, (tofloat(random(100)) / 100))))
        qd = midpoint
        points = L([])
        points.add(midpoint)
        repeatflag = 1
        plantoffset = lerp(5, 10, (tofloat(random(100)) / 100))
        plantwigglecounter = 0
        plantwiggler = 0
        wigglerrandom = (random(3) + 2)
        previousplantangle = plantangle
        wiggledside = 0
        wiggledsidebuffer = 0
        while repeatflag == 1:
            qd = (qd + degtovecfac2(plantangle, plantoffset, plantoffset))
            points.add(qd)
            if (plantwigglecounter > 5) & (plantwiggler > 0):
                plantwiggler = (plantwiggler + 1)
                if plantwiggler > wigglerrandom:
                    plantwiggler = 0
                    wiggledside = wiggledsidebuffer
                if wiggledside == 1:
                    plantangle = div(((plantangle * 2) + lerp(120, 90, restrict((div(plantwiggler, 10) + (tofloat(random(100)) / 100)), 0, 1))), 3)
                    wiggledsidebuffer = 2
                elif wiggledside == 2:
                    plantangle = div(((plantangle * 2) + lerp(240, 270, restrict((div(plantwiggler, 10) + (tofloat(random(100)) / 100)), 0, 1))), 3)
                    wiggledsidebuffer = 1
                else:
                    if previousplantangle > 180:
                        plantangle = div(((plantangle * 2) + lerp(240, 270, restrict((div(plantwiggler, 10) + (tofloat(random(100)) / 100)), 0, 1))), 3)
                        wiggledsidebuffer = 1
                    else:
                        plantangle = div(((plantangle * 2) + lerp(120, 90, restrict((div(plantwiggler, 10) + (tofloat(random(100)) / 100)), 0, 1))), 3)
                        wiggledsidebuffer = 2
            elif (plantwigglecounter > 5) & (not plantwiggler):
                plantwiggler = restrict((random(4) - 3), 0, 1)
                plantangle = div(((plantangle * 2) + lerp(160, 200, (tofloat(random(100)) / 100))), 3)
                previousplantangle = plantangle
            else:
                plantangle = div(((plantangle * 2) + lerp(160, 200, (tofloat(random(100)) / 100))), 3)
            if not withinboundsoflevel((givegridpos(qd) + G.gRenderCameraTilePos)):
                if tb(G.skyRootsFix):
                    return
                repeatflag = 0
            if afamvlvledit((givegridpos(qd) + G.gRenderCameraTilePos), lr) == 1:
                repeatflag = 0
                rootpoint = points.getlast()
            plantwigglecounter = (plantwigglecounter + 1)
            rootangle = plantangle
        layer_ = toint(lerp(dmin, dmax, (tofloat(random(100)) / 100)))
        if layer_ == 5:
            layer_ = (layer_ + 1)
        if layer_ < 5:
            if random(2) == 2:
                return
        totaldist = 0
        totali = 0
        for i2 in span(1, points.count):
            if i2 > 1:
                totaldist = (totaldist + lsqrt((power((points[i2].locv - points[(i2 - 1)].locv), 2) + power((points[i2].loch - points[(i2 - 1)].loch), 2))))
        maxthickness = lerp(2, (2.5 + frondsize), (tofloat(random(100)) / 100))
        if totaldist < 40:
            return
        for i in span(1, points.count):
            if i > 1:
                dist = lsqrt((power((points[i].locv - points[(i - 1)].locv), 2) + power((points[i].loch - points[(i - 1)].loch), 2)))
                for i2 in span(1, dist):
                    percent = (tofloat(i2) / dist)
                    totalpercent = (tofloat(totali) / totaldist)
                    thickness = lerp(1, maxthickness, totalpercent)
                    qd = lerppnt(points[(i - 1)], points[i], percent)
                    qd2 = rect((qd.loch - thickness), (qd.locv - thickness), (qd.loch + thickness), (qd.locv + thickness))
                    layer(layer_).copypixels(member("blob"), qd2, member("blob").rect, D({"color": G.colr, "ink": 36}))
                    budstemintensity = lerp(0, 0.25, (1 - (totalpercent * totalpercent)))
                    thickness2 = (thickness * 2)
                    qd2 = rect((qd.loch - thickness2), (qd.locv - thickness2), (qd.loch + thickness2), (qd.locv + thickness2))
                    copypixelstoeffectcolor(G.gdLayer, layer_, qd2, "softBrush1", rect(0, 0, 15, 16), 0.5, budstemintensity)
                    if ((i == 2) & (i2 == 2)) & (frondsize > 0):
                        if totaldist > 220:
                            frondrandomamp = 2
                        elif totaldist > 200:
                            frondrandomamp = 1
                        elif totaldist > 180:
                            frondrandomamp = 0
                        elif totaldist > 160:
                            frondrandomamp = -1
                        else:
                            if random(2) == 1:
                                frondrandomamp = -2
                            else:
                                frondrandomamp = -1
                        if (frondsize == 2) & (random(15) == 15):
                            frondcount = restrict((((frondrandomamp + frondsize) + 4) + random(3)), 0, 14)
                        elif frondsize == 1:
                            frondcount = restrict(((frondrandomamp + frondsize) + (random(2) - 1)), 0, 7)
                        else:
                            frondcount = restrict(((frondrandomamp + frondsize) + 1), 0, 7)
                        frondarticulation = lerp(((-frondsize) * 10), (frondsize * 10), (tofloat(random(100)) / 100))
                        frondcountrepetition = frondcount
                        frondflag = 1
                        frondspacing = lerp((5 + restrict((frondcount * 3), 0, 20)), (40 - restrict(frondcount, 0, 10)), (tofloat(random(100)) / 100))
                        if frondcount > 3:
                            frondclamp = 4
                        else:
                            frondclamp = 0
                        while frondflag == 1:
                            if frondcount > 0:
                                if (frondcountrepetition == 1) & (frondcount > 3):
                                    frondclamp = 4
                                if frondsize == 1:
                                    frondrandom = ((random(4) + 2) + frondrandomamp)
                                else:
                                    frondrandom = (((random(4) + 6) + frondrandomamp) - frondclamp)
                                qd3 = rect(-7, -40, 7, 0)
                                qd3 = rotaterectaroundpoint(qd3, qd, mod((((frondangle + 180) + (frondspacing * frondcountrepetition)) - (frondspacing * div(frondcount, 2))), 360))
                                frondqd = (rect(((frondrandom - 1) * 15), 0, (frondrandom * 15), 40) + rect(1, 0, 1, 0))
                                layer(layer_).copypixels(member("SpudBudFrondGraf"), qd3, frondqd, D({"color": G.colrFrond, "ink": 36}))
                                copypixelstoeffectcolor(G.gdFrondLayer, layer_, qd3, "SpudBudFrondGrad", frondqd, 0.5, (1 - lerp(0, 0.2, (tofloat(random(100)) / 100))))
                                frondclamp = 0
                                frondcountrepetition = (frondcountrepetition - 1)
                                if frondcountrepetition < 1:
                                    frondflag = 0
                            else:
                                frondflag = 0
                        rootamp = restrict((maxthickness - 4), -4, 4)
                        rootoffset = random(7)
                        qd4 = rect((-8 - rootamp), ((-5 - rootoffset) - rootamp), (8 + rootamp), ((15 - rootoffset) + rootamp))
                        qd4 = rotaterectaroundpoint(qd4, rootpoint, rootangle)
                        layer(layer_).copypixels(member("blob"), qd4, member("blob").rect, D({"color": G.colr, "ink": 36}))
                        copypixelstoeffectcolor(G.gdLayer, layer_, qd4, "softBrush1", rect(0, 0, 15, 16), 0.5, (budstemintensity * 0.5))
                        if totaldist > 150:
                            thickness = (thickness + lerp(1, 2, (tofloat(random(100)) / 100)))
                            qd5 = rect(restrict(((-8 + thickness) - rootamp), -40, 0), restrict((((-5 - rootoffset) + thickness) - rootamp), -40, 0), restrict(((8 - thickness) + rootamp), 0, 40), restrict((((15 - rootoffset) - thickness) + rootamp), 0, 40))
                            qd5 = rotaterectaroundpoint(qd5, rootpoint, rootangle)
                            layer(restrict((layer_ - 1), dmin, dmax)).copypixels(member("blob"), qd5, member("blob").rect, D({"color": G.colr, "ink": 36}))
                            thickness2 = div(thickness, 4)
                            qd5 = rect(restrict(((-8 + thickness2) - rootamp), -40, 0), restrict((((-5 - rootoffset) + thickness2) - rootamp), -40, 0), restrict(((8 - thickness2) + rootamp), 0, 40), restrict((((15 - rootoffset) - thickness2) + rootamp), 0, 40))
                            qd5 = rotaterectaroundpoint(qd5, rootpoint, rootangle)
                            copypixelstoeffectcolor(G.gdLayer, restrict((layer_ - 1), dmin, dmax), qd5, "softBrush1", rect(0, 0, 15, 16), 0.5, (budstemintensity * 0.4))
                    totali = (totali + 1)


def addy_applycrossroses(q=None, c=None):
    q2 = None
    c2 = None
    lr = None
    dmax = None
    dmin = None
    midpoint = None
    qd = None
    plantangle = None
    points = None
    repeatflag = None
    plantoffset = None
    plantbender = None
    plantbias = None
    layer_ = None
    totaldist = None
    totali = None
    i2 = None
    maxthickness = None
    i = None
    dist = None
    percent = None
    totalpercent = None
    thickness = None
    thickness2 = None
    thickness3 = None
    effectintensity = None
    intensity = None
    qd2 = None
    crossthornrandom = None
    thornparentqd = None
    thornqd = None
    qd3 = None
    crossrosepetalsize = None
    crossroserandom = None
    crossroseqd = None
    layerjump = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    case5 = low(G.lrSup)
    if case5 == "all":
        lr = random(3)
    elif case5 == "1":
        lr = 1
    elif case5 == "2":
        lr = 2
    elif case5 == "3":
        lr = 3
    elif case5 == "1:st and 2:nd":
        lr = random(2)
    elif case5 == "2:nd and 3:rd":
        lr = (random(2) + 1)
    else:
        lr = random(3)
    dmax = ((lr * 10) - 1)
    dmin = ((lr * 10) - 9)
    if not kind(q2, c2, lr):
        midpoint = givemiddleoftile(P(q, c))
        midpoint = (midpoint + P(lerp(-10, 10, (tofloat(random(100)) / 100)), lerp(-10, 10, (tofloat(random(100)) / 100))))
        qd = midpoint
        plantangle = lerp(120, 240, (tofloat(random(100)) / 100))
        points = L([])
        points.add(midpoint)
        repeatflag = 1
        plantoffset = lerp(10, 20, (tofloat(random(100)) / 100))
        plantbender = 0
        plantbias = lerp(155, 205, (tofloat(random(100)) / 100))
        while repeatflag == 1:
            qd = (qd + degtovecfac2(plantangle, plantoffset, plantoffset))
            points.add(qd)
            if (plantbender < 4) & (random(2) == 1):
                plantangle = mod((plantangle + lerp(-2, 2, (tofloat(random(100)) / 100))), 360)
                plantoffset = lerp(5, 10, (tofloat(random(100)) / 100))
                plantbender = (plantbender + 1)
            else:
                if random(6) == 1:
                    if (plantbias - plantangle) > 0:
                        plantangle = mod((plantangle - lerp(80, 110, (tofloat(random(100)) / 100))), 360)
                    else:
                        plantangle = mod((plantangle + lerp(80, 110, (tofloat(random(100)) / 100))), 360)
                else:
                    if random(3) > 1:
                        if plantangle > plantbias:
                            plantangle = mod((plantangle - lerp(80, 110, (tofloat(random(100)) / 100))), 360)
                        else:
                            plantangle = mod((plantangle + lerp(80, 110, (tofloat(random(100)) / 100))), 360)
                    else:
                        plantangle = lerp(160, 200, (tofloat(random(100)) / 100))
                plantoffset = lerp(10, 20, (tofloat(random(100)) / 100))
                plantbender = 0
            if not withinboundsoflevel((givegridpos(qd) + G.gRenderCameraTilePos)):
                if tb(G.skyRootsFix):
                    return
                repeatflag = 0
            if afamvlvledit((givegridpos(qd) + G.gRenderCameraTilePos), lr) == 1:
                repeatflag = 0
        layer_ = toint(lerp(dmin, dmax, (tofloat(random(100)) / 100)))
        if layer_ == 5:
            layer_ = (layer_ + 1)
        if layer_ < 5:
            if random(3) == 3:
                return
        totaldist = 0
        totali = 0
        for i2 in span(1, points.count):
            if i2 > 1:
                totaldist = (totaldist + lsqrt((power((points[i2].locv - points[(i2 - 1)].locv), 2) + power((points[i2].loch - points[(i2 - 1)].loch), 2))))
        maxthickness = lerp((2 + div(amount(q2, c2), 100)), ((2 + div(amount(q2, c2), 25)) + restrict(div(totaldist, 500), 1, 4)), (tofloat(random(100)) / 100))
        if totaldist < 20:
            return
        for i in span(1, points.count):
            if i > 1:
                dist = lsqrt((power((points[i].locv - points[(i - 1)].locv), 2) + power((points[i].loch - points[(i - 1)].loch), 2)))
                for i2 in span(1, dist):
                    percent = (tofloat(i2) / dist)
                    totalpercent = (tofloat(totali) / totaldist)
                    thickness = lerp((1 + div(amount(q2, c2), 100)), maxthickness, (totalpercent * totalpercent))
                    thickness2 = (thickness * 2)
                    thickness3 = lerp((1 + div(amount(q2, c2), 100)), (maxthickness * 2), totalpercent)
                    effectintensity = div(div(amount(q2, c2), 100), 4)
                    intensity = lerp(0, (0.7 - effectintensity), ((1 - totalpercent) * (1 - totalpercent)))
                    qd = lerppnt(points[(i - 1)], points[i], percent)
                    qd2 = rect((qd.loch - thickness), (qd.locv - thickness), (qd.loch + thickness), (qd.locv + thickness))
                    if i2 == 2:
                        crossthornrandom = random(4)
                        thornparentqd = rect((-2.5 - thickness3), (-2.5 - thickness3), (2.5 + thickness3), (2.5 + thickness3))
                        thornparentqd = rotaterectaroundpoint(thornparentqd, P(points[i].loch, points[i].locv), lerp(0, 359, (tofloat(random(100)) / 100)))
                        thornqd = (rect(((crossthornrandom - 1) * 15), 0, (crossthornrandom * 15), 15) + rect(1, 0, 1, 0))
                        layer(layer_).copypixels(member("CrossRoseThornGraf"), thornparentqd, thornqd, D({"color": G.colr, "ink": 36}))
                        copypixelstoeffectcolor(G.gdLayer, layer_, thornparentqd, "CrossRoseThornGraf", thornqd, 0.5, intensity)
                    layer(layer_).copypixels(member("blob"), qd2, member("blob").rect, D({"color": G.colr, "ink": 36}))
                    qd2 = rect((qd.loch - thickness2), (qd.locv - thickness2), (qd.loch + thickness2), (qd.locv + thickness2))
                    copypixelstoeffectcolor(G.gdLayer, layer_, qd2, "softBrush1", rect(0, 0, 15, 16), 0.5, intensity)
                    if (i == 2) & (i2 == 2):
                        qd3 = rect(-15.5, -15.5, 15.5, 15.5)
                        qd3 = rotaterectaroundpoint(qd3, qd, lerp(-20, 20, (tofloat(random(100)) / 100)))
                        crossrosepetalsize = toint(restrict((tofloat(totaldist) / 250), 0, 6))
                        crossroserandom = restrict((random(3) + crossrosepetalsize), 1, 8)
                        crossroseqd = (rect(((crossroserandom - 1) * 31), 0, (crossroserandom * 31), 31) + rect(1, 0, 1, 0))
                        layerjump = (random(2) - 1)
                        layer(restrict((layer_ - layerjump), dmin, dmax)).copypixels(member("CrossRoseGraf"), qd3, crossroseqd, D({"color": G.colr, "ink": 36}))
                        copypixelstoeffectcolor(G.gdLayer, restrict((layer_ - layerjump), dmin, dmax), qd3, "CrossRoseGrad", crossroseqd, 0.5, (1 - (effectintensity * 2)))
                    totali = (totali + 1)


def addy_applysmokeweed(q=None, c=None):
    q2 = None
    c2 = None
    lr = None
    dmax = None
    dmin = None
    dmin2 = None
    midpoint = None
    qd = None
    plantangle = None
    initialplantangle = None
    points = None
    repeatflag = None
    plantoffset = None
    behaviourtimer = None
    behaviourwaitflag = None
    behaviourchooser = None
    needschoice = None
    behaviourpermittedlifetime = None
    plantbias = None
    curlbias = None
    curltightness = None
    layer_ = None
    totaldist = None
    totali = None
    i2 = None
    maxthickness = None
    bumpflag = None
    bumpiness = None
    lumprandomness = None
    lumprandomness2 = None
    i = None
    dist = None
    bumpamplitude = None
    percent = None
    totalpercent = None
    thickness = None
    qd2 = None
    plantlayer = None
    danglecontroller = None
    rimdanglers = None
    dangleheight = None
    danglepntoffset = None
    dangletilt = None
    exhaustparentingangle = None
    fixeddanglepnt = None
    dangleinversefixervalue = None
    danglelayermodification = None
    dangleheightiterations = None
    dangleoffset = None
    dangleparentqd = None
    danglerandom = None
    dangleqd = None
    exhaustheight = None
    exhausttilt = None
    exhaustheightiterations = None
    exhaustterminator = None
    exhaustlayering = None
    qd3 = None
    exhaustqd = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    case6 = low(G.lrSup)
    if case6 == "all":
        lr = random(3)
    elif case6 == "1":
        lr = 1
    elif case6 == "2":
        lr = 2
    elif case6 == "3":
        lr = 3
    elif case6 == "1:st and 2:nd":
        lr = random(2)
    elif case6 == "2:nd and 3:rd":
        lr = (random(2) + 1)
    else:
        lr = random(3)
    dmax = ((lr * 10) - 1)
    if lr == 1:
        dmin = ((lr * 10) - 4)
        dmin2 = ((lr * 10) - 9)
    else:
        dmin = ((lr * 10) - 9)
        dmin2 = ((lr * 10) - 9)
    if not kind(q2, c2, lr):
        midpoint = givemiddleoftile(P(q, c))
        midpoint = (midpoint + P(lerp(-5, 5, (tofloat(random(100)) / 100)), lerp(-10, 10, (tofloat(random(100)) / 100))))
        qd = midpoint
        plantangle = lerp(120, 240, (tofloat(random(100)) / 100))
        initialplantangle = plantangle
        points = L([])
        points.add(midpoint)
        repeatflag = 1
        plantoffset = lerp(5, 10, (tofloat(random(100)) / 100))
        behaviourtimer = (random(5) + 2)
        behaviourwaitflag = 1
        while repeatflag == 1:
            if (behaviourtimer < 1) & tb(behaviourwaitflag):
                behaviourchooser = restrict((random(4) - 1), 1, 4)
                behaviourwaitflag = 0
            if tb(behaviourwaitflag):
                qd = (qd + degtovecfac2(plantangle, plantoffset, plantoffset))
                points.add(qd)
                plantangle = div((plantangle + lerp(155, 205, (tofloat(random(100)) / 100))), 2)
                plantoffset = lerp(5, 10, (tofloat(random(100)) / 100))
                behaviourtimer = (behaviourtimer - 1)
                needschoice = 1
            else:
                if behaviourchooser == 3:
                    if tb(needschoice):
                        behaviourpermittedlifetime = (3 + random(6))
                        if plantangle > 180:
                            plantbias = (plantangle + mod(lerp(95, 140, (tofloat(random(100)) / 100)), 360))
                        else:
                            plantbias = (plantangle - mod(lerp(95, 140, (tofloat(random(100)) / 100)), 360))
                    if behaviourpermittedlifetime < (3 + behaviourtimer):
                        plantangle = div(((plantangle * ((1 + behaviourpermittedlifetime) - behaviourtimer)) + lerp(155, 205, (tofloat(random(100)) / 100))), ((2 + behaviourpermittedlifetime) - behaviourtimer))
                    else:
                        plantangle = (div(((plantangle * 3) + plantbias), 4) + mod(lerp(-10, 10, (tofloat(random(100)) / 100)), 360))
                    plantoffset = lerp(5, 8, (tofloat(random(100)) / 100))
                    qd = (qd + degtovecfac2(plantangle, plantoffset, plantoffset))
                    points.add(qd)
                    behaviourtimer = (behaviourtimer + 1)
                elif behaviourchooser == 2:
                    if tb(needschoice):
                        behaviourpermittedlifetime = (10 + random(4))
                        plantbias = plantangle
                        curlbias = random(2)
                        curltightness = (16 + random(16))
                    if curlbias == 1:
                        plantangle = (plantangle - lerp((curltightness - 6), (curltightness + 6), (tofloat(random(100)) / 100)))
                    else:
                        plantangle = (plantangle + lerp((curltightness - 6), (curltightness + 6), (tofloat(random(100)) / 100)))
                    plantoffset = lerp(3, 10, (tofloat(random(100)) / 100))
                    qd = (qd + degtovecfac2(plantangle, plantoffset, plantoffset))
                    points.add(qd)
                    if (plantangle > 340) | (plantangle < 20):
                        if random(2) == 1:
                            behaviourtimer = (behaviourtimer + 4)
                    behaviourtimer = (behaviourtimer + 1)
                else:
                    if tb(needschoice):
                        behaviourpermittedlifetime = (4 + random(5))
                    plantangle = lerp(0, 360, (tofloat(random(100)) / 100))
                    plantoffset = lerp(0, 0.5, (tofloat(random(100)) / 100))
                    qd = (qd + degtovecfac2(plantangle, plantoffset, plantoffset))
                    points.add(qd)
                    behaviourtimer = (behaviourtimer + 1)
                needschoice = 0
                if behaviourtimer > behaviourpermittedlifetime:
                    if behaviourchooser == 3:
                        behaviourtimer = restrict(behaviourtimer, 0, 7)
                    elif behaviourchooser == 2:
                        behaviourtimer = restrict(behaviourtimer, 0, 10)
                    else:
                        behaviourtimer = restrict(behaviourtimer, 0, 5)
                    behaviourchooser = 0
                    behaviourwaitflag = 1
            if not withinboundsoflevel((givegridpos(qd) + G.gRenderCameraTilePos)):
                if tb(G.skyRootsFix):
                    return
                repeatflag = 0
            if afamvlvledit((givegridpos(qd) + G.gRenderCameraTilePos), lr) == 1:
                repeatflag = 0
        layer_ = toint(lerp(dmin, dmax, (tofloat(random(100)) / 100)))
        totaldist = 0
        totali = 0
        for i2 in span(1, points.count):
            if i2 > 1:
                totaldist = (totaldist + lsqrt((power((points[i2].locv - points[(i2 - 1)].locv), 2) + power((points[i2].loch - points[(i2 - 1)].loch), 2))))
        maxthickness = lerp(15, 25, (tofloat(random(100)) / 100))
        bumpflag = 0
        bumpiness = 0
        lumprandomness = lerp(5, 20, (tofloat(random(100)) / 100))
        lumprandomness2 = lerp(10, 20, (tofloat(random(100)) / 100))
        if totaldist < 10:
            return
        for i in span(1, points.count):
            if i > 1:
                dist = lsqrt((power((points[i].locv - points[(i - 1)].locv), 2) + power((points[i].loch - points[(i - 1)].loch), 2)))
                for i2 in span(1, dist):
                    if i2 > 5:
                        if (random(20) == 1) & (not bumpflag):
                            bumpamplitude = ((random(6) * 2) + 7)
                            bumpflag = 1
                        if bumpflag > 0:
                            if bumpamplitude > div((bumpamplitude - 1), 2):
                                bumpiness = restrict((bumpiness + 1), 0, 100)
                                bumpamplitude = (bumpamplitude - 1)
                            else:
                                bumpiness = restrict((bumpiness - 1), 0, 100)
                                bumpamplitude = (bumpamplitude - 1)
                                if not bumpiness:
                                    bumpflag = 0
                    else:
                        bumpiness = 0
                    percent = (tofloat(i2) / dist)
                    totalpercent = (tofloat(totali) / totaldist)
                    thickness = ((lerp(7, (maxthickness + bumpiness), div((power((1 - ((4 * totalpercent) * (1 - totalpercent))), 2) + (totalpercent * totalpercent)), 2)) * 0.75) + (restrict((((sin((tofloat((1 - power(((4 * totalpercent) * (1 - totalpercent)), 2))) * restrict(div(totaldist, 65), 0, 50))) * 5) + (sin((tofloat(totalpercent) * lumprandomness)) * 5)) - (sin((tofloat(totalpercent) * lumprandomness2)) * 10)), 0, 1000) * 0.6))
                    qd = lerppnt(points[(i - 1)], points[i], percent)
                    qd2 = rect((qd.loch - thickness), (qd.locv - thickness), (qd.loch + thickness), (qd.locv + thickness))
                    plantlayer = toint(restrict((layer_ + (sin((tofloat(totalpercent) * restrict(div(totaldist, 50), 0, 20))) * 3)), dmin2, dmax))
                    layer(plantlayer).copypixels(member("smokeWeedStem"), qd2, member("smokeWeedStem").rect, D({"color": G.colr, "ink": 36}))
                    danglecontroller = 1
                    if thickness > 3:
                        qd2 = rect(((qd.loch - thickness) + 1), ((qd.locv - thickness) + 1), ((qd.loch + thickness) - 1), ((qd.locv + thickness) - 1))
                        layer(restrict((plantlayer - 1), dmin2, dmax)).copypixels(member("smokeWeedStem"), qd2, member("smokeWeedStem").rect, D({"color": G.colr, "ink": 36}))
                        danglecontroller = 2
                        if thickness > 7:
                            qd2 = rect(((qd.loch - thickness) + 5), ((qd.locv - thickness) + 5), ((qd.loch + thickness) - 5), ((qd.locv + thickness) - 5))
                            layer(restrict((plantlayer - 2), dmin2, dmax)).copypixels(member("smokeWeedStem"), qd2, member("smokeWeedStem").rect, D({"color": G.colr, "ink": 36}))
                            danglecontroller = 3
                            if thickness > 12:
                                qd2 = rect(((qd.loch - thickness) + 10), ((qd.locv - thickness) + 10), ((qd.loch + thickness) - 10), ((qd.locv + thickness) - 10))
                                layer(restrict((plantlayer - 3), dmin2, dmax)).copypixels(member("smokeWeedStem"), qd2, member("smokeWeedStem").rect, D({"color": G.colr, "ink": 36}))
                                danglecontroller = 4
                    if i2 == 2:
                        if i == 2:
                            rimdanglers = random(4)
                            while rimdanglers > 0:
                                dangleheight = random(2)
                                danglepntoffset = lerp(10, -10, (tofloat(random(100)) / 100))
                                dangletilt = div(((initialplantangle + (danglepntoffset * mod(3, 360))) + lerp(175, 185, (tofloat(random(100)) / 100))), 2)
                                exhaustparentingangle = ((-initialplantangle) + mod(180, 360))
                                fixeddanglepnt = rotatepntfromorigo(P(points[i].loch, (points[i].locv + 10)), P(points[i].loch, points[i].locv), exhaustparentingangle)
                                if danglepntoffset < 0:
                                    dangleinversefixervalue = 180
                                else:
                                    dangleinversefixervalue = 0
                                danglelayermodification = (random(2) - 1)
                                for dangleheightiterations in span(0, dangleheight):
                                    dangleoffset = toint(lerp(12, 23, (tofloat(random(100)) / 100)))
                                    dangleparentqd = rect(-6, (-23 - (dangleheightiterations * dangleoffset)), 6, (1 - (dangleheightiterations * dangleoffset)))
                                    dangleparentqd = rotaterectaroundpoint(dangleparentqd, rotatepntfromorigo(P(fixeddanglepnt.loch, (fixeddanglepnt.locv + danglepntoffset)), fixeddanglepnt, ((exhaustparentingangle + 90) + mod(dangleinversefixervalue, 360))), dangletilt)
                                    danglerandom = (random(4) + (dangleheightiterations * 2))
                                    dangleqd = (rect(((12 * danglerandom) - 12), 0, (12 * danglerandom), 24) + rect(1, 0, 1, 0))
                                    layer(restrict((((plantlayer - random(danglecontroller)) + 1) + danglelayermodification), dmin2, dmax)).copypixels(member("SmokeWeedDangleGraf"), dangleparentqd, dangleqd, D({"color": G.colr, "ink": 36}))
                                rimdanglers = (rimdanglers - 1)
                        elif random(3) == 1:
                            dangleheight = (random(2) - 1)
                            dangletilt = lerp(178, 182, (tofloat(random(100)) / 100))
                            for dangleheightiterations in span(0, dangleheight):
                                dangleoffset = toint(lerp(12, 23, (tofloat(random(100)) / 100)))
                                dangleparentqd = rect(-6, (-23 - (dangleheightiterations * dangleoffset)), 6, (1 - (dangleheightiterations * dangleoffset)))
                                dangleparentqd = rotaterectaroundpoint(dangleparentqd, P(points[i].loch, points[i].locv), dangletilt)
                                danglerandom = (random(4) + (dangleheightiterations * 4))
                                dangleqd = (rect(((12 * danglerandom) - 12), 0, (12 * danglerandom), 24) + rect(1, 0, 1, 0))
                                layer(restrict(((plantlayer - random(danglecontroller)) + 1), dmin2, dmax)).copypixels(member("SmokeWeedDangleGraf"), dangleparentqd, dangleqd, D({"color": G.colr, "ink": 36}))
                    if (i == 2) & (i2 == 2):
                        exhaustheight = (1 + random(3))
                        exhausttilt = (initialplantangle + mod(180, 360))
                        for exhaustheightiterations in span(0, exhaustheight):
                            exhaustterminator = 0
                            if not exhaustheightiterations:
                                exhaustterminator = 2
                            elif eq(exhaustheightiterations, exhaustheight):
                                exhaustterminator = 1
                            for exhaustlayering in span(-2, 3):
                                qd3 = rect(-20, (-21 - (exhaustheightiterations * 20)), 20, (0 - (exhaustheightiterations * 20)))
                                qd3 = rotaterectaroundpoint(qd3, qd, exhausttilt)
                                exhaustqd = (rect((0 + (40 * exhaustterminator)), (60 - (20 * restrict(exhaustlayering, 0, 3))), (40 + (40 * exhaustterminator)), (81 - (20 * restrict(exhaustlayering, 0, 3)))) + rect(1, 0, 1, 0))
                                layer(restrict(((layer_ - exhaustlayering) - 1), 1, dmax)).copypixels(member("SmokeWeedFlowerGraf"), qd3, exhaustqd, D({"ink": 36}))
                    totali = (totali + 1)


def addy_applymushroomcolony(q=None, c=None):
    q2 = None
    c2 = None
    layer_ = None
    dmax = None
    dmin = None
    sublayer = None
    groundpoint = None
    friendcount = None
    childcount = None
    colonycounter = None
    colonytilt = None
    colonyrandom = None
    colonysz = None
    qd = None
    qd2 = None
    layerrandom = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    case7 = low(G.lrSup)
    if case7 == "all":
        layer_ = random(3)
    elif case7 == "1":
        layer_ = 1
    elif case7 == "2":
        layer_ = 2
    elif case7 == "3":
        layer_ = 3
    elif case7 == "1:st and 2:nd":
        layer_ = random(2)
    elif case7 == "2:nd and 3:rd":
        layer_ = (random(2) + 1)
    else:
        layer_ = random(3)
    dmax = ((layer_ * 10) - 1)
    dmin = ((layer_ * 10) - 9)
    sublayer = (dmin + random(7))
    if not afamvlvledit(P(q2, c2), layer_):
        if afamvlvledit(P(q2, (c2 + 1)), layer_) == 1:
            groundpoint = givemiddleoftile(P(q, c))
            groundpoint = (groundpoint + P(lerp(-10, 10, (tofloat(random(100)) / 100)), 10))
            friendcount = (2 + random(3))
            childcount = toint(div(friendcount, (random(2) + 1)))
            for colonycounter in span(0, friendcount):
                colonytilt = lerp((-5 + ((colonycounter - div(friendcount, 2)) * 10)), (5 + ((colonycounter - div(friendcount, 2)) * 10)), (tofloat(random(100)) / 100))
                colonyrandom = random(10)
                colonysz = lerp(0.9, 1.5, (tofloat(random(100)) / 100))
                qd = rect((-35 * colonysz), (-56 * colonysz), (35 * colonysz), (4 * colonysz))
                qd = rotaterectaroundpoint(qd, groundpoint, colonytilt)
                if colonycounter < div(friendcount, 2):
                    qd = flipquadh(qd)
                qd2 = (rect(((colonyrandom - 1) * 70), 0, (colonyrandom * 70), 60) + rect(1, 0, 1, 0))
                layerrandom = (random(5) - 1)
                layer(restrict(((sublayer - 2) + layerrandom), dmin, dmax)).copypixels(member("MushroomColonyGraf"), qd, qd2, D({"color": G.colr, "ink": 36}))
                copypixelstoeffectcolor(G.gdLayer, restrict(((sublayer - 2) + layerrandom), dmin, dmax), qd, "MushroomColonyGrad", qd2, 0.5, restrict(div((lerp(0.7, 0.9, (tofloat(random(100)) / 100)) + colonysz), 2), 0, 1))


def april_applygraperoots(q=None, c=None, eftc=None):
    q2 = None
    c2 = None
    d = None
    lr = None
    quadstodraw = None
    mdpnt = None
    headpos = None
    pnt = None
    lftborder = None
    rgthborder = None
    grape = None
    layerd = None
    lstpos = None
    dir = None
    crossdir = None
    qd = None
    qdd = None
    grapegraf = None
    i = None
    pt = None
    rand = None
    grapesprite = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    case1 = low(G.lrSup)
    if case1 == "all":
        d = (random(30) - 1)
    elif case1 == "1":
        d = (random(10) - 1)
    elif case1 == "2":
        d = ((random(10) - 1) + 10)
    elif case1 == "3":
        d = ((random(10) - 1) + 20)
    elif case1 == "1:st and 2:nd":
        d = (random(20) - 1)
    elif case1 == "2:nd and 3:rd":
        d = ((random(20) - 1) + 10)
    else:
        d = (random(30) - 1)
    lr = ((1 + (d > 9)) + (d > 19))
    quadstodraw = L([])
    if not kind(q2, c2, lr):
        mdpnt = givemiddleoftile(P(q, c))
        headpos = (mdpnt + P((-11 + random(21)), (-11 + random(21))))
        pnt = P(headpos.loch, headpos.locv)
        lftborder = (mdpnt.loch - 10)
        rgthborder = (mdpnt.loch + 10)
        grape = L([])
        layerd = layer(d)
        while (pnt.locv + (G.gRenderCameraTilePos.locv * 20)) > -100:
            lstpos = pnt
            pnt = (pnt + (degtovec((-45 + random(90))) * (2 + random(6))))
            pnt.loch = restrict(pnt.loch, lftborder, rgthborder)
            dir = movetopoint(pnt, lstpos, 1.0)
            crossdir = givedirfor90degrtoline((-dir), dir)
            qd = L([(pnt - crossdir), (pnt + crossdir), (lstpos + crossdir), (lstpos - crossdir)])
            if tb(G.skyRootsFix):
                quadstodraw.add(qd)
            else:
                layerd.copypixels(G.DRPxl, qd, G.DRPxlRect, D({"color": color(255, 0, 0)}))
            if solidafamv((givegridpos(lstpos) + G.gRenderCameraTilePos), lr) == 1:
                break
            if tb(G.skyRootsFix) & (not withinboundsoflevel((givegridpos(lstpos) + G.gRenderCameraTilePos))):
                return
            if random(10) == 1:
                grape.append(pnt)
        if tb(G.skyRootsFix):
            for tmp_qdd in list(quadstodraw):
                qdd = tmp_qdd
                layerd.copypixels(G.DRPxl, qdd, G.DRPxlRect, D({"color": color(255, 0, 0)}))
        grapegraf = member("grapegraf")
        for i in span(1, grape.count):
            pt = grape[i]
            rand = random(4)
            if random(2) == 1:
                pt = (pt - P((6 - rand), 0))
            else:
                pt = (pt - P((-6 + rand), 0))
            qd = (rect(pt, pt) + rect(-6, -6, 6, 6))
            grapesprite = rect((12 * (rand - 1)), 0, ((12 * rand) - 1), 11)
            layerd.copypixels(grapegraf, qd, grapesprite, D({"color": G.colr, "ink": 36}))
            if i > (grape.count - 3):
                copypixelstoeffectcolor(G.gdLayer, d, qd, "grapegrad", grapesprite, 0.5, 0.1)
            else:
                copypixelstoeffectcolor(G.gdLayer, d, qd, "grapegrad", grapesprite, 0.5, (1 - (i / tofloat(grape.count))))


def april_applyhandgrowers(q=None, c=None, eftc=None):
    q2 = None
    c2 = None
    frontwall = None
    backwall = None
    d = None
    dmin = None
    dmax = None
    lr = None
    layerd = None
    mdpnt = None
    headpos = None
    pnt = None
    points = None
    t = None
    mog = None
    tlpos = None
    thickness = None
    lumpdir = None
    a = None
    intensitylerp = None
    thicknessl = None
    lumpqd = None
    rand = None
    lumpsprite = None
    thicknessl2 = None
    pnt2 = None
    qd = None
    qd2 = None
    i = None
    v = None
    startpnt = None
    endpnt = None
    ang = None
    tempendx = None
    tempendy = None
    midpnt = None
    widthpnt = None
    ctrl = None
    prevpnt = None
    depthdir = None
    depthamount = None
    depthlerp = None
    timepercent = None
    currentpnt = None
    pxlsize = None
    ang2 = None
    alongbez = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    frontwall = 0
    backwall = 29
    case2 = low(G.lrSup)
    if case2 == "all":
        d = (random(30) - 1)
        dmin = 1
        dmax = 29
    elif case2 == "1":
        d = (random(10) - 1)
        dmin = 1
        dmax = 9
    elif case2 == "2":
        d = ((random(10) - 1) + 10)
        dmin = 10
        dmax = 19
    elif case2 == "3":
        d = ((random(10) - 1) + 20)
        dmin = 20
        dmax = 29
    elif case2 == "1:st and 2:nd":
        d = (random(20) - 1)
        dmin = 1
        dmax = 19
    elif case2 == "2:nd and 3:rd":
        d = ((random(20) - 1) + 10)
        dmin = 20
        dmax = 29
    else:
        d = (random(30) - 1)
        dmin = 1
        dmax = 29
    lr = ((1 + (d > 9)) + (d > 19))
    if not kind(q2, c2, lr):
        layerd = layer(d)
        mdpnt = givemiddleoftile(P(q, c))
        headpos = (mdpnt + P((-11 + random(21)), (-11 + random(21))))
        pnt = P(headpos.loch, headpos.locv)
        points = L([])
        t = 0.0
        mog = 0
        while pnt.locv < 30000:
            mog = (mog + 1)
            pnt.locv = (pnt.locv + 1)
            pnt.loch = ((pnt.loch - 2) + random(3))
            points.add(P(pnt.loch, pnt.locv))
            tlpos = (givegridpos(P(pnt.loch, pnt.locv)) + G.gRenderCameraTilePos)
            if not tlpos.inside(rect(1, 1, (G.gLOprops.size.loch + 1), (G.gLOprops.size.locv + 1))):
                break
            elif solidafamv(tlpos, lr) == 1:
                break
        thickness = restrict(lerp(div(points.count, 5), 1, 0.8), 1, 80)
        lumpdir = random(2)
        if lumpdir == 2:
            lumpdir = -1
        if random(3) == 1:
            a = (div(points.count, 2) - random(div(points.count, 3)))
            a = toint(a)
            intensitylerp = lerp(80.0, 0.01, (a / tofloat(points.count)))
            intensitylerp = div(intensitylerp, 100)
            thicknessl = tofloat(restrict(lerp((thickness * 2), div(thickness, 2), (1 - power((1 - (a / tofloat(points.count))), 5))), 4, (thickness * 2)))
            lumpqd = P((points[a].loch + ((thicknessl * 2) * lumpdir)), points[a].locv)
            lumpqd = rect(lumpqd, lumpqd)
            rand = random(6)
            lumpsprite = rect((30 * (rand - 1)), 0, ((30 * rand) - 1), 29)
            layer(restrict(d, dmin, dmax)).copypixels(member("oglumpgraf"), (lumpqd + rect(((-thickness) * 2), ((-thickness) * 2), (thickness * 2), (thickness * 2))), lumpsprite, D({"color": G.colr, "ink": 36}))
            copypixelstoeffectcolor(G.gdLayer, restrict(d, dmin, dmax), (lumpqd + rect(((-thickness) * 2), ((-thickness) * 2), (thickness * 2), (thickness * 2))), "oglumpgrad", lumpsprite, 0.5, intensitylerp)
            layer(restrict((d - 1), dmin, dmax)).copypixels(member("oglumpgraf"), (lumpqd + rect((-thickness), (-thickness), thickness, thickness)), lumpsprite, D({"color": G.colr, "ink": 36}))
            copypixelstoeffectcolor(G.gdLayer, restrict((d - 1), dmin, dmax), (lumpqd + rect((-thickness), (-thickness), thickness, thickness)), "oglumpgrad", lumpsprite, 0.5, intensitylerp)
        for a in span(1, points.count):
            lerp((thickness * 2), div(thickness, 2), (1 - power((1 - (a / tofloat(points.count))), 5)))
            thicknessl = tofloat(restrict(lerp((thickness * 2), div(thickness, 2), (1 - power((1 - (a / tofloat(points.count))), 5))), 4, (thickness * 2)))
            thicknessl2 = restrict(div(thicknessl, 2), 1, (thicknessl * 2))
            intensitylerp = lerp(80.0, 0.01, (a / tofloat(points.count)))
            intensitylerp = div(intensitylerp, 100)
            pnt2 = points[a]
            qd = rect((pnt2 - thicknessl), (pnt2 + thicknessl))
            qd2 = rect((pnt2 - thicknessl2), (pnt2 + thicknessl2))
            layer(d).copypixels(member("blob"), qd, member("blob").rect, D({"color": G.colr, "ink": 36}))
            layer(restrict((d - 1), dmin, dmax)).copypixels(member("blob"), qd2, member("blob").rect, D({"color": G.colr, "ink": 36}))
            copypixelstoeffectcolor(G.gdLayer, d, (qd + rect((-thicknessl), (-thicknessl), thicknessl, thicknessl)), "softBrush1", member("softBrush1").rect, 0.5, intensitylerp)
            copypixelstoeffectcolor(G.gdLayer, restrict((d - 1), dmin, dmax), (qd2 + rect((-thicknessl2), (-thicknessl2), thicknessl2, thicknessl2)), "softBrush1", member("softBrush1").rect, 0.5, intensitylerp)
        i = 1
        v = restrict(div(mog, 10), 30, mog)
        mog = restrict(div(mog, 2), 45, div(mog, 2))
        startpnt = headpos
        for i in span(1, 5):
            endpnt = P(mog, 0)
            ang = (((i + 1) * pi) / 8.0)
            ang = (ang + pi)
            tempendx = endpnt.loch
            tempendy = endpnt.locv
            endpnt.loch = ((tempendx * cos(ang)) - (tempendy * sin(ang)))
            endpnt.locv = ((tempendy * cos(ang)) + (tempendx * sin(ang)))
            endpnt = (endpnt + startpnt)
            midpnt = lerpvector(startpnt, endpnt, 0.5)
            widthpnt = (amount(q2, c2) / 2.0)
            ctrl = P((midpnt.loch + (widthpnt * cos(ang))), midpnt.locv)
            prevpnt = P(0, 0)
            endpnt.locv = endpnt.locv
            endpnt.loch = (endpnt.loch + ((((-mog) / 2.0) + random(mog)) / 2.0))
            t = 0.0
            depthdir = 1
            depthamount = random(10)
            if random(2) == 1:
                depthdir = -1
            depthlerp = 0
            while t < v:
                timepercent = div(t, v)
                t = (t + 1)
                currentpnt = april_bezpoint(startpnt, endpnt, ctrl, timepercent)
                pxlsize = restrict(lerp(thickness, div(thickness, 2), tofloat(timepercent)), 4, thickness)
                if bool(t):
                    rand = random(6)
                    lumpsprite = rect((30 * (rand - 1)), 0, ((30 * rand) - 1), 29)
                    ang2 = lookatpoint(currentpnt, prevpnt)
                    alongbez = ((prevpnt + currentpnt) / 2.0)
                    alongbez = (rect(alongbez, alongbez) + rect((-pxlsize), (-pxlsize), pxlsize, pxlsize))
                    if (t < 0) | (t > 1):
                        depthlerp = (lerp(0, depthamount, tofloat(timepercent)) * depthdir)
                        layer(restrict((d + toint(depthlerp)), dmin, dmax)).copypixels(member("oglumpgraf"), alongbez, lumpsprite, D({"color": G.colr, "ink": 36}))
                intensitylerp = lerp(80.0, 0.01, timepercent)
                intensitylerp = div(intensitylerp, 100)
                if tofloat(timepercent) > 0.95:
                    layer(restrict((d + toint(depthlerp)), dmin, dmax)).copypixels(member("destructiveMeltDestroy"), (alongbez + rect((-pxlsize), (-pxlsize), pxlsize, pxlsize)), member("destructiveMeltDestroy").rect, D({"color": G.colr, "ink": 36}))
                    copypixelstoeffectcolor(G.gdLayer, restrict((d + toint(depthlerp)), dmin, dmax), (alongbez + rect((-thickness), (-thickness), thickness, thickness)), "softBrush1", member("softBrush1").rect, 0.5, 1)
                copypixelstoeffectcolor(G.gdLayer, restrict((d + toint(depthlerp)), dmin, dmax), alongbez, "blob", member("blob").rect, 0.5, intensitylerp)
                prevpnt = currentpnt


def april_applyspindle(q=None, c=None, eftc=None):
    q2 = None
    c2 = None
    lr = None
    dmin = None
    dmax = None
    currentlr = None
    dup = None
    ddn = None
    dlf = None
    drg = None
    mdpnt = None
    startbez = None
    headpos = None
    bezdir = None
    spindledic = None
    bezdic = None
    points = None
    currentpnt = None
    branch = None
    temppoints = None
    collisioncheck = None
    temppnt = None
    repeatcount = None
    i = None
    looparray = None
    a = None
    direc = None
    inv = None
    ini = None
    v = None
    t = None
    timepercent = None
    lerpintensity = None
    qd = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    case3 = low(G.lrSup)
    if case3 == "all":
        lr = random(3)
        dmin = 6
        dmax = 29
    elif case3 == "1":
        lr = 1
        dmin = 6
        dmax = 9
    elif case3 == "2":
        lr = 2
        dmin = 10
        dmax = 19
    elif case3 == "3":
        lr = 3
        dmin = 20
        dmax = 29
    elif case3 == "1:st and 2:nd":
        lr = random(2)
        dmin = 6
        dmax = 19
    elif case3 == "2:nd and 3:rd":
        lr = (random(2) + 1)
        dmin = 10
        dmax = 29
    else:
        lr = random(3)
        dmin = 6
        dmax = 29
    currentlr = ((((lr - 1) * 10) + random(9)) - 1)
    if not kind(q2, c2, lr):
        dup = (solidafamv(P(q2, (c2 - 1)), lr) == 1)
        ddn = (solidafamv(P(q2, (c2 + 1)), lr) == 1)
        dlf = (solidafamv(P((q2 - 1), c2), lr) == 1)
        drg = (solidafamv(P((q2 + 1), c2), lr) == 1)
        if (((dup == 1) | (ddn == 1)) | (dlf == 1)) | (drg == 1):
            mdpnt = givemiddleoftile(P(q, c))
            startbez = L([])
            if dup == 1:
                headpos = (mdpnt + P((random(21) - 11), -10))
                startbez = L([2, 3, 5, 6])
            if ddn == 1:
                headpos = (mdpnt + P((random(21) - 11), 10))
                startbez = L([1, 4, 7, 8])
            if dlf == 1:
                headpos = (mdpnt + P(-10, (random(21) - 11)))
                startbez = L([1, 2, 6, 7])
            if drg == 1:
                headpos = (mdpnt + P(10, (random(21) - 11)))
                startbez = L([3, 4, 5, 8])
            bezdir = startbez[random(startbez.count)]
            spindledic = L([L([1, 7, 2]), L([2, 3, 6]), L([3, 5, 4]), L([4, 8, 1]), L([5, 3, 6]), L([6, 2, 7]), L([7, 1, 8]), L([8, 4, 5])])
            bezdic = L([L([P(0, 0), P(0, -5), P(10, -10), P(5, -10)]), L([P(0, 0), P(5, 0), P(10, 10), P(10, 5)]), L([P(0, 0), P(0, 5), P(-10, 10), P(-5, 10)]), L([P(0, 0), P(-5, 0), P(-10, -10), P(-10, -5)]), L([P(0, 0), P(-5, 0), P(-10, 10), P(-10, 5)]), L([P(0, 0), P(0, 5), P(10, 10), P(5, 10)]), L([P(0, 0), P(5, 0), P(10, -10), P(10, -5)]), L([P(0, 0), P(0, -5), P(-10, -10), P(-5, -10)])])
            points = L([])
            currentpnt = P(0, 0)
            for branch in span(1, 50):
                if bezdir > 10:
                    bezdir = (bezdir - 10)
                bezdir = spindledic[bezdir][random(3)]
                temppoints = L([])
                for collisioncheck in span(1, 3):
                    temppnt = (currentpnt + bezdic[spindledic[bezdir][collisioncheck]][3])
                    temppnt = (temppnt + headpos)
                    if (not afamvlvledit((givegridpos(temppnt) + G.gRenderCameraTilePos), lr)) & (branch > 5):
                        temppoints.add(spindledic[bezdir][collisioncheck])
                if temppoints.count != 0:
                    bezdir = temppoints[random(temppoints.count)]
                else:
                    break
                if points.count != 0:
                    if eq(points[points.count][3], bezdir):
                        repeatcount = (repeatcount + 1)
                        if repeatcount == 2:
                            bezdir = spindledic[bezdir][(random(2) + 1)]
                            repeatcount = 0
                currentpnt = (currentpnt + bezdic[bezdir][3])
                points.add(L([(currentpnt + headpos), currentlr, bezdir]))
                if random(8) == 1:
                    for i in span(1, 4):
                        if i == 5:
                            break
                        if bezdir > 4:
                            looparray = L([5, 6, 7, 8, 5, 6, 7, 8, 5])
                            currentpnt = (currentpnt + bezdic[looparray[((bezdir + i) - 4)]][3])
                            points.add(L([(currentpnt + headpos), currentlr, (10 + looparray[((bezdir + i) - 4)])]))
                        else:
                            looparray = L([1, 2, 3, 4, 1, 2, 3, 4, 1])
                            currentpnt = (currentpnt + bezdic[looparray[(bezdir + i)]][3])
                            points.add(L([(currentpnt + headpos), currentlr, (looparray[(bezdir + i)] + 10)]))
                        if random(2) == 1:
                            currentlr = restrict((currentlr - 1), dmin, dmax)
                        else:
                            currentlr = restrict((currentlr + 1), dmin, dmax)
                    if bezdir > 4:
                        bezdir = looparray[((bezdir + i) - 4)]
                    else:
                        bezdir = looparray[(bezdir + i)]
                for a in span(2, points.count):
                    if eq(L([points[a][1], points[a][2]]), L([points[points.count][1], points[points.count][2]])):
                        if random(2) == 1:
                            currentlr = restrict((currentlr - 1), dmin, dmax)
                        else:
                            currentlr = restrict((currentlr + 1), dmin, dmax)
            direc = L([])
            inv = (50 * points.count)
            ini = 0
            tmp_a = 2
            while tmp_a <= points.count:
                a = tmp_a
                v = 50
                direc.add(points[a][3])
                for t in span(1, v):
                    timepercent = (t / tofloat(v))
                    if points[a][3] > 10:
                        bezdir = (points[a][3] - 10)
                    else:
                        bezdir = points[a][3]
                    ini = (ini + 1)
                    lerpintensity = lerp(0, 1, (ini / tofloat(inv)))
                    qd = (bezier(P(0, 0), bezdic[bezdir][2], bezdic[bezdir][3], bezdic[bezdir][4], timepercent) + points[(a - 1)][1])
                    qd = (rect(qd, qd) + rect(-1, -1, 1, 1))
                    layer(points[a][2]).copypixels(PXL, qd, rect(0, 0, 1, 1), D({"color": G.colr, "ink": 36}))
                    copypixelstoeffectcolor(G.gdLayer, points[a][2], qd, "pxl", rect(0, 0, 1, 1), 0.5, lerpintensity)
                tmp_a = toint(a) + 1


def april_bezpoint(startpt=None, endpt=None, ctrlpt=None, t=None):
    xval = None
    yval = None
    output = None
    xval = (((1 - t) * (((1 - t) * startpt.loch) + (t * ctrlpt.loch))) + (t * (((1 - t) * ctrlpt.loch) + (t * endpt.loch))))
    yval = (((1 - t) * (((1 - t) * startpt.locv) + (t * ctrlpt.locv))) + (t * (((1 - t) * ctrlpt.locv) + (t * endpt.locv))))
    output = P(xval, yval)
    return output


def april_applywirebunch(q=None, c=None, eftc=None):
    q2 = None
    c2 = None
    lsl = None
    layer_ = None
    dup = None
    ddn = None
    dlf = None
    drg = None
    mdpnt = None
    lengtha = None
    lengthb = None
    wirenum = None
    headpos = None
    angl = None
    ctrlpnta = None
    ctrlpntb = None
    thickness = None
    v = None
    t = None
    timepercent = None
    qd = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    case4 = low(G.lrSup)
    if case4 == "all":
        lsl = L([1, 2, 3])
    elif case4 == "1":
        lsl = L([1])
    elif case4 == "2":
        lsl = L([2])
    elif case4 == "3":
        lsl = L([3])
    elif case4 == "1:st and 2:nd":
        lsl = L([1, 2])
    elif case4 == "2:nd and 3:rd":
        lsl = L([2, 3])
    else:
        lsl = L([1, 2, 3])
    layer_ = lsl[random(lsl.count)]
    dup = ((solid(q2, c2, layer_) != 1) & (solidafamv(P(q2, (c2 - 1)), layer_) == 1))
    ddn = ((solid(q2, c2, layer_) != 1) & (solidafamv(P(q2, (c2 + 1)), layer_) == 1))
    dlf = ((solid(q2, c2, layer_) != 1) & (solidafamv(P((q2 - 1), c2), layer_) == 1))
    drg = ((solid(q2, c2, layer_) != 1) & (solidafamv(P((q2 + 1), c2), layer_) == 1))
    layer_ = ((((lsl[random(lsl.count)] - 1) * 10) + random(9)) - 1)
    mdpnt = givemiddleoftile(P(q, c))
    if ((tb(ddn) | tb(dlf)) | tb(drg)) | tb(dup):
        mdpnt = givemiddleoftile(P(q, c))
        lengtha = ((amount(q2, c2) * 2) + random((amount(q2, c2) * 3)))
        lengthb = ((amount(q2, c2) * 2) + random((amount(q2, c2) * 3)))
        for wirenum in span(1, 3):
            case5 = (random(3) if random(3) is not None else 2147483647)
            if case5 == 1:
                G.colr = color(0, 255, 0)
            elif case5 == 2:
                G.colr = color(0, 0, 255)
            elif case5 == 3:
                G.colr = color(255, 0, 0)
            else:
                G.colr = color(0, 255, 0)
            layer_ = ((((lsl[random(lsl.count)] - 1) * 10) + random(9)) - 1)
            lengtha = div(lengtha, 2)
            lengthb = div(lengthb, 2)
            if dup == 1:
                headpos = (mdpnt + P((random(21) - 11), -12))
                angl = ((180 + random(90)) - 45)
            if ddn == 1:
                headpos = (mdpnt + P((random(21) - 11), 12))
                angl = ((0 + random(90)) - 45)
            if dlf == 1:
                headpos = (mdpnt + P(-12, (random(21) - 11)))
                angl = ((90 + random(90)) - 45)
            if drg == 1:
                headpos = (mdpnt + P(12, (random(21) - 11)))
                angl = ((270 + random(90)) - 45)
            ctrlpnta = ((angl - 45) - random(15))
            ctrlpntb = ((angl + 45) + random(15))
            ctrlpnta = (degtovec(ctrlpnta) * lengtha)
            ctrlpntb = (degtovec(ctrlpntb) * lengthb)
            ctrlpnta = (ctrlpnta + headpos)
            ctrlpntb = (ctrlpntb + headpos)
            thickness = restrict((random(3) - wirenum), 1, 4)
            v = (lengtha + div(lengthb, 2))
            for t in span(1, v):
                timepercent = (t / tofloat(v))
                qd = bezier(headpos, ctrlpnta, headpos, ctrlpntb, timepercent)
                qd = (rect(qd, qd) + rect((thickness * -1), (thickness * -1), thickness, thickness))
                layer(layer_).copypixels(member("blob"), qd, member("blob").rect, D({"color": G.colr, "ink": 36}))


def april_applyjoarfw(q=None, c=None, eftc=None):
    q2 = None
    c2 = None
    lsl = None
    layer_ = None
    intensity = None
    mdpnt = None
    headpos = None
    qd = None
    joarsegmenttotal = None
    points = None
    pnt = None
    boxheight = None
    joarsegment = None
    angl = None
    intensitylerp = None
    totalt = None
    totalv = None
    t = None
    v = None
    qd2 = None
    bezang = None
    ctrlpnta = None
    bezfactor = None
    ctrlpntb = None
    rand = None
    sizelerp = None
    basethickness = None
    targetthickness = None
    t2 = None
    bezqd = None
    yurp = None
    thickness = None
    effectlerp = None
    dep = None
    dmin = None
    dmax = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    case6 = low(G.lrSup)
    if case6 == "all":
        lsl = L([1, 2, 3])
    elif case6 == "1":
        lsl = L([1])
    elif case6 == "2":
        lsl = L([2])
    elif case6 == "3":
        lsl = L([3])
    elif case6 == "1:st and 2:nd":
        lsl = L([1, 2])
    elif case6 == "2:nd and 3:rd":
        lsl = L([2, 3])
    else:
        lsl = L([1, 2, 3])
    layer_ = (((lsl[random(lsl.count)] - 1) * 10) + random(9))
    if (solid(q2, c2, lsl[random(lsl.count)]) != 1) & (solidafamv(P(q2, (c2 + 1)), lsl[random(lsl.count)]) == 1):
        intensity = amount(q2, c2)
        mdpnt = givemiddleoftile(P(q, c))
        headpos = (mdpnt + P((random(21) - 11), 12))
        qd = headpos
        joarsegmenttotal = restrict(div(intensity, 10), 3, div(intensity, 10))
        points = L([L([headpos, 90])])
        pnt = headpos
        boxheight = (random(10) + 10)
        for joarsegment in span(1, joarsegmenttotal):
            angl = (random(lerp(180, 90, (joarsegment / tofloat(joarsegmenttotal)))) - lerp(90, 45, (joarsegment / tofloat(joarsegmenttotal))))
            intensitylerp = lerp(boxheight, 6, (joarsegment / tofloat(joarsegmenttotal)))
            pnt = (pnt + (degtovec(angl) * intensitylerp))
            points.add(L([pnt, angl]))
        totalt = 1
        totalv = 0
        for t in span(2, points.count):
            v = toint(lsqrt((power((points[t][1].loch - points[(t - 1)][1].loch), 2) + power((points[t][1].locv - points[(t - 1)][1].locv), 2))))
            v = (v * 5)
            totalv = (totalv + v)
        for t in span(2, points.count):
            v = toint(lsqrt((power((points[t][1].loch - points[(t - 1)][1].loch), 2) + power((points[t][1].locv - points[(t - 1)][1].locv), 2))))
            qd2 = points[t][1]
            qd = points[(t - 1)][1]
            if not mod(t, 2):
                bezang = (points[(t - 1)][2] + 90)
            else:
                bezang = (points[(t - 1)][2] - 90)
            ctrlpnta = (points[(t - 1)][1] + points[t][1])
            ctrlpnta = div(ctrlpnta, 2)
            bezfactor = (div(v, t) + random(10))
            ctrlpnta = (ctrlpnta + (degtovec(bezang) * bezfactor))
            ctrlpntb = ctrlpnta
            ctrlpnta = (ctrlpnta + (degtovec((bezang - 90)) * bezfactor))
            ctrlpntb = (ctrlpntb + (degtovec((bezang + 90)) * bezfactor))
            rand = random(100)
            sizelerp = (tofloat(rand) / 100)
            basethickness = (random(2) + 1)
            targetthickness = (random(4) + 2)
            v = (v * 5)
            for t2 in span(1, v):
                totalt = (totalt + 1)
                if not mod(t, 2):
                    bezqd = bezier(qd, ctrlpntb, qd2, ctrlpnta, (t2 / tofloat(v)))
                else:
                    bezqd = bezier(qd, ctrlpnta, qd2, ctrlpntb, (t2 / tofloat(v)))
                if (t2 / tofloat(v)) < sizelerp:
                    yurp = div((t2 / tofloat(v)), sizelerp)
                    thickness = lerp(basethickness, targetthickness, (1 - lsqrt((1 - power(yurp, 2)))))
                else:
                    thickness = lerp(targetthickness, basethickness, div(((t2 / tofloat(v)) - sizelerp), sizelerp))
                bezqd = (rect(bezqd, bezqd) + rect((-thickness), (-thickness), thickness, thickness))
                layer(layer_).copypixels(member("blob"), bezqd, member("blob").rect, D({"color": G.colr, "ink": 36}))
                effectlerp = lerp(0, 0.8, (totalt / tofloat(totalv)))
                copypixelstoeffectcolor(G.gdLayer, layer_, bezqd, "blob", member("blob").rect, 0.5, effectlerp)
        qd = (rect(((-targetthickness) * 6), ((-targetthickness) * 2), (targetthickness * 6), (targetthickness * 2)) + rect(points[points.count][1].loch, points[points.count][1].locv, points[points.count][1].loch, points[points.count][1].locv))
        qd = rotatetoquad(qd, (points[points.count][2] + 90))
        tmp_dep = 1
        while tmp_dep <= random(3):
            dep = tmp_dep
            if dep == 1:
                layer(layer_).copypixels(member("BoxGrubGraf1"), qd, member("BoxGrubGraf1").rect, D({"color": G.colr, "ink": 36}))
                copypixelstoeffectcolor(G.gdLayer, layer_, qd, "BoxGrubGrad2", member("BoxGrubGrad2").rect, 0.5, 1)
            else:
                dmin = ((lsl[1] - 1) * 10)
                dmax = (((lsl[lsl.count] - 1) * 10) + 9)
                if (layer_ < 10) & (layer_ > 5):
                    dmin = 5
                layer(restrict((layer_ - dep), dmin, dmax)).copypixels(member("BoxGrubGraf2"), qd, member("BoxGrubGraf2").rect, D({"color": G.colr, "ink": 36}))
                copypixelstoeffectcolor(G.gdLayer, restrict((layer_ - dep), dmin, dmax), qd, "BoxGrubGrad2", member("BoxGrubGrad2").rect, 0.5, 1)
            tmp_dep = toint(dep) + 1


def april_applyorblings(q=None, c=None):
    q2 = None
    c2 = None
    lsl = None
    layer_ = None
    midpoint = None
    repeatflag = None
    qd = None
    points = None
    orbangle = None
    totaldist = None
    totalt = None
    t = None
    randomintensity = None
    dist = None
    t2 = None
    lerppercent = None
    qdsize = None
    intensitylerp = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    case7 = low(G.lrSup)
    if case7 == "all":
        lsl = L([1, 2, 3])
    elif case7 == "1":
        lsl = L([1])
    elif case7 == "2":
        lsl = L([2])
    elif case7 == "3":
        lsl = L([3])
    elif case7 == "1:st and 2:nd":
        lsl = L([1, 2])
    elif case7 == "2:nd and 3:rd":
        lsl = L([2, 3])
    else:
        lsl = L([1, 2, 3])
    lsl = lsl[random(lsl.count)]
    layer_ = ((((lsl - 1) * 10) + random(9)) - 1)
    if layer_ == 5:
        layer_ = (layer_ + 1)
    if not kind(q2, c2, lsl):
        midpoint = givemiddleoftile(P(q, c))
        midpoint = (midpoint + P(lerp(-10, 10, (tofloat(random(100)) / 100)), lerp(-10, 10, (tofloat(random(100)) / 100))))
        repeatflag = 1
        qd = midpoint
        points = L([])
        points.add(qd)
        orbangle = lerp(135, 225, (tofloat(random(100)) / 100))
        while tb(repeatflag):
            qd = (qd + degtovecfac2(orbangle, 20, 20))
            orbangle = lerp(135, 225, (tofloat(random(100)) / 100))
            points.add(qd)
            if not withinboundsoflevel((givegridpos(qd) + G.gRenderCameraTilePos)):
                if tb(G.skyRootsFix):
                    return
                repeatflag = 0
            if afamvlvledit((givegridpos(qd) + G.gRenderCameraTilePos), lsl) == 1:
                repeatflag = 0
        totaldist = 0
        totalt = 1
        for t in span(2, points.count):
            totaldist = (totaldist + lsqrt((power((points[t].locv - points[(t - 1)].locv), 2) + power((points[t].loch - points[(t - 1)].loch), 2))))
        randomintensity = lerp(0.5, 0.7, (tofloat(random(100)) / 100))
        for t in span(1, points.count):
            if t == 1:
                if random(15) == 1:
                    qd = rect((points[t].loch - 5), (points[t].locv - 7), (points[t].loch + 5), (points[t].locv + 7))
                    layer(layer_).copypixels(member("orblingGraf"), qd, member("orblingGraf").rect, D({"color": G.colr, "ink": 36}))
                else:
                    qd = rect((points[t].loch - 5), (points[t].locv - 5), (points[t].loch + 5), (points[t].locv + 5))
                    layer(layer_).copypixels(member("blob"), qd, member("blob").rect, D({"color": G.colr, "ink": 36}))
                qd = rect((points[t].loch - 10), (points[t].locv - 10), (points[t].loch + 10), (points[t].locv + 10))
                copypixelstoeffectcolor(G.gdLayer, layer_, qd, "softBrush1", member("softBrush1").rect, 0, 1)
            if t > 1:
                dist = lsqrt((power((points[t].locv - points[(t - 1)].locv), 2) + power((points[t].loch - points[(t - 1)].loch), 2)))
                for t2 in span(1, dist):
                    lerppercent = (tofloat(totalt) / totaldist)
                    qdsize = lerp(1, lerp(2, 4, (tofloat(amount(q2, c2)) / 100)), lerppercent)
                    intensitylerp = tofloat(lerp(randomintensity, 0, lerppercent))
                    qdsize = restrict((qdsize + lerp(-2, 2, (tofloat(random(100)) / 100))), 1, 6)
                    qd = lerppnt(points[(t - 1)], points[t], (tofloat(t2) / dist))
                    qd = rect((qd.loch - qdsize), (qd.locv - qdsize), (qd.loch + qdsize), (qd.locv + qdsize))
                    layer(layer_).copypixels(member("blob"), qd, member("blob").rect, D({"color": G.colr, "ink": 36}))
                    copypixelstoeffectcolor(G.gdLayer, layer_, qd, "blob", member("blob").rect, 0, intensitylerp)
                    if t2 == 1:
                        qd = lerppnt(points[(t - 1)], points[t], (tofloat(t2) / dist))
                        qd = rect((qd.loch - (qdsize * 1.5)), (qd.locv - (qdsize * 1.5)), (qd.loch + (qdsize * 1.5)), (qd.locv + (qdsize * 1.5)))
                        if t == 2:
                            qdsize = restrict(qdsize, 1, 2)
                            qd = lerppnt(points[(t - 1)], points[t], (tofloat(t2) / dist))
                            qd = rect((qd.loch - (qdsize * 2)), (qd.locv - (qdsize * 2)), (qd.loch + (qdsize * 2)), (qd.locv + (qdsize * 2)))
                            if random(2) == 1:
                                layer(restrict((layer_ - 1), 0, 29)).copypixels(member("blob"), qd, member("blob").rect, D({"color": G.colr, "ink": 36}))
                        else:
                            layer(restrict((layer_ - 1), 0, 29)).copypixels(member("blob"), qd, member("blob").rect, D({"color": G.colr, "ink": 36}))
                            copypixelstoeffectcolor(G.gdLayer, restrict((layer_ - 1), 0, 29), qd, "blob", member("blob").rect, 0.5, lerp(0.3, 0, lerppercent))
                    totalt = (totalt + 1)


def april_applymamaorblings(q=None, c=None):
    q2 = None
    c2 = None
    lsl = None
    layer_ = None
    midpoint = None
    repeatflag = None
    qd = None
    points = None
    orbangle = None
    lerpgradual = None
    distlerp = None
    totaldist = None
    totalt = None
    t = None
    i = None
    headcount = None
    headangleamount = None
    baseangle = None
    rand = None
    j = None
    headangle = None
    dist = None
    k = None
    percent = None
    qd2 = None
    thicknesspercent = None
    thicknessmax = None
    thicknessmin = None
    thickness = None
    thickness2 = None
    qd3 = None
    totalpercent = None
    yurp = None
    intensity = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    case8 = low(G.lrSup)
    if case8 == "all":
        lsl = L([1, 2, 3])
    elif case8 == "1":
        lsl = L([1])
    elif case8 == "2":
        lsl = L([2])
    elif case8 == "3":
        lsl = L([3])
    elif case8 == "1:st and 2:nd":
        lsl = L([1, 2])
    elif case8 == "2:nd and 3:rd":
        lsl = L([2, 3])
    else:
        lsl = L([1, 2, 3])
    lsl = lsl[random(lsl.count)]
    layer_ = ((((lsl - 1) * 10) + random(9)) - 1)
    if layer_ == 5:
        layer_ = (layer_ + 2)
    elif layer_ == 6:
        layer_ = (layer_ + 1)
    if not kind(q2, c2, lsl):
        midpoint = givemiddleoftile(P(q, c))
        midpoint = (midpoint + P(lerp(-10, 10, (tofloat(random(100)) / 100)), lerp(-10, 10, (tofloat(random(100)) / 100))))
        repeatflag = 1
        qd = midpoint
        points = L([])
        points.add(qd)
        orbangle = lerp(135, 225, (tofloat(random(100)) / 100))
        lerpgradual = 0
        while tb(repeatflag):
            distlerp = lerp(40, 60, lerpgradual)
            lerpgradual = restrict((lerpgradual + 0.1), 0, 1)
            qd = (qd + degtovecfac2(orbangle, distlerp, distlerp))
            orbangle = lerp(135, 225, (tofloat(random(100)) / 100))
            points.add(qd)
            if not withinboundsoflevel((givegridpos(qd) + G.gRenderCameraTilePos)):
                if tb(G.skyRootsFix):
                    return
                repeatflag = 0
            if afamvlvledit((givegridpos(qd) + G.gRenderCameraTilePos), lsl) == 1:
                repeatflag = 0
        totaldist = 0
        totalt = 0
        for t in span(2, points.count):
            totaldist = (totaldist + lsqrt((power((points[t].locv - points[(t - 1)].locv), 2) + power((points[t].loch - points[(t - 1)].loch), 2))))
        for i in span(1, points.count):
            if i == 1:
                headcount = toint(lerp(3, 5, (tofloat(random(100)) / 100)))
                headangleamount = div(360, headcount)
                baseangle = ((vectoradlb(dirveclb(points[i], points[(i + 1)])) * 180) / pi)
                baseangle = (baseangle + 45)
                rand = (tofloat(random(100)) / 100)
                for j in span(1, headcount):
                    headangle = mod(((headangleamount * j) + baseangle), 360)
                    dist = toint(lerp(70, 40, rand))
                    qd = (points[1] + degtovecfac2(headangle, dist, dist))
                    for k in span(1, div(dist, 4)):
                        percent = (k / tofloat(div(dist, 4)))
                        qd2 = lerppnt(points[1], qd, percent)
                        if percent < 0.5:
                            thicknesspercent = (((4 * percent) * percent) * percent)
                        else:
                            thicknesspercent = (1 - (power(((-2 * percent) + 2), 3) / 2))
                        thicknessmax = lerp(8, 5, rand)
                        thicknessmin = lerp(4, 2, rand)
                        thickness = lerp(thicknessmax, thicknessmin, thicknesspercent)
                        thickness = restrict((thickness + lerp(-3, 3, (tofloat(random(100)) / 100))), 2, 20)
                        thickness2 = spheredepth(thickness, (thickness - div(thickness, 5)))
                        qd3 = rect((qd2.loch - thickness), (qd2.locv - thickness), (qd2.loch + thickness), (qd2.locv + thickness))
                        qd3 = rotatetoquad(qd3, random(360))
                        layer(layer_).copypixels(member("blob"), qd3, member("blob").rect, D({"color": G.colr, "ink": 36}))
                        copypixelstoeffectcolor(G.gdLayer, restrict(layer_, 0, 29), qd3, "blob", member("blob").rect, 0, lerp(0, 0.6, percent))
                        if thickness2 > 1:
                            qd3 = rect((qd2.loch - thickness2), (qd2.locv - thickness2), (qd2.loch + thickness2), (qd2.locv + thickness2))
                            layer(restrict((layer_ - 1), 0, 29)).copypixels(member("blob"), qd3, member("blob").rect, D({"color": G.colr, "ink": 36}))
                            qd3 = rect((qd2.loch - thickness), (qd2.locv - thickness), (qd2.loch + thickness), (qd2.locv + thickness))
                            copypixelstoeffectcolor(G.gdLayer, restrict((layer_ - 1), 0, 29), qd3, "blob", member("blob").rect, 0, (lerp(0, 0.6, percent) * 0.9))
                    thickness = lerp(10, 6, rand)
                    qd2 = rect((qd.loch - thickness), (qd.locv - thickness), (qd.loch + thickness), (qd.locv + thickness))
                    qd2 = rotatetoquadfix(qd2, random(360))
                    layer(restrict((layer_ - 2), 0, 29)).copypixels(member("blob"), qd2, member("blob").rect, D({"color": G.colr, "ink": 36}))
                    qd2 = rect((qd.loch - 20), (qd.locv - 20), (qd.loch + 20), (qd.locv + 20))
                    qd2 = rotatetoquadfix(qd2, random(360))
                    copypixelstoeffectcolor(G.gdLayer, restrict((layer_ - 2), 0, 29), qd2, "softBrush1", member("softBrush1").rect, 0, 1)
            else:
                dist = lsqrt((power((points[i].locv - points[(i - 1)].locv), 2) + power((points[i].loch - points[(i - 1)].loch), 2)))
                thicknesspercent = (tofloat(i) / points.count)
                for j in span(1, dist):
                    percent = (j / tofloat(dist))
                    totalpercent = (tofloat(totalt) / totaldist)
                    if totalpercent < 0.2:
                        yurp = (totalpercent / 0.2)
                        intensity = lerp(0.001, 0.6, yurp)
                    else:
                        intensity = lerp(0.6, 0.001, (tofloat((totalpercent - 0.2)) / 0.7))
                    thickness = lerp(lerp(2, 8, (tofloat((i - 1)) / points.count)), lerp(2, 8, (tofloat(i) / points.count)), (1 - percent))
                    thickness = (thickness + lerp(-2, 2, (tofloat(random(100)) / 100)))
                    if (percent > 0.95) | (percent < 0.05):
                        thickness = (thickness * 1.5)
                    thickness2 = spheredepth(thickness, (thickness - div(thickness, 4)))
                    qd = lerppnt(points[(i - 1)], points[i], percent)
                    qd2 = rect((qd.loch - thickness2), (qd.locv - thickness2), (qd.loch + thickness2), (qd.locv + thickness2))
                    qd = rect((qd.loch - thickness), (qd.locv - thickness), (qd.loch + thickness), (qd.locv + thickness))
                    qd = rotatetoquadfix(qd, random(360))
                    layer(layer_).copypixels(member("blob"), qd, member("blob").rect, D({"color": G.colr, "ink": 36}))
                    layer(restrict((layer_ - 1), 0, 29)).copypixels(member("blob"), qd2, member("blob").rect, D({"color": G.colr, "ink": 36}))
                    copypixelstoeffectcolor(G.gdLayer, restrict(layer_, 0, 29), qd, "blob", member("blob").rect, 0, intensity)
                    copypixelstoeffectcolor(G.gdLayer, restrict((layer_ - 1), 0, 29), qd, "blob", member("blob").rect, 0, (intensity * 0.9))
                    totalt = (totalt + 1)
                thickness = lerp(4, 10, (tofloat((i - 1)) / points.count))
                thickness = (thickness + lerp(-2, 3, (tofloat(random(100)) / 100)))
                qd = rect((points[(i - 1)].loch - thickness), (points[(i - 1)].locv - thickness), (points[(i - 1)].loch + thickness), (points[(i - 1)].locv + thickness))
                qd = rotatetoquadfix(qd, random(360))
                layer(restrict((layer_ - 2), 0, 29)).copypixels(member("blob"), qd, member("blob").rect, D({"color": G.colr, "ink": 36}))
                thickness = (thickness * 2)
                qd = rect((points[(i - 1)].loch - thickness), (points[(i - 1)].locv - thickness), (points[(i - 1)].loch + thickness), (points[(i - 1)].locv + thickness))
                qd = rotatetoquadfix(qd, random(360))
                copypixelstoeffectcolor(G.gdLayer, restrict((layer_ - 2), 0, 29), qd, "softBrush1", member("softBrush1").rect, 0, lerp(0.5, 0.3, (tofloat(i) / points.count)))


def alduris_applymosaicplant(q=None, c=None):
    q2 = None
    c2 = None
    lr = None
    dmin = None
    dmax = None
    maxblnd = None
    ind = None
    i = None
    startpt = None
    clspt = None
    leaves = None
    maxiter = None
    ofst = None
    ds = None
    ang = None
    pt = None
    str_ = None
    oldl = None
    grafsz = None
    leafpt = None
    tl = None
    sz = None
    qd = None
    amt = None
    j = None
    tl2 = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    lr = G.lrSup
    if (low(G.lrSup) != "1") & (low(G.lrSup) != "2"):
        if tb(solid(q2, c2, 2)):
            lr = "1"
        else:
            lr = "2"
    if low(lr) == "1":
        dmin = 9
        dmax = 19
        lr = 1
        if tb(solid(q2, c2, 1)):
            return
    else:
        dmin = 19
        dmax = 29
        lr = 2
        if tb(solid(q2, c2, 2)):
            return
    case1 = low(G.colrIntensity)
    if case1 == "h":
        maxblnd = 0.8
    elif case1 == "m":
        maxblnd = 0.5
    elif case1 == "l":
        maxblnd = 0.2
    elif case1 == "r":
        maxblnd = ((random(3) * 0.3) - 0.1)
    elif case1 == "n":
        maxblnd = 0
    else:
        maxblnd = 0.5
    ind = 0
    for i in span(1, G.mosaicPlantStarts.count):
        if (toint(G.mosaicPlantStarts[i].loch) == q2) & (toint(G.mosaicPlantStarts[i].locv) == c2):
            ind = i
            break
    if ind > 0:
        startpt = G.mosaicPlantStarts[ind]
        if not solid(toint(startpt.loch), toint(startpt.locv), (lr + 1)):
            return
        clspt = P(-100000, -100000)
        for i in span(1, G.mosaicPlantStarts.count):
            if not eq(startpt, G.mosaicPlantStarts[i]):
                if diag(startpt, clspt) > diag(startpt, G.mosaicPlantStarts[i]):
                    clspt = G.mosaicPlantStarts[i]
        leaves = L([])
        maxiter = (random(1500) + 500)
        ofst = random(360.0)
        for i in span(1, maxiter):
            ds = (lsqrt(i) * 0.3)
            ang = ((i * pi) * (3.0 - lsqrt(5.0)))
            pt = (startpt + P((cos((ang + ofst)) * ds), (sin((ang + ofst)) * ds)))
            if (((pt.loch < 1) | (pt.loch > G.gLOprops.size.loch)) | (pt.locv < 1)) | (pt.locv > G.gLOprops.size.locv):
                continue
            str_ = amount(toint(pt.loch), toint(pt.locv))
            if ((str_ < 1.0) & (i > (10 + random(6)))) | tb(solid(toint(pt.loch), toint(pt.locv), lr)):
                break
            if diag(startpt, pt) > diag(clspt, pt):
                if random(4) == 1:
                    break
                else:
                    continue
            leaves.append(pt)
        oldl = leaves.count
        for i in span_down(toint(oldl), 1):
            if random(oldl) < (i - 8):
                leaves.deleteat(i)
        lr = dmin
        grafsz = P(3, 6.5)
        for i in span_down(toint(leaves.count), 1):
            leafpt = leaves[i]
            tl = (((startpt + leafpt) / 2.0) - G.gRenderCameraTilePos)
            tl = ((tl * 20.0) + P(10.0, 10.0))
            sz = (P(1, toint((diag(startpt, leafpt) * 20.0))) / 2.0)
            qd = rotatetoquadfix((rect(tl, tl) + rect((-sz), sz)), lookatpoint(leafpt, startpt))
            layer(lr).copypixels(PXL, qd, rect(0, 0, 1, 1), D({"color": color(255, 0, 0), "ink": 36}))
            tl = (((leafpt - G.gRenderCameraTilePos) * 20.0) + P(10.0, 10.0))
            qd = rotatetoquadfix((rect(tl, tl) + rect((-grafsz), grafsz)), lookatpoint(leafpt, startpt))
            layer((lr - 1)).copypixels(member("mosaicLeafGraf"), qd, rect(0, 0, 6, 11), D({"color": G.colr, "ink": 36}))
            if low(G.colrIntensity) != "n":
                copypixelstoeffectcolor(G.gdLayer, (lr - 1), qd, "mosaicLeafGraf", rect(6, 0, 12, 11), 0.5, (maxblnd * (1 - ((tofloat(i) / tofloat(leaves.count)) * 0.5))))
        for i in span(1, (toint((leaves.count / 50.0)) + 1)):
            if tb(G.hasFlowers) & (random(3) == 1):
                ds = (random(diag(startpt, leaves[leaves.count])) * 0.45)
                ang = (random(360) / pi)
                tl = ((startpt + P((cos(ang) * ds), (sin(ang) * ds))) - G.gRenderCameraTilePos)
                tl = ((tl * 20.0) + P(10.0, 10.0))
                ang = random((360 / pi))
                amt = (random(3) + 3)
                for j in span(1, amt):
                    tl2 = (tl + (P(cos(ang), sin(ang)) * 6.5))
                    qd = rotatetoquadfix((rect(tl2, tl2) + rect((-grafsz), grafsz)), lookatpoint(tl2, tl))
                    layer((lr - 2)).copypixels(member("mosaicLeafGraf"), qd, rect(0, 0, 6, 11), D({"color": G.colrDetail, "ink": 36}))
                    copypixelstoeffectcolor(G.gdDetailLayer, (lr - 2), qd, "mosaicLeafGraf", rect(6, 0, 12, 11), 0.5, ((random(10) + 90.0) / 100.0))
                    ang = (ang + ((2 * pi) / amt))


def alduris_initmosaicplants():
    mtrx = None
    savseed = None
    peakvals = None
    counters = None
    i = None
    j = None
    test = None
    k = None
    actv = None
    curr = None
    temp = None
    mtrx = G.gEEprops.effects[G.r].mtrx
    savseed = G.the_randomseed
    G.the_randomseed = G.effectSeed
    peakvals = L([])
    counters = L([])
    for i in span(1, G.gLOprops.size.loch):
        for j in span(1, G.gLOprops.size.locv):
            if mtrx[i][j] > 0:
                test = 1
                if i > 1:
                    if mtrx[(i - 1)][j] > mtrx[i][j]:
                        test = 0
                if i < G.gLOprops.size.loch:
                    if mtrx[(i + 1)][j] > mtrx[i][j]:
                        test = 0
                if j > 1:
                    if mtrx[i][(j - 1)] > mtrx[i][j]:
                        test = 0
                if j < G.gLOprops.size.locv:
                    if mtrx[i][(j + 1)] > mtrx[i][j]:
                        test = 0
                if test == 1:
                    peakvals.append(P(tofloat(i), tofloat(j)))
                    counters.append(1)
    for k in span(1, 3):
        tmp_i = 1
        while tmp_i <= (peakvals.count - 1):
            i = tmp_i
            actv = peakvals[i]
            tmp_j = toint((i + 1))
            while tmp_j <= peakvals.count:
                j = tmp_j
                curr = peakvals[j]
                if diag(actv, curr) < 5:
                    actv = div(((actv * counters[i]) + (curr * counters[j])), (counters[i] + counters[j]))
                    peakvals[i] = actv
                    peakvals.deleteat(j)
                    counters[i] = (counters[i] + 1)
                    counters.deleteat(j)
                    j = (j - 1)
                tmp_j = toint(j) + 1
            tmp_i = toint(i) + 1
        for i in span(1, peakvals.count):
            peakvals[i] = (peakvals[i] + P((random(3.0) - 2.0), (random(3.0) - 2.0)))
            peakvals[i] = P(max(1, min(G.gLOprops.size.loch, peakvals[i].loch)), max(1, min(G.gLOprops.size.locv, peakvals[i].locv)))
    for i in span_down(toint(peakvals.count), 1):
        temp = mtrx[toint(peakvals[i].loch)][toint(peakvals[i].locv)]
        if (power((random(100) / 100.0), 3) * 100.0) > temp:
            peakvals.deleteat(i)
            counters.deleteat(i)
    G.mosaicPlantStarts = peakvals
    G.the_randomseed = savseed


def alduris_applycobweb(q=None, c=None):
    q2 = None
    c2 = None
    d = None
    lr = None
    startpt = None
    rot = None
    angs = None
    i = None
    pt = None
    j = None
    ipt = None
    picked = None
    maxpts = None
    dif = None
    webcl = None
    webin = None
    mn = None
    len_ = None
    qd = None
    pxlspc = None
    cur = None
    nxt = None
    clrp = None
    nlrp = None
    ang = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    case2 = low(G.lrSup)
    if case2 == "all":
        d = random(29)
    elif case2 == "1":
        d = random(9)
    elif case2 == "2":
        d = ((random(10) - 1) + 10)
    elif case2 == "3":
        d = ((random(10) - 1) + 20)
    elif case2 == "1:st and 2:nd":
        d = random(19)
    elif case2 == "2:nd and 3:rd":
        d = ((random(20) - 1) + 10)
    lr = ((1 + (d > 9)) + (d > 19))
    if solid(q2, c2, lr) == 1:
        return
    startpt = ((givemiddleoftile(P(q, c)) + P((-11 + random(21)), (-11 + random(21)))) + (G.gRenderCameraTilePos * 20.0))
    rot = random(360)
    angs = L([])
    for i in span(1, 60):
        pt = startpt
        for j in span(1, div(100, 2)):
            pt = (pt + P((cos(div((rot * pi), 180)) * 2), (sin(div((rot * pi), 180)) * 2)))
            ipt = P(toint(div((pt.loch + 10), 20)), toint(div((pt.locv + 10), 20)))
            if (((ipt.loch < 1) | (ipt.loch > G.gLOprops.size.loch)) | (ipt.locv < 1)) | (ipt.locv > G.gLOprops.size.locv):
                break
            if bool(solid(ipt.loch, ipt.locv, lr)):
                angs.append(L([rot, pt]))
                break
        rot = mod((rot + 6), 360)
    if angs.count < 3:
        return
    picked = L([angs[random(angs.count)]])
    maxpts = (random(min(8, (angs.count - 2))) + 2)
    for i in span(2, maxpts):
        for j in span_down(toint(angs.count), 1):
            dif = abs((picked[picked.count][1] - angs[j][1]))
            if dif > 180:
                dif = (360 - dif)
            if dif < 15:
                angs.deleteat(j)
        if (angs.count < 1) & (i <= 3):
            return
        if angs.count < 1:
            break
        picked.append(angs[random(angs.count)])
    picked.sort()
    case3 = low(G.gdIndLayer)
    if case3 == "a":
        webcl = color(150, 0, 150)
    elif case3 == "b":
        webcl = color(0, 150, 150)
    else:
        webcl = color(255, 0, 0)
    case4 = low(G.colrIntensity)
    if case4 == "h":
        webin = 0.8
    elif case4 == "m":
        webin = 0.5
    elif case4 == "l":
        webin = 0.2
    elif case4 == "n":
        webin = 0
    else:
        webin = 0.5
    mn = 9999
    for i in span(1, picked.count):
        len_ = diag(startpt, picked[i][2])
        mn = min(len_, mn)
        qd = (((startpt + picked[i][2]) / 2.0) - (G.gRenderCameraTilePos * 20.0))
        qd = (rect(qd, qd) + rect(-0.5, ((-len_) / 2.0), 0.5, (len_ / 2.0)))
        qd = rotatetoquad(qd, lookatpoint(startpt, picked[i][2]))
        layer(d).copypixels(PXL, qd, rect(0, 0, 1, 1), D({"color": webcl, "ink": 36}))
        if ((low(G.gdIndLayer) == "a") | (low(G.gdIndLayer) == "b")) & (low(G.colrIntensity) != "n"):
            copypixelstoeffectcolor(G.gdIndLayer, d, qd, "pxl", rect(0, 0, 1, 1), 0.5, webin)
    pxlspc = (random(4) + 4.0)
    for i in span(1, div(mn, pxlspc)):
        for j in span(1, picked.count):
            if random(10) == 1:
                continue
            cur = picked[j]
            nxt = picked[1]
            if j != picked.count:
                nxt = picked[(j + 1)]
            dif = (nxt[1] - cur[1])
            if nxt[1] < cur[1]:
                dif = ((360 - cur[1]) + nxt[1])
            if dif >= 150:
                continue
            clrp = div(((i + (tofloat(j) / picked.count)) * pxlspc), diag(startpt, cur[2]))
            nlrp = div(((i + ((tofloat(j) + 1.0) / picked.count)) * pxlspc), diag(startpt, nxt[2]))
            cur = (P(lerp(startpt.loch, cur[2].loch, clrp), lerp(startpt.locv, cur[2].locv, clrp)) - (G.gRenderCameraTilePos * 20.0))
            nxt = (P(lerp(startpt.loch, nxt[2].loch, nlrp), lerp(startpt.locv, nxt[2].locv, nlrp)) - (G.gRenderCameraTilePos * 20.0))
            ang = lookatpoint(cur, nxt)
            len_ = diag(cur, nxt)
            qd = ((cur + nxt) / 2.0)
            qd = (rect(qd, qd) + rect(-0.5, ((-len_) / 2.0), 0.5, (len_ / 2.0)))
            qd = rotatetoquad(qd, ang)
            layer(d).copypixels(PXL, qd, rect(0, 0, 1, 1), D({"color": webcl, "ink": 36}))
            if ((low(G.gdIndLayer) == "a") | (low(G.gdIndLayer) == "b")) & (low(G.colrIntensity) != "n"):
                copypixelstoeffectcolor(G.gdIndLayer, d, qd, "pxl", rect(0, 0, 1, 1), 0.5, webin)


def alduris_applyfingers(q=None, c=None):
    q2 = None
    c2 = None
    lsl = None
    amount_ = None
    layer_ = None
    ddn = None
    dlf = None
    drg = None
    mdpnt = None
    cntr = None
    potential = None
    ang = None
    picked = None
    pnt = None
    lr = None
    sz = None
    len_ = None
    wdth = None
    hght = None
    tipgrad = None
    lastring = None
    seg = None
    qd = None
    thiscol = None
    seggrad = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    case5 = low(G.lrSup)
    if case5 == "all":
        lsl = L([1, 2, 3])
    elif case5 == "1":
        lsl = L([1])
    elif case5 == "2":
        lsl = L([2])
    elif case5 == "3":
        lsl = L([3])
    elif case5 == "1:st and 2:nd":
        lsl = L([1, 2])
    elif case5 == "2:nd and 3:rd":
        lsl = L([2, 3])
    else:
        lsl = L([1, 2, 3])
    case6 = low(G.fingerSz)
    if case6 == "s":
        amount_ = 12
    elif case6 == "m":
        amount_ = 10
    elif case6 == "l":
        amount_ = 7
    else:
        amount_ = (random(2) + 7)
    for tmp_layer in list(lsl):
        layer_ = tmp_layer
        ddn = ((solid(q2, c2, layer_) != 1) & (solidafamv(P(q2, (c2 + 1)), layer_) == 1))
        dlf = ((solid(q2, c2, layer_) != 1) & (solidafamv(P((q2 - 1), c2), layer_) == 1))
        drg = ((solid(q2, c2, layer_) != 1) & (solidafamv(P((q2 + 1), c2), layer_) == 1))
        if ((ddn != 1) & (dlf != 1)) & (drg != 1):
            continue
        mdpnt = givemiddleoftile(P(q, c))
        for cntr in span(1, ((amount(q2, c2) * 0.01) * amount_)):
            potential = L([])
            if tb(ddn):
                ang = (random(11) - 6)
                if tb(dlf) & tb(drg):
                    ang = (random(81) - 41)
                elif tb(dlf):
                    ang = random(40)
                elif tb(drg):
                    ang = (random(40) - 41)
                potential.append(L([(mdpnt + P((random(21) - 11), 10)), ang]))
            if tb(dlf):
                potential.append(L([(mdpnt + P(-10, (random(21) - 11))), (random(30) + 20)]))
            if tb(drg):
                potential.append(L([(mdpnt + P(10, (random(21) - 11))), (random(30) - 51)]))
            picked = potential[random(potential.count)]
            pnt = picked[1]
            ang = picked[2]
            lr = (random(9) + ((layer_ - 1) * 10))
            case7 = low(G.fingerSz)
            if case7 == "s":
                sz = (random(2) + 2)
            elif case7 == "m":
                sz = (random(3) + 3)
            elif case7 == "l":
                sz = (random(4) + 5)
            elif case7 == "?":
                sz = (random(7) + 2)
            case8 = low(G.fingerLen)
            if case8 == "s":
                len_ = (random(4) + 2)
            elif case8 == "m":
                len_ = (random(4) + 4)
            elif case8 == "l":
                len_ = (random(6) + 8)
            elif case8 == "?":
                len_ = (random(12) + 2)
            if sz < 5:
                len_ = (toint(((len_ - 2) * 0.65)) + 2)
            len_ = toint((div(len_, 2) + ((div(len_, 2) * amount(q2, c2)) * 0.01)))
            wdth = sz
            hght = (sz * 1.5)
            tipgrad = ((random(20) + 40) / 100.0)
            lastring = 0
            for seg in span(1, len_):
                qd = rotatetoquadfix((rect(P(div((-wdth), 2), div((-hght), 2)), P(div(wdth, 2), div(hght, 2))) + rect(pnt, pnt)), ang)
                thiscol = G.colr
                if (((seg > 1) & (seg < len_)) & (not tb(lastring))) & (random(3) == 1):
                    if random(2) == 1:
                        thiscol = color(0, 0, 255)
                    else:
                        thiscol = color(255, 0, 0)
                    lastring = 1
                elif tb(lastring):
                    lastring = 0
                layer(lr).copypixels(member("blob"), qd, member("blob").rect, D({"ink": 36, "color": thiscol}))
                if not eq(G.colr, color(0, 255, 0)):
                    seggrad = (tipgrad * (0.333 + div((seg * 0.667), len_)))
                    copypixelstoeffectcolor(G.gdLayer, lr, rotatetoquad((rect(pnt, pnt) + rect((-wdth), ((-hght) / 1.5), wdth, (hght / 1.5))), ang), "softBrush1", member("softBrush1").rect, 0.5, seggrad)
                pnt = (pnt + (degtovec(ang) * 3))


def dakras_applysidekelp(q=None, c=None):
    q2 = None
    c2 = None
    d = None
    lr = None
    blnd = None
    blnd2 = None
    mdpnt = None
    headpos = None
    pnt = None
    lastdir = None
    points = None
    quadstodraw = None
    dir = None
    lastpnt = None
    rctr = None
    rct = None
    qd = None
    var = None
    rectdk = None
    tlpos = None
    qdd = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    case1 = low(G.lrSup)
    if case1 == "all":
        d = random(29)
    elif case1 == "1":
        d = random(9)
    elif case1 == "2":
        d = ((random(10) - 1) + 10)
    elif case1 == "3":
        d = ((random(10) - 1) + 20)
    elif case1 == "1:st and 2:nd":
        d = random(19)
    elif case1 == "2:nd and 3:rd":
        d = ((random(20) - 1) + 10)
    lr = ((1 + (d > 9)) + (d > 19))
    blnd = 1
    blnd2 = 1
    if not kind(q2, c2, lr):
        mdpnt = givemiddleoftile(P(q, c))
        headpos = (mdpnt + P((-11 + random(21)), (-11 + random(21))))
        pnt = P(headpos.loch, headpos.locv)
        lastdir = (79 + random(201))
        points = L([pnt])
        quadstodraw = L([])
        while pnt.locv < 30000:
            dir = (149 + random(61))
            dir = lerp(lastdir, dir, 0.75)
            lastpnt = pnt
            pnt = (pnt + (degtovec(dir) * 30.0))
            lastdir = dir
            rctr = ((lastpnt + pnt) / 2.0)
            rct = (rect(rctr, rctr) + rect(-30, -25, 30, 25))
            qd = rotatetoquad(rct, lookatpoint(lastpnt, pnt))
            points.add(pnt)
            var = random(13)
            rectdk = rect(((var - 1) * 40), 1, (var * 40), 51)
            if tb(G.skyRootsFix):
                quadstodraw.add(L([qd, rectdk, blnd]))
            else:
                layer(d).copypixels(member("sidekelpgraf"), qd, rectdk, D({"color": G.colr, "ink": 36}))
                copypixelstoeffectcolor(G.gdLayer, d, qd, "sidekelpgrad", rectdk, 0.5, blnd)
            blnd = (blnd * 0.85)
            tlpos = (givegridpos(pnt) + G.gRenderCameraTilePos)
            if tb(G.skyRootsFix) & (not withinboundsoflevel(tlpos)):
                return
            if not tlpos.inside(rect(1, 1, (G.gLOprops.size.loch + 1), (G.gLOprops.size.locv + 1))):
                break
            elif solidafamv(tlpos, lr) == 1:
                break
        if tb(G.skyRootsFix):
            for tmp_qdd in list(quadstodraw):
                qdd = tmp_qdd
                layer(d).copypixels(member("sidekelpgraf"), qdd[1], qdd[2], D({"color": G.colr, "ink": 36}))
                copypixelstoeffectcolor(G.gdLayer, d, qdd[1], "sidekelpgrad", qdd[2], 0.5, qdd[3])
        if blnd2 > 0:
            rctr = ((lastpnt + pnt) / 2.0)
            rct = (rect(rctr, rctr) + rect(-12, -36, 12, 36))
            qd = rotatetoquad(rct, lookatpoint(lastpnt, pnt))
            copypixelstoeffectcolor(G.gdLayer, d, qd, "softBrush1", member("softBrush1").rect, 0.5, blnd2)
            blnd2 = (blnd2 - 0.15)


def dakras_applyflipsidekelp(q=None, c=None):
    q2 = None
    c2 = None
    d = None
    lr = None
    blnd = None
    blnd2 = None
    mdpnt = None
    headpos = None
    pnt = None
    lastdir = None
    points = None
    quadstodraw = None
    dir = None
    lastpnt = None
    rctr = None
    rct = None
    qd = None
    var = None
    rectdk = None
    tlpos = None
    qdd = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    case2 = low(G.lrSup)
    if case2 == "all":
        d = random(29)
    elif case2 == "1":
        d = random(9)
    elif case2 == "2":
        d = ((random(10) - 1) + 10)
    elif case2 == "3":
        d = ((random(10) - 1) + 20)
    elif case2 == "1:st and 2:nd":
        d = random(19)
    elif case2 == "2:nd and 3:rd":
        d = ((random(20) - 1) + 10)
    lr = ((1 + (d > 9)) + (d > 19))
    blnd = 1
    blnd2 = 1
    if not kind(q2, c2, lr):
        mdpnt = givemiddleoftile(P(q, c))
        headpos = (mdpnt + P((-11 + random(21)), (-11 + random(21))))
        pnt = P(headpos.loch, headpos.locv)
        lastdir = (79 + random(201))
        points = L([pnt])
        quadstodraw = L([])
        while pnt.locv < 30000:
            dir = (149 + random(61))
            dir = lerp(lastdir, dir, 0.75)
            lastpnt = pnt
            pnt = (pnt + (degtovec(dir) * 30.0))
            lastdir = dir
            rctr = ((lastpnt + pnt) / 2.0)
            rct = (rect(rctr, rctr) + rect(-30, -25, 30, 25))
            qd = flipquadh(rotatetoquad(rct, lookatpoint(lastpnt, pnt)))
            points.add(pnt)
            var = random(13)
            rectdk = rect(((var - 1) * 40), 1, (var * 40), 51)
            if tb(G.skyRootsFix):
                quadstodraw.add(L([qd, rectdk, blnd]))
            else:
                layer(d).copypixels(member("sidekelpgraf"), qd, rectdk, D({"color": G.colr, "ink": 36}))
                copypixelstoeffectcolor(G.gdLayer, d, qd, "sidekelpgrad", rectdk, 0.5, blnd)
            blnd = (blnd * 0.85)
            tlpos = (givegridpos(pnt) + G.gRenderCameraTilePos)
            if tb(G.skyRootsFix) & (not withinboundsoflevel(tlpos)):
                return
            if not tlpos.inside(rect(1, 1, (G.gLOprops.size.loch + 1), (G.gLOprops.size.locv + 1))):
                break
            elif solidafamv(tlpos, lr) == 1:
                break
        if tb(G.skyRootsFix):
            for tmp_qdd in list(quadstodraw):
                qdd = tmp_qdd
                layer(d).copypixels(member("sidekelpgraf"), qdd[1], qdd[2], D({"color": G.colr, "ink": 36}))
                copypixelstoeffectcolor(G.gdLayer, d, qdd[1], "sidekelpgrad", qdd[2], 0.5, qdd[3])
        if blnd2 > 0:
            rctr = ((lastpnt + pnt) / 2.0)
            rct = (rect(rctr, rctr) + rect(-12, -36, 12, 36))
            qd = rotatetoquad(rct, lookatpoint(lastpnt, pnt))
            copypixelstoeffectcolor(G.gdLayer, d, qd, "softBrush1", member("softBrush1").rect, 0.5, blnd2)
            blnd2 = (blnd2 - 0.15)


def dakras_applymixkelp(q=None, c=None):
    q2 = None
    c2 = None
    d = None
    lr = None
    blnd = None
    blnd2 = None
    mdpnt = None
    headpos = None
    pnt = None
    lastdir = None
    points = None
    quadstodraw = None
    dir = None
    lastpnt = None
    rctr = None
    rct = None
    qd = None
    var = None
    rectdk = None
    tlpos = None
    qdd = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    case3 = low(G.lrSup)
    if case3 == "all":
        d = random(29)
    elif case3 == "1":
        d = random(9)
    elif case3 == "2":
        d = ((random(10) - 1) + 10)
    elif case3 == "3":
        d = ((random(10) - 1) + 20)
    elif case3 == "1:st and 2:nd":
        d = random(19)
    elif case3 == "2:nd and 3:rd":
        d = ((random(20) - 1) + 10)
    lr = ((1 + (d > 9)) + (d > 19))
    blnd = 1
    blnd2 = 1
    if not kind(q2, c2, lr):
        mdpnt = givemiddleoftile(P(q, c))
        headpos = (mdpnt + P((-11 + random(21)), (-11 + random(21))))
        pnt = P(headpos.loch, headpos.locv)
        lastdir = (79 + random(201))
        points = L([pnt])
        quadstodraw = L([])
        while pnt.locv < 30000:
            dir = (149 + random(61))
            dir = lerp(lastdir, dir, 0.75)
            lastpnt = pnt
            pnt = (pnt + (degtovec(dir) * 30.0))
            lastdir = dir
            rctr = ((lastpnt + pnt) / 2.0)
            rct = (rect(rctr, rctr) + rect(-30, -25, 30, 25))
            qd = rotatetoquad(rct, lookatpoint(lastpnt, pnt))
            if random(2) == 1:
                qd = flipquadh(qd)
            points.add(pnt)
            var = random(13)
            rectdk = rect(((var - 1) * 60), 1, (var * 60), 51)
            if tb(G.skyRootsFix):
                quadstodraw.add(L([qd, rectdk, blnd]))
            else:
                layer(d).copypixels(member("fsidekelpgraf"), qd, rectdk, D({"color": G.colr, "ink": 36}))
                copypixelstoeffectcolor(G.gdLayer, d, qd, "fsidekelpgrad", rectdk, 0.5, blnd)
            blnd = (blnd * 0.85)
            tlpos = (givegridpos(pnt) + G.gRenderCameraTilePos)
            if tb(G.skyRootsFix) & (not withinboundsoflevel(tlpos)):
                return
            if not tlpos.inside(rect(1, 1, (G.gLOprops.size.loch + 1), (G.gLOprops.size.locv + 1))):
                break
            elif solidafamv(tlpos, lr) == 1:
                break
        if tb(G.skyRootsFix):
            for tmp_qdd in list(quadstodraw):
                qdd = tmp_qdd
                layer(d).copypixels(member("fsidekelpgraf"), qdd[1], qdd[2], D({"color": G.colr, "ink": 36}))
                copypixelstoeffectcolor(G.gdLayer, d, qdd[1], "fsidekelpgrad", qdd[2], 0.5, qdd[3])
        if blnd2 > 0:
            rctr = ((lastpnt + pnt) / 2.0)
            rct = (rect(rctr, rctr) + rect(-12, -36, 12, 36))
            qd = rotatetoquad(rct, lookatpoint(lastpnt, pnt))
            copypixelstoeffectcolor(G.gdLayer, d, qd, "softBrush1", member("softBrush1").rect, 0.5, blnd2)
            blnd2 = (blnd2 - 0.15)


def dakras_applybubblegrower(q=None, c=None):
    q2 = None
    c2 = None
    d = None
    lr = None
    mdpnt = None
    headpos = None
    pnt = None
    lastdir = None
    blnd = None
    blnd2 = None
    wdth = None
    searchbase = None
    quadstodraw = None
    dir = None
    lastpnt = None
    movedir = None
    tst = None
    tstpnt = None
    rctr = None
    rct = None
    qd = None
    var = None
    rectdk = None
    tlpos = None
    qdd = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    case4 = low(G.lrSup)
    if case4 == "all":
        d = random(29)
    elif case4 == "1":
        d = random(9)
    elif case4 == "2":
        d = ((random(10) - 1) + 10)
    elif case4 == "3":
        d = ((random(10) - 1) + 20)
    elif case4 == "1:st and 2:nd":
        d = random(19)
    elif case4 == "2:nd and 3:rd":
        d = ((random(20) - 1) + 10)
    lr = ((1 + (d > 9)) + (d > 19))
    if not kind(q2, c2, lr):
        mdpnt = givemiddleoftile(P(q, c))
        headpos = (mdpnt + P((-11 + random(21)), (-11 + random(21))))
        pnt = P(headpos.loch, headpos.locv)
        lastdir = (119 + random(121))
        blnd = 1
        blnd2 = 1
        wdth = 0.5
        searchbase = 50
        quadstodraw = L([])
        while pnt.locv < 30000:
            dir = (119 + random(121))
            dir = lerp(lastdir, dir, 0.35)
            lastpnt = pnt
            pnt = (pnt + (degtovec(dir) * 30.0))
            if searchbase > 0:
                movedir = P(0, 0)
                for tmp_tst in list(L([P(-1, 0), P(1, 0), P(1, 1), P(0, 1), P(-1, 1)])):
                    tst = tmp_tst
                    tstpnt = ((givegridpos(lastpnt) + G.gRenderCameraTilePos) + tst)
                    if (((tstpnt.loch > 0) & (tstpnt.loch < (G.gLOprops.size.loch - 1))) & (tstpnt.locv > 0)) & (tstpnt.locv < (G.gLOprops.size.locv - 1)):
                        movedir = (movedir + (tst * amount(tstpnt.loch, tstpnt.locv)))
                pnt = (pnt + ((movedir / 100.0) * searchbase))
                searchbase = (searchbase - 1.5)
                pnt = (lastpnt + movetopoint(lastpnt, pnt, 30.0))
            lastdir = dir
            rctr = ((lastpnt + pnt) / 2.0)
            rct = (rect(rctr, rctr) + rect((-10 * wdth), -25, (10 * wdth), 25))
            qd = rotatetoquad(rct, lookatpoint(lastpnt, pnt))
            if random(2) == 1:
                qd = flipquadh(qd)
            wdth = ((wdth + ((random(2000) / 400.0) / 2.5)) - 0.5)
            if wdth > 1.7:
                wdth = 1.7
            elif wdth < 0.3:
                wdth = 0.3
            var = random(13)
            rectdk = rect(((var - 1) * 20), 1, (var * 20), 51)
            if tb(G.skyRootsFix):
                quadstodraw.add(L([qd, rectdk, blnd]))
            else:
                layer(d).copypixels(member("bubblegrowergraf"), qd, rectdk, D({"color": G.colr, "ink": 36}))
                copypixelstoeffectcolor(G.gdLayer, d, qd, "bubblegrowergrad", rectdk, 0.5, blnd)
            blnd = (blnd * 0.9)
            if blnd2 > 0:
                rctr = ((lastpnt + pnt) / 2.0)
                rct = (rect(rctr, rctr) + rect(-12, -36, 12, 36))
                qd = rotatetoquad(rct, lookatpoint(lastpnt, pnt))
                copypixelstoeffectcolor(G.gdLayer, d, qd, "softBrush1", member("softBrush1").rect, 0.5, blnd2)
                blnd2 = (blnd2 - 0.4)
            tlpos = (givegridpos(pnt) + G.gRenderCameraTilePos)
            if tb(G.skyRootsFix) & (not withinboundsoflevel(tlpos)):
                return
            if not tlpos.inside(rect(1, 1, (G.gLOprops.size.loch + 1), (G.gLOprops.size.locv + 1))):
                break
            elif solidafamv(tlpos, lr) == 1:
                break
        if tb(G.skyRootsFix):
            for tmp_qdd in list(quadstodraw):
                qdd = tmp_qdd
                layer(d).copypixels(member("bubblegrowergraf"), qdd[1], qdd[2], D({"color": G.colr, "ink": 36}))
                copypixelstoeffectcolor(G.gdLayer, d, qdd[1], "bubblegrowergrad", qdd[2], 0.5, qdd[3])


def dakras_applyclubmoss(q=None, c=None, amount_=None):
    q2 = None
    c2 = None
    mdpnt = None
    dmin = None
    dmax = None
    a = None
    dp = None
    lr = None
    rad = None
    startpos = None
    solid_ = None
    dr = None
    vari = None
    rtrect = None
    dtrect = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    mdpnt = givemiddleoftile(P(q, c))
    case5 = low(G.lrSup)
    if case5 == "all":
        dmin = 0
        dmax = 29
    elif case5 == "1":
        dmin = 0
        dmax = 6
    elif case5 == "2":
        dmin = 10
        dmax = 16
    elif case5 == "3":
        dmin = 20
        dmax = 29
    elif case5 == "1:st and 2:nd":
        dmin = 0
        dmax = 16
    elif case5 == "2:nd and 3:rd":
        dmin = 10
        dmax = 29
    else:
        dmin = 0
        dmax = 29
    for a in span(1, div(amount_, 2)):
        dp = (random(28) - 1)
        if dp > 3:
            dp = (dp + 2)
        lr = 3
        rad = ((random(100) * 0.2) * lerp(0.2, 1.0, div(amount_, 100)))
        if dp < 10:
            lr = 1
        elif dp < 20:
            lr = 2
        startpos = (mdpnt + P((-11 + random(21)), (-11 + random(21))))
        solid_ = 0
        if solidafamv(P(q2, c2), lr) == 1:
            solid_ = 1
        if ((not solid_) & (lr < 3)) & ((dp - ((lr - 1) * 10)) > 6):
            if solidafamv(P(q2, c2), (lr + 1)) == 1:
                solid_ = 1
        if not solid_:
            for tmp_dr in list(L([P(-1, 0), P(0, -1), P(0, 1), P(1, 0)])):
                dr = tmp_dr
                if solidafamv((givegridpos((startpos + (dr * rad))) + G.gRenderCameraTilePos), lr) == 1:
                    solid_ = 1
                    break
        if ((not solid_) & (dp < 27)) & (rad > 1.2):
            for tmp_dr in list(L([P(0, 0), P(-1, 0), P(0, -1), P(0, 1), P(1, 0)])):
                dr = tmp_dr
                if not eq(layer((dp + 2)).getpixel((startpos.loch + ((dr.loch * rad) * 0.5)), (startpos.locv + ((dr.locv * rad) * 0.5))), color(255, 255, 255)):
                    rad = div(rad, 2)
                    solid_ = 1
                    break
        if solid_ == 1:
            if (dp <= dmax) & (dp >= dmin):
                vari = random(13)
                rtrect = rotatetoquad((rect(startpos, startpos) + rect((-rad), (-rad), rad, rad)), random(360))
                dtrect = rect(((vari - 1) * 20), 1, (vari * 20), 14)
                layer(dp).copypixels(member("clubMossGraf"), rtrect, dtrect, D({"color": G.colr, "ink": 36}))
                if low(G.gdLayer) != "c":
                    gradient(G.gdLayer, dp).copypixels(member("clubMossGrad"), rtrect, dtrect, D({"ink": 39}))


def dakras_applymosswall(q=None, c=None, amount_=None):
    q2 = None
    c2 = None
    mdpnt = None
    dmin = None
    dmax = None
    a = None
    dp = None
    lr = None
    rad = None
    startpos = None
    solid_ = None
    dr = None
    vari = None
    nrn = None
    rtrect = None
    dtrect = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    mdpnt = givemiddleoftile(P(q, c))
    case6 = low(G.lrSup)
    if case6 == "all":
        dmin = 0
        dmax = 29
    elif case6 == "1":
        dmin = 0
        dmax = 6
    elif case6 == "2":
        dmin = 10
        dmax = 16
    elif case6 == "3":
        dmin = 20
        dmax = 29
    elif case6 == "1:st and 2:nd":
        dmin = 0
        dmax = 16
    elif case6 == "2:nd and 3:rd":
        dmin = 10
        dmax = 29
    else:
        dmin = 0
        dmax = 29
    for a in span(1, div(amount_, 2)):
        dp = (random(28) - 1)
        if dp > 3:
            dp = (dp + 2)
        lr = 3
        rad = ((random(100) * 0.2) * lerp(0.2, 1.0, div(amount_, 100)))
        if dp < 10:
            lr = 1
        elif dp < 20:
            lr = 2
        startpos = (mdpnt + P((-11 + random(21)), (-11 + random(21))))
        solid_ = 0
        if solidafamv(P(q2, c2), lr) == 1:
            solid_ = 1
        if ((not solid_) & (lr < 3)) & ((dp - ((lr - 1) * 10)) > 6):
            if solidafamv(P(q2, c2), (lr + 1)) == 1:
                solid_ = 1
        if not solid_:
            for tmp_dr in list(L([P(-1, 0), P(0, -1), P(0, 1), P(1, 0)])):
                dr = tmp_dr
                if solidafamv((givegridpos((startpos + (dr * rad))) + G.gRenderCameraTilePos), lr) == 1:
                    solid_ = 1
                    break
        if ((not solid_) & (dp < 27)) & (rad > 1.2):
            for tmp_dr in list(L([P(0, 0), P(-1, 0), P(0, -1), P(0, 1), P(1, 0)])):
                dr = tmp_dr
                if not eq(layer((dp + 2)).getpixel((startpos.loch + ((dr.loch * rad) * 0.5)), (startpos.locv + ((dr.locv * rad) * 0.5))), color(255, 255, 255)):
                    rad = div(rad, 2)
                    solid_ = 1
                    break
        if solid_ == 1:
            if (dp <= dmax) & (dp >= dmin):
                vari = random(13)
                nrn = random(90)
                rtrect = (rect(startpos, startpos) + rect((-rad), (-rad), rad, rad))
                dtrect = rect(((vari - 1) * 20), 1, (vari * 20), 12)
                layer(dp).copypixels(member("mossSideGraf"), rtrect, dtrect, D({"color": G.colr, "ink": 36}))
                if low(G.gdLayer) != "c":
                    gradient(G.gdLayer, dp).copypixels(member("mossSideGrad"), rtrect, dtrect, D({"ink": 39}))


def cappin_applyfeztree(screenx=None, screeny=None, effectstrength=None):
    treelayer = None
    treebasepos = None
    treeleavespos = None
    treeleavesangle = None
    leavesradiusx = None
    leavesradiusy = None
    treeleavessize = None
    treelayer = 0
    case1 = low(G.lrSup)
    if case1 == "all":
        treelayer = randomrange(8, 10)
    elif case1 == "1":
        treelayer = randomrange(8, 10)
    elif case1 == "2":
        treelayer = randomrange(13, 20)
    elif case1 == "3":
        treelayer = randomrange(23, 29)
    elif case1 == "1:st and 2:nd":
        treelayer = randomrange(8, 10)
    elif case1 == "2:nd and 3:rd":
        treelayer = randomrange(13, 20)
    else:
        treelayer = randomrange(8, 13)
    treebasepos = (givemiddleoftile(P(screenx, screeny)) + P(0, 11))
    treeleavespos = (P(treebasepos.loch, treebasepos.locv) + P(randomrange(-40, 40), (-randomrange(100, 200))))
    treeleavesangle = randomrange(-40, 40)
    leavesradiusx = randomrange(20, 50)
    leavesradiusy = (leavesradiusx + randomrange(-10, 10))
    treeleavessize = P(leavesradiusx, leavesradiusy)
    drawfeztreeatposition(treebasepos, 1, treeleavespos, treeleavessize, treeleavesangle, treelayer, G.gdLayer, 1.0)


def cappin_applybraingrowers(screenx=None, screeny=None, amount_=None, upsidedown=None):
    tilex = None
    tiley = None
    midpoint = None
    tilepoint = None
    layermin = None
    layermax = None
    maxamount = None
    countintile = None
    i = None
    randomnum = None
    plant = None
    plantpos = None
    plantlayer = None
    plantgeolayer = None
    shouldplace = None
    plantsize = None
    plantradius = None
    segmentpos = None
    segmentcount = None
    segments = None
    offsetrand = None
    segment = None
    sine = None
    segmentderiv = None
    segmentindex = None
    dir = None
    stemeffectfactor = None
    blossomeffectfactor = None
    curvepoints = None
    segmentradius = None
    starteffectfactor = None
    seg = None
    factor = None
    endradius = None
    endeffectfactor = None
    deriv = None
    leavespos = None
    leavespos2 = None
    leafdeg = None
    leafcount = None
    leafblob = None
    blobpos = None
    factor2 = None
    efct = None
    drawrec = None
    leaf = None
    leafpos = None
    leafsize = None
    variant = None
    spriterect = None
    weirdleafspancount = None
    weirdleafspan = None
    spansize = None
    spanstart = None
    prevpnt = None
    distancesincelastleaf = None
    curveindex = None
    pnt = None
    tilex = (screenx + G.gRenderCameraTilePos.loch)
    tiley = (screeny + G.gRenderCameraTilePos.locv)
    midpoint = givemiddleoftile(P(screenx, screeny))
    tilepoint = (midpoint + G.gRenderCameraTilePos)
    layermin = 0
    layermax = 29
    case2 = low(G.lrSup)
    if case2 == "all":
        layermin = 0
        layermax = 29
    elif case2 == "1":
        layermin = 0
        layermax = 6
    elif case2 == "2":
        layermin = 10
        layermax = 16
    elif case2 == "3":
        layermin = 20
        layermax = 29
    elif case2 == "1:st and 2:nd":
        layermin = 0
        layermax = 16
    elif case2 == "2:nd and 3:rd":
        layermin = 10
        layermax = 29
    else:
        layermin = 0
        layermax = 29
    maxamount = 3
    countintile = 0
    for i in span(0, maxamount):
        randomnum = randomrange(0, 150)
        if randomnum < amount_:
            countintile = (countintile + 1)
    if countintile <= 1:
        return
    countintile = (countintile * max(1, ((layermin - layermax) / 10.0)))
    for plant in span(0, countintile):
        plantpos = (midpoint + P(randomrange(-10, 10), 10))
        if tb(upsidedown):
            plantpos = (midpoint + P(randomrange(-10, 10), -10))
        plantlayer = randomrange(layermin, layermax)
        plantgeolayer = 0
        if plantlayer < 10:
            plantgeolayer = 1
        elif plantlayer < 20:
            plantgeolayer = 2
        else:
            plantgeolayer = 3
        shouldplace = (solidafamv((givegridpos(midpoint) + G.gRenderCameraTilePos), plantgeolayer) != 1)
        if tb(upsidedown):
            shouldplace = (tb(shouldplace) & (solidafamv((givegridpos((midpoint + P(0, -20))) + G.gRenderCameraTilePos), plantgeolayer) == 1))
        else:
            shouldplace = (tb(shouldplace) & (solidafamv((givegridpos((midpoint + P(0, 20))) + G.gRenderCameraTilePos), plantgeolayer) == 1))
        if tb(shouldplace):
            plantsize = ((randomrange(0, amount_) + randomrange(0, amount_)) / 200.0)
            plantsize = (plantsize * plantsize)
            plantradius = lerp(2, 4, plantsize)
            segmentpos = plantpos
            segmentcount = lerp(2, 10, plantsize)
            segments = L([])
            offsetrand = (((randomrange(0, 10000) / 10000.0) * 3.1416) * 2)
            for segment in span(0, segmentcount):
                segments.add(segmentpos)
                sine = sin(((segment * 10.0) + offsetrand))
                if tb(upsidedown):
                    segmentpos = (segmentpos - (degtovec(((sine * 50) + lerp(-5.0, 5.0, (randomrange(0, 10000) / 10000.0)))) * randomrange(5, 60)))
                else:
                    segmentpos = (segmentpos + (degtovec(((sine * 50) + lerp(-5.0, 5.0, (randomrange(0, 10000) / 10000.0)))) * randomrange(5, 60)))
            segmentderiv = L([P(0, -1)])
            tmp_segmentIndex = 2
            while tmp_segmentIndex <= (segments.count - 1):
                segmentindex = tmp_segmentIndex
                dir = (segments[(segmentindex + 1)] - segments[(segmentindex - 1)])
                segmentderiv.add((dir * 0.2))
                tmp_segmentIndex = toint(segmentindex) + 1
            segmentderiv.add(segmentderiv[segmentderiv.count])
            stemeffectfactor = 0.4
            blossomeffectfactor = 0.9
            curvepoints = L([])
            segmentradius = (plantradius * 2.0)
            starteffectfactor = 0.0
            for seg in span(2, segments.count):
                factor = (1.0 - div(seg, segments.count))
                endradius = (lerp(plantradius, (plantradius * 0.7), (1.0 - (factor * factor))) + lerp(-0.5, 0.5, (randomrange(0, 10000) / 10000.0)))
                endeffectfactor = lerp(stemeffectfactor, 0.0, factor)
                deriv = P(0, -1)
                if tb(upsidedown):
                    deriv = P(0, 1)
                cappin_drawweirdlittlewiggle(0.5, segments[(seg - 1)], plantlayer, segmentradius, ((deriv * mag(segmentderiv[(seg - 1)])) * 0.5), lsqrt(starteffectfactor), segments[seg], plantlayer, endradius, ((deriv * mag(segmentderiv[seg])) * 0.5), lsqrt(endeffectfactor), G.colr, curvepoints)
                segmentradius = endradius
                starteffectfactor = endeffectfactor
            leavespos = segments[segments.count]
            leavespos2 = (leavespos + (div(segmentderiv[segments.count], mag(segmentderiv[segments.count])) * lerp(20, 50, plantsize)))
            dir = (leavespos2 - leavespos)
            dir = div(dir, mag(dir))
            leafdeg = vectodeg(dir)
            leafcount = randomrange(2, 6)
            if tb(upsidedown):
                leafdeg = (leafdeg + 180)
            if randomrange(0, 3) != 1:
                for leafblob in span(-2, 8):
                    factor = (leafblob / 9.0)
                    blobpos = lerpvector(leavespos, leavespos2, factor)
                    factor2 = (4 * (factor - (factor * factor)))
                    G.blobSize = lerp((plantradius * 1.0), (plantradius * 1.2), (factor2 * factor2))
                    efct = lerp(lsqrt(stemeffectfactor), blossomeffectfactor, factor2)
                    if factor > 0.5:
                        efct = lerp(0.0, blossomeffectfactor, factor2)
                    drawrec = rect((blobpos.loch - G.blobSize), (blobpos.locv - G.blobSize), (blobpos.loch + G.blobSize), (blobpos.locv + G.blobSize))
                    drawrec = rotatetoquad(drawrec, random(360))
                    member(cat("layer", plantlayer)).copypixels(member("lumpyCircle"), drawrec, member("lumpyCircle").rect, D({"color": G.colr, "ink": 36}))
                    copypixelstoeffectcolor(G.gdLayer, plantlayer, drawrec, "EfctGradient", rect(0, toint(((1 - efct) * 100)), 1, (toint(((1 - efct) * 100)) + 1)), 0.5)
                for leaf in span(1, leafcount):
                    factor = (leaf / tofloat((leafcount + 1.0)))
                    leafpos = lerpvector(leavespos, leavespos2, clamp((factor + (randomrange(-100, 100) / 1000.0)), 0, 1))
                    leafsize = lerp(0.1, 0.8, (6.75 * ((factor * factor) - ((factor * factor) * factor))))
                    drawrec = rect((leafpos.loch - (12 * leafsize)), (leafpos.locv - (6 * leafsize)), (leafpos.loch + (12 * leafsize)), (leafpos.locv + (6 * leafsize)))
                    drawrec = rotatetoquad(drawrec, (leafdeg + randomrange(-5, 5)))
                    efct = lerp(lsqrt(stemeffectfactor), blossomeffectfactor, (4 * (factor - (factor * factor))))
                    if factor > 0.5:
                        efct = lerp(0.0, blossomeffectfactor, (4 * (factor - (factor * factor))))
                    variant = randomrange(0, 2)
                    spriterect = rect(0, (1 + (variant * 12)), 24, (1 + ((variant + 1) * 12)))
                    member(cat("layer", plantlayer)).copypixels(member("BrainGrowerGraf"), drawrec, spriterect, D({"color": G.colr, "ink": 36}))
                    copypixelstoeffectcolor(G.gdLayer, plantlayer, drawrec, "EfctGradient", rect(0, toint(((1 - efct) * 100)), 1, (toint(((1 - efct) * 100)) + 1)), 0.5)
                    copypixelstoeffectcolor(G.gdLayer, plantlayer, drawrec, "BrainGrowerGrad", spriterect, 0.5)
            if (plantsize > 0.3) & (randomrange(1, 5) != 2):
                weirdleafspancount = randomrange(0, 3)
                for weirdleafspan in span(0, weirdleafspancount):
                    spansize = randomrange(10, 70)
                    spanstart = randomrange(2, (curvepoints.count - (spansize + 1)))
                    prevpnt = curvepoints[spanstart][1]
                    distancesincelastleaf = -1
                    for leaf in span(0, spansize):
                        factor = (leaf / tofloat(spansize))
                        curveindex = (spanstart + leaf)
                        pnt = curvepoints[curveindex][1]
                        distancesincelastleaf = (distancesincelastleaf + mag((pnt - prevpnt)))
                        if (distancesincelastleaf == -1) | (distancesincelastleaf > 8):
                            distancesincelastleaf = 0
                            leafsize = lerp(0.5, 1.0, (4 * (factor - (factor * factor))))
                            leafdeg = vectodeg((curvepoints[(curveindex - 1)][1] - curvepoints[(curveindex + 1)][1]))
                            if tb(upsidedown):
                                leafdeg = (leafdeg + 180)
                            drawrec = rect((pnt.loch - (12 * leafsize)), (pnt.locv - (6 * leafsize)), (pnt.loch + (12 * leafsize)), (pnt.locv + (6 * leafsize)))
                            drawrec = rotatetoquad(drawrec, (leafdeg + randomrange(-10, 10)))
                            efct = curvepoints[curveindex][3]
                            variant = randomrange(0, 2)
                            spriterect = rect(0, (1 + (variant * 12)), 24, (13 + (variant * 12)))
                            member(cat("layer", plantlayer)).copypixels(member("BrainGrowerGraf"), drawrec, spriterect, D({"color": G.colr, "ink": 36}))
                            copypixelstoeffectcolor(G.gdLayer, plantlayer, drawrec, "EfctGradient", rect(0, toint(((1 - efct) * 100)), 1, (toint(((1 - efct) * 100)) + 1)), 0.5)
                            copypixelstoeffectcolor(G.gdLayer, plantlayer, drawrec, "BrainGrowerGrad", spriterect, 0.5)
                        prevpnt = pnt


def cappin_drawweirdlittlewiggle(res=None, pnt1=None, lyr1=None, rad1=None, v1=None, e1=None, pnt2=None, lyr2=None, rad2=None, v2=None, e2=None, col=None, curvepoints=None):
    pointdist = None
    iterations = None
    iteration = None
    factor = None
    pnt = None
    lyr = None
    rad = None
    offsetsine = None
    offsetamount = None
    efct = None
    drawrec = None
    pointdist = distancebetweenpoints(pnt1, pnt2)
    iterations = div(pointdist, res)
    for iteration in span(0, toint(iterations)):
        factor = (tofloat(iteration) / tofloat(iterations))
        pnt = hermiteinterpolation(pnt1, v1, pnt2, v2, factor)
        lyr = toint(lerp(lyr1, lyr2, factor))
        rad = lerp(rad1, rad2, factor)
        offsetsine = sin(((factor * 3.1416) * 4))
        offsetamount = (rad * 0.2)
        rad = (rad + lerp((-offsetamount), offsetamount, offsetsine))
        efct = lerp(e1, e2, ((factor + lerp(-0.1, 0.1, div(random(1000), 1000))) + lerp(-0.05, 0.05, offsetsine)))
        curvepoints.add(L([pnt, rad, efct]))
        drawrec = rect((pnt.loch - rad), (pnt.locv - rad), (pnt.loch + rad), (pnt.locv + rad))
        drawrec = rotatetoquad(drawrec, random(360))
        member(cat("layer", lyr)).copypixels(member("lumpyCircle"), drawrec, member("lumpyCircle").rect, D({"color": col, "ink": 36}))
        copypixelstoeffectcolor(G.gdLayer, lyr, drawrec, "EfctGradient", rect(0, toint(((1.0 - efct) * 100)), 1, (toint(((1.0 - efct) * 100)) + 1)), 0.5)


def cappin_applymeatblobs(screenx=None, screeny=None, amount_=None):
    tilex = None
    tiley = None
    midpoint = None
    tilepoint = None
    layermin = None
    layermax = None
    countintile = None
    blobminsize = None
    blobmaxsize = None
    blobcutoffsize = None
    initialsize = None
    blob = None
    blobdepth = None
    bloblayer = None
    blobpos = None
    blobgeolayer = None
    solid_ = None
    growdanglybits = None
    sizemultiplier = None
    dir = None
    baselayer = None
    distancefrombaselayer = None
    testoffset = None
    shoulddraw = None
    lerpfactor = None
    danglepos = None
    dangleposbottom = None
    danglelayer = None
    deriv = None
    dangleradius = None
    dangleendradius = None
    attached = None
    attachmentdirection = None
    ropelayer = None
    ropepos = None
    ropegeolayer = None
    foundend = None
    ropeendlayer = None
    ropeendpos = None
    maxattempts = None
    attempt = None
    ropeendgeolayer = None
    slackpos = None
    wireradiusmin = None
    wireradiusmax = None
    lastpos = None
    lastlayer = None
    lastwireradius = None
    t = None
    f = None
    lerp1p = None
    lerp2p = None
    currentpos = None
    currentlayer = None
    wireradius = None
    tilex = (screenx + G.gRenderCameraTilePos.loch)
    tiley = (screeny + G.gRenderCameraTilePos.locv)
    midpoint = givemiddleoftile(P(screenx, screeny))
    tilepoint = (midpoint + G.gRenderCameraTilePos)
    layermin = 0
    layermax = 29
    case3 = low(G.lrSup)
    if case3 == "all":
        layermin = 0
        layermax = 29
    elif case3 == "1":
        layermin = 0
        layermax = 6
    elif case3 == "2":
        layermin = 10
        layermax = 16
    elif case3 == "3":
        layermin = 20
        layermax = 29
    elif case3 == "1:st and 2:nd":
        layermin = 0
        layermax = 16
    elif case3 == "2:nd and 3:rd":
        layermin = 10
        layermax = 29
    else:
        layermin = 0
        layermax = 29
    countintile = (amount_ / 100.0)
    countintile = ((countintile * countintile) * 50.0)
    blobminsize = 10
    blobmaxsize = 12.5
    blobcutoffsize = 6
    initialsize = 1.8
    if G.blobSize == 2:
        blobminsize = 10
        blobmaxsize = 12.5
        initialsize = 1.0
        blobcutoffsize = 4
    elif G.blobSize == 1:
        blobminsize = 5
        blobmaxsize = 6.25
        initialsize = 1.2
        blobcutoffsize = 3
    for blob in span(1, countintile):
        G.blobSize = randomrange(blobminsize, blobmaxsize)
        blobdepth = toint(maprange(blobminsize, blobmaxsize, 3, 6, G.blobSize))
        bloblayer = randomrange((layermin + toint((blobdepth * 0.5))), (layermax - blobdepth))
        blobpos = (midpoint + P(randomrange(-10, 10), randomrange(-10, 10)))
        blobgeolayer = 3
        if (bloblayer - (blobdepth * 0.6)) < 10:
            blobgeolayer = 1
        elif (bloblayer - (blobdepth * 0.6)) < 20:
            blobgeolayer = 2
        solid_ = 0
        growdanglybits = 0
        sizemultiplier = initialsize
        for tmp_dir in list(L([P(0, -1), P(-1, 0), P(1, 0), P(0, 1)])):
            dir = tmp_dir
            if solidafamv((givegridpos((blobpos + (dir * G.blobSize))) + G.gRenderCameraTilePos), blobgeolayer) == 1:
                if eq(dir, P(0, -1)):
                    sizemultiplier = (sizemultiplier * 2)
                    growdanglybits = 1
                elif (eq(dir, P(-1, 1))) | (eq(dir, P(1, 1))):
                    sizemultiplier = (sizemultiplier * 1.33)
                solid_ = 1
                break
        if (G.growOnWalls == 1) & (solid_ != 1):
            if tb(solidafamv((givegridpos(blobpos) + G.gRenderCameraTilePos), min(3, (blobgeolayer + 1)))):
                solid_ = 1
                growdanglybits = 1
                sizemultiplier = (sizemultiplier * 1.1)
        if (((not solid_) & tb(solidafamv((givegridpos(blobpos) + G.gRenderCameraTilePos), min(3, (blobgeolayer + 1))))) & (bloblayer > 5)) & (G.needsAttach != 1):
            baselayer = ((blobgeolayer - 1) * 10)
            distancefrombaselayer = (abs((baselayer - bloblayer)) / 10.0)
            testoffset = randomrange(G.blobSize, max(G.blobSize, (distancefrombaselayer * 60)))
            sizemultiplier = lerp(initialsize, (initialsize * 0.7), distancefrombaselayer)
            for tmp_dir in list(L([P(0, -1), P(-1, 0), P(1, 0), P(0, 1)])):
                dir = tmp_dir
                if solidafamv((givegridpos((blobpos + (dir * testoffset))) + G.gRenderCameraTilePos), blobgeolayer) == 1:
                    if eq(dir, P(0, -1)):
                        sizemultiplier = (sizemultiplier * 2)
                    elif (eq(dir, P(-1, 1))) | (eq(dir, P(1, 1))):
                        sizemultiplier = (sizemultiplier * 1.33)
                    solid_ = 1
                    break
            growdanglybits = 0
        if G.needsAttach != 1:
            solid_ = 1
        if solidafamv((givegridpos(blobpos) + G.gRenderCameraTilePos), blobgeolayer) == 1:
            solid_ = 0
        if random(100) == 2:
            G.blobSize = (G.blobSize + lerp(2, 5, (tofloat(random(10000)) / 10000.0)))
        if (solid_ == 1) & ((G.blobSize * sizemultiplier) > blobcutoffsize):
            drawlumpysphereatpoint(blobpos, bloblayer, (G.blobSize * sizemultiplier), (blobdepth * min(sizemultiplier, 1)), color(0, 255, 0))
        if (growdanglybits == 1) & (solid_ == 1):
            shoulddraw = randomrange(0, 3)
            if shoulddraw == 1:
                lerpfactor = (tofloat(random(10000)) / 10000.0)
                danglepos = blobpos
                dangleposbottom = (danglepos + P(0, randomrange(20, 100)))
                danglelayer = randomrange(bloblayer, (bloblayer - blobdepth))
                deriv = P(0, 1)
                dangleradius = randomrange(0.2, 1)
                dangleendradius = (dangleradius + randomrange(1.2, 4))
                drawlumpysphereline(1, danglepos, danglelayer, dangleradius, 0, dangleposbottom, danglelayer, dangleendradius, 2, color(0, 255, 0))
    if amount_ > 25:
        attached = 0
        attachmentdirection = P(0, 0)
        ropelayer = randomrange(layermin, layermax)
        ropepos = midpoint
        ropegeolayer = 3
        if ropelayer < 10:
            ropegeolayer = 1
        elif ropelayer < 20:
            ropegeolayer = 2
        for tmp_dir in list(L([P(0, -1)])):
            dir = tmp_dir
            if solidafamv((givegridpos((ropepos + (dir * 20))) + G.gRenderCameraTilePos), ropegeolayer) == 1:
                attached = 1
                attachmentdirection = dir
                break
        if solidafamv((givegridpos(ropepos) + G.gRenderCameraTilePos), ropegeolayer) == 1:
            attached = 0
        foundend = 0
        ropeendlayer = 0
        ropeendpos = P(0, 0)
        if attached == 1:
            maxattempts = 100
            for attempt in span(1, maxattempts):
                ropeendpos = (ropepos + (P(randomrange(-10, 10), randomrange(-3, 3)) * 20))
                ropeendlayer = randomrange(((ropegeolayer - 1) * 10), (ropegeolayer * 10))
                ropeendgeolayer = ropegeolayer
                if solidafamv((givegridpos(ropeendpos) + G.gRenderCameraTilePos), ropeendgeolayer) != 1:
                    for tmp_dir in list(L([P(0, -1)])):
                        dir = tmp_dir
                        if solidafamv((givegridpos((ropeendpos + (dir * 20))) + G.gRenderCameraTilePos), ropeendgeolayer) == 1:
                            foundend = 1
                            ropeendpos = (ropeendpos + (dir * 10))
                            break
                if foundend == 1:
                    break
        if foundend == 1:
            writemessage("rope!")
            ropepos = (ropepos + (attachmentdirection * 10))
            slackpos = (lerpvector(ropepos, ropeendpos, 0.5) + P(0, randomrange(120, 200)))
            wireradiusmin = randomrange(1, 2)
            wireradiusmax = (wireradiusmin + 5)
            lastpos = ropepos
            lastlayer = ropelayer
            lastwireradius = wireradiusmax
            for t in span(1, 8):
                f = (tofloat(t) / 8.0)
                lerp1p = lerpvector(ropepos, slackpos, f)
                lerp2p = lerpvector(slackpos, ropeendpos, f)
                currentpos = lerpvector(lerp1p, lerp2p, f)
                currentlayer = toint(lerp(ropelayer, ropeendlayer, f))
                wireradius = (abs((f - 0.5)) * 2.0)
                wireradius = clamp(maprange(1.0, 0.3, 1.0, 0.0, wireradius), 0.0, 1.0)
                wireradius = lerp(wireradiusmin, wireradiusmax, (wireradius * wireradius))
                wireradius = (wireradius + randomrange(-1, 0))
                drawlumpysphereline(1, lastpos, lastlayer, lastwireradius, 0, currentpos, currentlayer, wireradius, 0, color(0, 255, 0))
                lastpos = currentpos
                lastlayer = currentlayer
                lastwireradius = wireradius


def nautillo_applyfuzzygrower(q=None, c=None):
    q2 = None
    c2 = None
    d = None
    lr = None
    mdpnt = None
    headpos = None
    pnt = None
    lastdir = None
    blnd = None
    blnd2 = None
    wdth = None
    searchbase = None
    quadstodraw = None
    dir = None
    lastpnt = None
    movedir = None
    tst = None
    tstpnt = None
    rct = None
    qd = None
    var = None
    tdrect = None
    rctr = None
    tlpos = None
    qdd = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    case1 = low(G.lrSup)
    if case1 == "all":
        d = random(29)
    elif case1 == "1":
        d = random(9)
    elif case1 == "2":
        d = ((random(10) - 1) + 10)
    elif case1 == "3":
        d = ((random(10) - 1) + 20)
    elif case1 == "1:st and 2:nd":
        d = random(19)
    elif case1 == "2:nd and 3:rd":
        d = ((random(20) - 1) + 10)
    else:
        d = random(29)
    lr = ((1 + (d > 9)) + (d > 19))
    if not kind(q2, c2, lr):
        mdpnt = givemiddleoftile(P(q, c))
        headpos = (mdpnt + P((-11 + random(21)), (-11 + random(21))))
        pnt = P(headpos.loch, headpos.locv)
        lastdir = (119 + random(121))
        blnd = 1
        blnd2 = 1
        wdth = 0.3
        searchbase = 50
        quadstodraw = L([])
        while pnt.locv < 30000:
            dir = (30 + random(300))
            dir = lerp(lastdir, dir, 0.35)
            lastpnt = pnt
            pnt = (pnt + (degtovec(dir) * 30.0))
            if searchbase > 0:
                movedir = P(0, 0)
                for tmp_tst in list(L([P(-1, 0), P(1, 0), P(1, 1), P(0, 1), P(-1, 1)])):
                    tst = tmp_tst
                    tstpnt = ((givegridpos(lastpnt) + G.gRenderCameraTilePos) + tst)
                    if (((tstpnt.loch > 0) & (tstpnt.loch < (G.gLOprops.size.loch - 1))) & (tstpnt.locv > 0)) & (tstpnt.locv < (G.gLOprops.size.locv - 1)):
                        movedir = (movedir + (tst * amount(tstpnt.loch, tstpnt.locv)))
                pnt = (pnt + ((movedir / 100.0) * searchbase))
                searchbase = (searchbase - 1.5)
                pnt = (lastpnt + movetopoint(lastpnt, pnt, 30.0))
            lastdir = dir
            rct = ((lastpnt + pnt) / 2.0)
            rct = rect(rct, rct)
            rct = (rct + rect((-10 * wdth), -25, (10 * wdth), 25))
            qd = rotatetoquad(rct, lookatpoint(lastpnt, pnt))
            if random(2) == 1:
                qd = flipquadh(qd)
            wdth = (wdth + ((random(1000) / 1000.0) / 5.0))
            if wdth > 1:
                wdth = 1
            var = random(13)
            tdrect = rect(((var - 1) * 20), 1, (var * 20), 51)
            if tb(G.skyRootsFix):
                quadstodraw.add(L([qd, tdrect, blnd]))
            else:
                layer(d).copypixels(member("fuzzyBushGraf"), qd, tdrect, D({"color": G.colr, "ink": 36}))
                copypixelstoeffectcolor(G.gdLayer, d, qd, "fuzzyBushGrad", tdrect, 0.5, blnd)
            blnd = (blnd * 0.5)
            if blnd2 > 0:
                rctr = ((lastpnt + pnt) / 2.0)
                rct = (rect(rctr, rctr) + rect(-12, -36, 12, 36))
                qd = rotatetoquad(rct, lookatpoint(lastpnt, pnt))
                copypixelstoeffectcolor(G.gdLayer, d, qd, "softBrush1", member("softBrush1").rect, 0.5, blnd2)
                blnd2 = (blnd2 - 0.15)
            tlpos = (givegridpos(pnt) + G.gRenderCameraTilePos)
            if tb(G.skyRootsFix) & (not withinboundsoflevel(tlpos)):
                return
            if not tlpos.inside(rect(1, 1, (G.gLOprops.size.loch + 1), (G.gLOprops.size.locv + 1))):
                break
            elif solidafamv(tlpos, lr) == 1:
                break
        if tb(G.skyRootsFix):
            for tmp_qdd in list(quadstodraw):
                qdd = tmp_qdd
                layer(d).copypixels(member("fuzzyBushGraf"), qdd[1], qdd[2], D({"color": G.colr, "ink": 36}))
                copypixelstoeffectcolor(G.gdLayer, d, qdd[1], "fuzzyBushGrad", qdd[2], 0.5, qdd[3])


def nautillo_applyhorrorgrower(q=None, c=None, eftc=None):
    q2 = None
    c2 = None
    d = None
    lr = None
    mdpnt = None
    headpos = None
    pnt = None
    lastdir = None
    blnd = None
    blnd2 = None
    wdth = None
    searchbase = None
    quadstodraw = None
    dir = None
    lastpnt = None
    movedir = None
    tst = None
    tstpnt = None
    rct = None
    qd = None
    var = None
    tlpos = None
    qdd = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    case2 = low(G.lrSup)
    if case2 == "all":
        d = random(29)
    elif case2 == "1":
        d = random(9)
    elif case2 == "2":
        d = ((random(10) - 1) + 10)
    elif case2 == "3":
        d = ((random(10) - 1) + 20)
    elif case2 == "1:st and 2:nd":
        d = random(19)
    elif case2 == "2:nd and 3:rd":
        d = ((random(20) - 1) + 10)
    else:
        d = random(29)
    lr = ((1 + (d > 9)) + (d > 19))
    if not kind(q2, c2, lr):
        mdpnt = givemiddleoftile(P(q, c))
        headpos = (mdpnt + P((-11 + random(21)), (-11 + random(21))))
        pnt = P(headpos.loch, headpos.locv)
        lastdir = (119 + random(121))
        blnd = 1
        blnd2 = 0.75
        wdth = 0.5
        searchbase = 250
        quadstodraw = L([])
        while pnt.locv < 30000:
            dir = (-70 + random(500))
            dir = lerp(lastdir, dir, 0.35)
            lastpnt = pnt
            pnt = (pnt + (degtovec(dir) * 30.0))
            if searchbase > 0:
                movedir = P(0, 0)
                for tmp_tst in list(L([P(-1, 0), P(1, 0), P(1, 1), P(0, 1), P(-1, 1)])):
                    tst = tmp_tst
                    tstpnt = ((givegridpos(lastpnt) + G.gRenderCameraTilePos) + tst)
                    if (((tstpnt.loch > 0) & (tstpnt.loch < (G.gLOprops.size.loch - 1))) & (tstpnt.locv > 0)) & (tstpnt.locv < (G.gLOprops.size.locv - 1)):
                        movedir = (movedir + (tst * amount(tstpnt.loch, tstpnt.locv)))
                pnt = (pnt + ((movedir / 100.0) * searchbase))
                searchbase = (searchbase - 1.5)
                pnt = (lastpnt + movetopoint(lastpnt, pnt, 30.0))
            lastdir = dir
            rct = ((lastpnt + pnt) / 2.0)
            rct = rect(rct, rct)
            rct = (rct + rect((-10 * wdth), -25, (10 * wdth), 25))
            qd = rotatetoquad(rct, lookatpoint(lastpnt, pnt))
            if random(2) == 1:
                qd = flipquadh(qd)
            wdth = (wdth + ((random(1000) / 1000.0) / 5.0))
            if wdth > 1:
                wdth = 1
            var = random(13)
            if tb(G.skyRootsFix):
                quadstodraw.add(L([qd, rect(((var - 1) * 20), 1, (var * 20), 51), blnd]))
            else:
                layer(d).copypixels(member("fuzzyBushGraf"), qd, rect(((var - 1) * 20), 1, (var * 20), 51), D({"color": G.colr, "ink": 36}))
                copypixelstoeffectcolor(G.gdLayer, d, qd, "fuzzyBushGrad", rect(((var - 1) * 20), 1, (var * 20), 51), 0.5, blnd)
            blnd = (blnd * 0.1)
            if blnd2 > 0:
                rct = ((lastpnt + pnt) / 2.0)
                rct = rect(rct, rct)
                rct = (rct + rect(-12, -36, 12, 36))
                qd = rotatetoquad(rct, lookatpoint(lastpnt, pnt))
                copypixelstoeffectcolor(G.gdLayer, d, qd, "softBrush1", member("softBrush1").rect, 0.5, blnd2)
                blnd2 = (blnd2 - 0.09)
            tlpos = (givegridpos(pnt) + G.gRenderCameraTilePos)
            if tb(G.skyRootsFix) & (not withinboundsoflevel(tlpos)):
                return
            if not tlpos.inside(rect(1, 1, (G.gLOprops.size.loch + 1), (G.gLOprops.size.locv + 1))):
                break
            elif solidafamv(tlpos, lr) == 1:
                break
        if tb(G.skyRootsFix):
            for tmp_qdd in list(quadstodraw):
                qdd = tmp_qdd
                layer(d).copypixels(member("fuzzyBushGraf"), qdd[1], qdd[2], D({"color": G.colr, "ink": 36}))
                copypixelstoeffectcolor(G.gdLayer, d, qdd[1], "fuzzyBushGrad", qdd[2], 0.5, qdd[3])


def nautillo_applymeatgrower(q=None, c=None, eftc=None):
    q2 = None
    c2 = None
    d = None
    lr = None
    mdpnt = None
    headpos = None
    pnt = None
    lastdir = None
    blnd = None
    blnd2 = None
    wdth = None
    searchbase = None
    quadstodraw = None
    dir = None
    lastpnt = None
    rct = None
    qd = None
    var = None
    tlpos = None
    qdd = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    case3 = low(G.lrSup)
    if case3 == "all":
        d = random(29)
    elif case3 == "1":
        d = random(9)
    elif case3 == "2":
        d = ((random(10) - 1) + 10)
    elif case3 == "3":
        d = ((random(10) - 1) + 20)
    elif case3 == "1:st and 2:nd":
        d = random(19)
    elif case3 == "2:nd and 3:rd":
        d = ((random(20) - 1) + 10)
    else:
        d = random(29)
    lr = ((1 + (d > 9)) + (d > 19))
    if not kind(q2, c2, lr):
        mdpnt = givemiddleoftile(P(q, c))
        headpos = (mdpnt + P((-11 + random(21)), (-11 + random(21))))
        pnt = P(headpos.loch, headpos.locv)
        lastdir = (80 + random(200))
        blnd = 1
        blnd2 = 1
        wdth = 0.3
        searchbase = 100
        quadstodraw = L([])
        while pnt.locv < 30000:
            dir = (-20 + random(400))
            dir = lerp(lastdir, dir, 0.25)
            lastpnt = pnt
            pnt = (pnt + (degtovec(dir) * 30.0))
            lastdir = dir
            rct = ((lastpnt + pnt) / 2.0)
            rct = rect(rct, rct)
            rct = (rct + rect((-30 * wdth), -25, (30 * wdth), 25))
            qd = rotatetoquad(rct, lookatpoint(lastpnt, pnt))
            if random(2) == 1:
                qd = flipquadh(qd)
            wdth = (wdth + ((random(1000) / 1000.0) / 5.0))
            if wdth > 1:
                wdth = 1
            var = random(13)
            if tb(G.skyRootsFix):
                quadstodraw.add(L([qd, rect(((var - 1) * 60), 1, (var * 60), 51), blnd]))
            else:
                layer(d).copypixels(member("meatGrowGraf"), qd, rect(((var - 1) * 60), 1, (var * 60), 51), D({"color": G.colr, "ink": 36}))
                copypixelstoeffectcolor(G.gdLayer, d, qd, "meatGrowGrad", rect(((var - 1) * 60), 1, (var * 60), 51), 0.5, blnd)
            blnd = (blnd * 0.9)
            if blnd2 > 0:
                rct = ((lastpnt + pnt) / 2.0)
                rct = rect(rct, rct)
                rct = (rct + rect(-12, -36, 12, 36))
                qd = rotatetoquad(rct, lookatpoint(lastpnt, pnt))
                blnd2 = (blnd2 - 0.15)
            tlpos = (givegridpos(pnt) + G.gRenderCameraTilePos)
            if tb(G.skyRootsFix) & (not withinboundsoflevel(tlpos)):
                return
            if not tlpos.inside(rect(1, 1, (G.gLOprops.size.loch + 1), (G.gLOprops.size.locv + 1))):
                break
            elif solidafamv(tlpos, lr) == 1:
                break
        if tb(G.skyRootsFix):
            for tmp_qdd in list(quadstodraw):
                qdd = tmp_qdd
                layer(d).copypixels(member("meatGrowGraf"), qdd[1], qdd[2], D({"color": G.colr, "ink": 36}))
                copypixelstoeffectcolor(G.gdLayer, d, qdd[1], "meatGrowGrad", qdd[2], 0.5, qdd[3])


def nautillo_applyleafgrower(q=None, c=None, eftc=None):
    q2 = None
    c2 = None
    d = None
    lr = None
    mdpnt = None
    headpos = None
    pnt = None
    lastdir = None
    blnd = None
    blnd2 = None
    wdth = None
    searchbase = None
    quadstodraw = None
    dir = None
    lastpnt = None
    movedir = None
    tst = None
    tstpnt = None
    rct = None
    qd = None
    var = None
    tlpos = None
    qdd = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    case4 = low(G.lrSup)
    if case4 == "all":
        d = random(29)
    elif case4 == "1":
        d = random(9)
    elif case4 == "2":
        d = ((random(10) - 1) + 10)
    elif case4 == "3":
        d = ((random(10) - 1) + 20)
    elif case4 == "1:st and 2:nd":
        d = random(19)
    elif case4 == "2:nd and 3:rd":
        d = ((random(20) - 1) + 10)
    else:
        d = random(29)
    lr = ((1 + (d > 9)) + (d > 19))
    if not kind(q2, c2, lr):
        mdpnt = givemiddleoftile(P(q, c))
        headpos = (mdpnt + P((-11 + random(21)), (-11 + random(21))))
        pnt = P(headpos.loch, headpos.locv)
        lastdir = (80 + random(200))
        blnd = 1
        blnd2 = 1
        wdth = 0.65
        searchbase = 50
        quadstodraw = L([])
        while pnt.locv < 30000:
            dir = (119 + random(121))
            dir = lerp(lastdir, dir, 0.35)
            lastpnt = pnt
            pnt = (pnt + (degtovec(dir) * 30.0))
            if searchbase > 0:
                movedir = P(0, 0)
                for tmp_tst in list(L([P(-1, 0), P(1, 0), P(1, 1), P(0, 1), P(-1, 1)])):
                    tst = tmp_tst
                    tstpnt = ((givegridpos(lastpnt) + G.gRenderCameraTilePos) + tst)
                    if (((tstpnt.loch > 0) & (tstpnt.loch < (G.gLOprops.size.loch - 1))) & (tstpnt.locv > 0)) & (tstpnt.locv < (G.gLOprops.size.locv - 1)):
                        movedir = (movedir + (tst * amount(tstpnt.loch, tstpnt.locv)))
                pnt = (pnt + ((movedir / 100.0) * searchbase))
                searchbase = (searchbase - 1.5)
                pnt = (lastpnt + movetopoint(lastpnt, pnt, 30.0))
            lastdir = dir
            rct = ((lastpnt + pnt) / 2.0)
            rct = rect(rct, rct)
            rct = (rct + rect((-10 * wdth), -25, (10 * wdth), 25))
            qd = rotatetoquad(rct, lookatpoint(lastpnt, pnt))
            if random(2) == 1:
                qd = flipquadh(qd)
            wdth = (wdth + ((random(1000) / 1000.0) / 5.0))
            if wdth > 1:
                wdth = 1
            var = random(13)
            if tb(G.skyRootsFix):
                quadstodraw.add(L([qd, rect(((var - 1) * 20), 1, (var * 20), 51), blnd]))
            else:
                layer(d).copypixels(member("leafBushGraf"), qd, rect(((var - 1) * 20), 1, (var * 20), 51), D({"color": G.colr, "ink": 36}))
                copypixelstoeffectcolor(G.gdLayer, d, qd, "leafBushGrad", rect(((var - 1) * 20), 1, (var * 20), 51), 0.5, blnd)
            blnd = (blnd * 0.85)
            if blnd2 > 0:
                rct = ((lastpnt + pnt) / 2.0)
                rct = rect(rct, rct)
                rct = (rct + rect(-12, -36, 12, 36))
                qd = rotatetoquad(rct, lookatpoint(lastpnt, pnt))
                copypixelstoeffectcolor(G.gdLayer, d, qd, "softBrush1", member("softBrush1").rect, 0.5, blnd2)
                blnd2 = (blnd2 - 0.15)
            tlpos = (givegridpos(pnt) + G.gRenderCameraTilePos)
            if tb(G.skyRootsFix) & (not withinboundsoflevel(tlpos)):
                return
            if not tlpos.inside(rect(1, 1, (G.gLOprops.size.loch + 1), (G.gLOprops.size.locv + 1))):
                break
            elif solidafamv(tlpos, lr) == 1:
                break
        if tb(G.skyRootsFix):
            for tmp_qdd in list(quadstodraw):
                qdd = tmp_qdd
                layer(d).copypixels(member("leafBushGraf"), qdd[1], qdd[2], D({"color": G.colr, "ink": 36}))
                copypixelstoeffectcolor(G.gdLayer, d, qdd[1], "leafBushGrad", qdd[2], 0.5, qdd[3])


def nautillo_applycoralgrower(q=None, c=None, eftc=None):
    q2 = None
    c2 = None
    d = None
    lr = None
    mdpnt = None
    headpos = None
    pnt = None
    lastdir = None
    blnd = None
    blnd2 = None
    wdth = None
    searchbase = None
    quadstodraw = None
    dir = None
    lastpnt = None
    movedir = None
    tst = None
    tstpnt = None
    rct = None
    qd = None
    var = None
    tlpos = None
    qdd = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    case5 = low(G.lrSup)
    if case5 == "all":
        d = random(29)
    elif case5 == "1":
        d = random(9)
    elif case5 == "2":
        d = ((random(10) - 1) + 10)
    elif case5 == "3":
        d = ((random(10) - 1) + 20)
    elif case5 == "1:st and 2:nd":
        d = random(19)
    elif case5 == "2:nd and 3:rd":
        d = ((random(20) - 1) + 10)
    else:
        d = random(29)
    lr = ((1 + (d > 9)) + (d > 19))
    if not kind(q2, c2, lr):
        mdpnt = givemiddleoftile(P(q, c))
        headpos = (mdpnt + P((-11 + random(21)), (-11 + random(21))))
        pnt = P(headpos.loch, headpos.locv)
        lastdir = (170 + random(20))
        blnd = 1
        blnd2 = 1
        wdth = 0.35
        searchbase = 100
        quadstodraw = L([])
        while pnt.locv < 30000:
            dir = (150 + random(60))
            dir = lerp(lastdir, dir, 0.35)
            lastpnt = pnt
            pnt = (pnt + (degtovec(dir) * 30.0))
            if searchbase > 0:
                movedir = P(0, 0)
                for tmp_tst in list(L([P(-1, 0), P(1, 0), P(1, 1), P(0, 1), P(-1, 1)])):
                    tst = tmp_tst
                    tstpnt = ((givegridpos(lastpnt) + G.gRenderCameraTilePos) + tst)
                    if (((tstpnt.loch > 0) & (tstpnt.loch < (G.gLOprops.size.loch - 1))) & (tstpnt.locv > 0)) & (tstpnt.locv < (G.gLOprops.size.locv - 1)):
                        movedir = (movedir + (tst * amount(tstpnt.loch, tstpnt.locv)))
                pnt = (pnt + ((movedir / 100.0) * searchbase))
                searchbase = (searchbase - 1.5)
                pnt = (lastpnt + movetopoint(lastpnt, pnt, 30.0))
            lastdir = dir
            rct = ((lastpnt + pnt) / 2.0)
            rct = rect(rct, rct)
            rct = (rct + rect((-15 * wdth), -25, (15 * wdth), 25))
            qd = rotatetoquad(rct, lookatpoint(lastpnt, pnt))
            if random(2) == 1:
                qd = flipquadh(qd)
            wdth = (wdth + ((random(1000) / 1000.0) / 5.0))
            if wdth > 1:
                wdth = 1
            var = random(13)
            if tb(G.skyRootsFix):
                quadstodraw.add(L([qd, rect(((var - 1) * 20), 1, (var * 20), 51), blnd]))
            else:
                layer(d).copypixels(member("coralBushGraf"), qd, rect(((var - 1) * 20), 1, (var * 20), 51), D({"color": G.colr, "ink": 36}))
                copypixelstoeffectcolor(G.gdLayer, d, qd, "coralBushGrad", rect(((var - 1) * 20), 1, (var * 20), 51), 0.5, blnd)
            blnd = (blnd * 0.7)
            if blnd2 > 0:
                rct = ((lastpnt + pnt) / 2.0)
                rct = rect(rct, rct)
                rct = (rct + rect(-12, -36, 12, 36))
                qd = rotatetoquad(rct, lookatpoint(lastpnt, pnt))
                blnd2 = (blnd2 - 0.15)
            tlpos = (givegridpos(pnt) + G.gRenderCameraTilePos)
            if tb(G.skyRootsFix) & (not withinboundsoflevel(tlpos)):
                return
            if not tlpos.inside(rect(1, 1, (G.gLOprops.size.loch + 1), (G.gLOprops.size.locv + 1))):
                break
            elif solidafamv(tlpos, lr) == 1:
                break
        if tb(G.skyRootsFix):
            for tmp_qdd in list(quadstodraw):
                qdd = tmp_qdd
                layer(d).copypixels(member("coralBushGraf"), qdd[1], qdd[2], D({"color": G.colr, "ink": 36}))
                copypixelstoeffectcolor(G.gdLayer, d, qdd[1], "coralBushGrad", qdd[2], 0.5, qdd[3])


def misc_applyivy(q=None, c=None, eftc=None):
    q2 = None
    c2 = None
    d = None
    lr = None
    mdpnt = None
    headpos = None
    pnt = None
    lftborder = None
    rgthborder = None
    ivygrad = None
    fruitpercent = None
    ivyrngrad = None
    ivyrandom = None
    quadstodraw = None
    fruitrandom = None
    lstpos = None
    dir = None
    crossdir = None
    qd = None
    test = None
    fruitytest = None
    fuck = None
    fruity = None
    qdd = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    case1 = low(G.lrSup)
    if case1 == "all":
        d = (random(30) - 1)
    elif case1 == "1":
        d = (random(10) - 1)
    elif case1 == "2":
        d = ((random(10) - 1) + 10)
    elif case1 == "3":
        d = ((random(10) - 1) + 20)
    elif case1 == "1:st and 2:nd":
        d = (random(20) - 1)
    elif case1 == "2:nd and 3:rd":
        d = ((random(20) - 1) + 10)
    else:
        d = (random(30) - 1)
    lr = ((1 + (d > 9)) + (d > 19))
    if not kind(q2, c2, lr):
        mdpnt = givemiddleoftile(P(q, c))
        headpos = (mdpnt + P((-11 + random(21)), (-11 + random(21))))
        pnt = P(headpos.loch, headpos.locv)
        lftborder = (mdpnt.loch - 10)
        rgthborder = (mdpnt.loch + 10)
        ivygrad = member("IvyLeafGradMed")
        fruitpercent = 50
        case2 = low(G.fruitDensity)
        if case2 == "h":
            fruitpercent = 75
        elif case2 == "m":
            fruitpercent = 50
        elif case2 == "l":
            fruitpercent = 25
        elif case2 == "n":
            fruitpercent = 0
        case3 = low(G.colrIntensity)
        if case3 == "h":
            ivygrad = member("IvyLeafGraf")
        elif case3 == "m":
            ivygrad = member("IvyLeafGradMed")
        elif case3 == "l":
            ivygrad = member("IvyLeafGradLow")
        elif case3 == "n":
            ivygrad = PXL
        elif case3 == "r":
            if low(G.colrIntensity) == "r":
                ivyrngrad = random(4)
                case4 = (ivyrngrad if ivyrngrad is not None else 2147483647)
                if case4 == 1:
                    ivygrad = member("IvyLeafGraf")
                elif case4 == 2:
                    ivygrad = member("IvyLeafGradMed")
                elif case4 == 3:
                    ivygrad = member("IvyLeafGradLow")
                elif case4 == 4:
                    ivygrad = PXL
        ivyrandom = random(100)
        quadstodraw = L([])
        while (pnt.locv + (G.gRenderCameraTilePos.locv * 20)) > -100:
            ivyrandom = random(100)
            fruitrandom = random(100)
            lstpos = pnt
            pnt = (pnt + (degtovec((-45 + random(90))) * (2 + random(6))))
            pnt.loch = restrict(pnt.loch, lftborder, rgthborder)
            dir = movetopoint(pnt, lstpos, 1.0)
            crossdir = givedirfor90degrtoline((-dir), dir)
            qd = L([(pnt - crossdir), (pnt + crossdir), (lstpos + crossdir), (lstpos - crossdir)])
            test = L([((pnt - crossdir) - 2), (pnt + crossdir), ((lstpos + crossdir) - 2), (lstpos - crossdir)])
            fruitytest = L([((pnt - crossdir) - 1), (pnt + crossdir), ((lstpos + crossdir) - 1), (lstpos - crossdir)])
            fuck = (test + member("IvyLeafGraf").rect)
            fruity = (fruitytest + member("IvyFruit").rect)
            if tb(G.skyRootsFix):
                quadstodraw.add(L([qd, (fruitrandom < fruitpercent), (ivyrandom < G.leafDensity), fruity, fuck, ivygrad]))
            else:
                layer(d).copypixels(PXL, qd, PXL.rect, D({"color": G.colr, "ink": 10}))
                if fruitrandom < fruitpercent:
                    layer(d).copypixels(member("IvyFruit"), fruity, member("IvyFruit").rect, D({"color": color(255, 0, 255), "ink": 10}))
                    gradient("A", d).copypixels(member("IvyFruit"), fruity, member("IvyFruit").rect, D({"ink": 39}))
                if ivyrandom < G.leafDensity:
                    layer(d).copypixels(member("IvyLeafGraf"), fuck, member("IvyLeafGraf").rect, D({"color": G.colr, "ink": 10}))
                    if (low(G.colrIntensity) != "n") & (low(G.gdLayer) != "c"):
                        gradient(G.gdLayer, d).copypixels(ivygrad, fuck, ivygrad.rect, D({"ink": 39}))
            if low(G.colrIntensity) == "r":
                ivyrngrad = random(4)
                case5 = (ivyrngrad if ivyrngrad is not None else 2147483647)
                if case5 == 1:
                    ivygrad = member("IvyLeafGraf")
                elif case5 == 2:
                    ivygrad = member("IvyLeafGradMed")
                elif case5 == 3:
                    ivygrad = member("IvyLeafGradLow")
                elif case5 == 4:
                    ivygrad = PXL
            if tb(G.skyRootsFix) & (not withinboundsoflevel((givegridpos(lstpos) + G.gRenderCameraTilePos))):
                return
            if solidafamv((givegridpos(lstpos) + G.gRenderCameraTilePos), lr) == 1:
                break
        if tb(G.skyRootsFix):
            for tmp_qdd in list(quadstodraw):
                qdd = tmp_qdd
                layer(d).copypixels(PXL, qdd[1], PXL.rect, D({"color": G.colr, "ink": 10}))
                if tb(qdd[2]):
                    layer(d).copypixels(member("IvyFruit"), qdd[4], member("IvyFruit").rect, D({"color": color(255, 0, 255), "ink": 10}))
                    gradient("A", d).copypixels(member("IvyFruit"), qdd[4], member("IvyFruit").rect, D({"ink": 39}))
                if tb(qdd[3]):
                    layer(d).copypixels(member("IvyLeafGraf"), qdd[5], member("IvyLeafGraf").rect, D({"color": G.colr, "ink": 10}))
                    if (low(G.colrIntensity) != "n") & (low(G.gdLayer) != "c"):
                        gradient(G.gdLayer, d).copypixels(qdd[6], qdd[5], qdd[6].rect, D({"ink": 39}))


def misc_applythundergrower(q=None, c=None, eftc=None):
    q2 = None
    c2 = None
    d = None
    lr = None
    mdpnt = None
    headpos = None
    pnt = None
    lastdir = None
    blnd = None
    blnd2 = None
    wdth = None
    searchbase = None
    quadstodraw = None
    dir = None
    lastpnt = None
    movedir = None
    tst = None
    tstpnt = None
    rct = None
    qd = None
    var = None
    tlpos = None
    qdd = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    case6 = low(G.lrSup)
    if case6 == "all":
        d = random(29)
    elif case6 == "1":
        d = random(9)
    elif case6 == "2":
        d = ((random(10) - 1) + 10)
    elif case6 == "3":
        d = ((random(10) - 1) + 20)
    elif case6 == "1:st and 2:nd":
        d = random(19)
    elif case6 == "2:nd and 3:rd":
        d = ((random(20) - 1) + 10)
    else:
        d = random(29)
    lr = ((1 + (d > 9)) + (d > 19))
    if not kind(q2, c2, lr):
        mdpnt = givemiddleoftile(P(q, c))
        headpos = (mdpnt + P((-11 + random(21)), (-11 + random(21))))
        pnt = P(headpos.loch, headpos.locv)
        lastdir = (119 + random(121))
        blnd = 1
        blnd2 = 1
        wdth = 0.2
        searchbase = 50
        quadstodraw = L([])
        while pnt.locv < 30000:
            dir = (10 + random(300))
            dir = lerp(lastdir, dir, 0.35)
            lastpnt = pnt
            pnt = (pnt + (degtovec(dir) * 30.0))
            if searchbase > 0:
                movedir = P(0, 0)
                for tmp_tst in list(L([P(-1, 0), P(1, 0), P(1, 1), P(0, 1), P(-1, 1)])):
                    tst = tmp_tst
                    tstpnt = ((givegridpos(lastpnt) + G.gRenderCameraTilePos) + tst)
                    if (((tstpnt.loch > 0) & (tstpnt.loch < (G.gLOprops.size.loch - 1))) & (tstpnt.locv > 0)) & (tstpnt.locv < (G.gLOprops.size.locv - 1)):
                        movedir = (movedir + (tst * amount(tstpnt.loch, tstpnt.locv)))
                pnt = (pnt + ((movedir / 100.0) * searchbase))
                searchbase = (searchbase - 1.5)
                pnt = (lastpnt + movetopoint(lastpnt, pnt, 30.0))
            lastdir = dir
            rct = ((lastpnt + pnt) / 2.0)
            rct = rect(rct, rct)
            rct = (rct + rect((-10 * wdth), -25, (10 * wdth), 25))
            qd = rotatetoquad(rct, lookatpoint(lastpnt, pnt))
            if random(2) == 1:
                qd = flipquadh(qd)
            wdth = (wdth + ((random(1000) / 1000.0) / 5.0))
            if wdth > 1:
                wdth = 1
            var = random(13)
            if tb(G.skyRootsFix):
                quadstodraw.add(L([qd, rect(((var - 1) * 20), 1, (var * 20), 51), blnd]))
            else:
                layer(d).copypixels(member("thunderBushGraf"), qd, rect(((var - 1) * 20), 1, (var * 20), 51), D({"color": G.colr, "ink": 36}))
                copypixelstoeffectcolor(G.gdLayer, d, qd, "thunderBushGrad", rect(((var - 1) * 20), 1, (var * 20), 51), 0.5, blnd)
            blnd = (blnd * 0.85)
            if blnd2 > 0:
                rct = ((lastpnt + pnt) / 2.0)
                rct = rect(rct, rct)
                rct = (rct + rect(-12, -36, 12, 36))
                qd = rotatetoquad(rct, lookatpoint(lastpnt, pnt))
                copypixelstoeffectcolor(G.gdLayer, d, qd, "softBrush1", member("softBrush1").rect, 0.5, blnd2)
                blnd2 = (blnd2 - 0.15)
            tlpos = (givegridpos(pnt) + G.gRenderCameraTilePos)
            if tb(G.skyRootsFix) & (not withinboundsoflevel(tlpos)):
                return
            if not tlpos.inside(rect(1, 1, (G.gLOprops.size.loch + 1), (G.gLOprops.size.locv + 1))):
                break
            elif solidafamv(tlpos, lr) == 1:
                break
        if tb(G.skyRootsFix):
            for tmp_qdd in list(quadstodraw):
                qdd = tmp_qdd
                layer(d).copypixels(member("thunderBushGraf"), qdd[1], qdd[2], D({"color": G.colr, "ink": 36}))
                copypixelstoeffectcolor(G.gdLayer, d, qdd[1], "thunderBushGrad", qdd[2], 0.5, qdd[3])


def misc_applymushroomstubs(q=None, c=None, amount_=None):
    q2 = None
    c2 = None
    mdpnt = None
    dmin = None
    dmax = None
    fullamount = None
    dij = None
    dj = None
    wminscale = None
    wmaxscale = None
    di = None
    mminsize = None
    mmaxsize = None
    a = None
    dp = None
    lr = None
    rad = None
    radw = None
    startpos = None
    solid_ = None
    pixelcolor = None
    d = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    mdpnt = givemiddleoftile(P(q, c))
    case7 = low(G.lrSup)
    if case7 == "all":
        dmin = 1
        dmax = 29
    elif case7 == "1":
        dmin = 1
        dmax = 6
    elif case7 == "2":
        dmin = 10
        dmax = 16
    elif case7 == "3":
        dmin = 20
        dmax = 29
    elif case7 == "1:st and 2:nd":
        dmin = 1
        dmax = 16
    elif case7 == "2:nd and 3:rd":
        dmin = 10
        dmax = 29
    else:
        dmin = 1
        dmax = 29
    fullamount = amount_
    case8 = low(G.mshrSz)
    if case8 == "s":
        dij = 0
        dj = 0
    elif case8 == "m":
        dij = 1
        dj = 1
    elif case8 == "r":
        dij = 0
        dj = 1
        fullamount = div(amount_, 3)
    else:
        dij = 1
        dj = 1
    case9 = low(G.mshrSzW)
    if case9 == "s":
        wminscale = 0.2
        wmaxscale = 0.5
    elif case9 == "m":
        wminscale = 0.5
        wmaxscale = 1.0
    elif case9 == "l":
        wminscale = 1.0
        wmaxscale = 1.3
    elif case9 == "r":
        wminscale = 0.5
        wmaxscale = 1.0
    else:
        wminscale = 0.5
        wmaxscale = 1.0
    for di in span(toint(dij), dj):
        case10 = (di if di is not None else 2147483647)
        if case10 == 0:
            mminsize = 10
            mmaxsize = 20
        elif case10 == 1:
            mminsize = 20
            mmaxsize = 40
        else:
            mminsize = 20
            mmaxsize = 40
        for a in span(1, div(fullamount, (mmaxsize / 10.0))):
            dp = (random(28) - 1)
            if dp > 3:
                dp = (dp + 2)
            lr = 3
            rad = lerp(mminsize, mmaxsize, (random(90) / 120.0))
            radw = lerp(wminscale, wmaxscale, (random(100) / 100.0))
            if dp < 10:
                lr = 1
            elif dp < 20:
                lr = 2
            startpos = (mdpnt + P((-11 + random(21)), (-11 + random(21))))
            solid_ = 0
            if solidafamv(P(q2, c2), lr) == 1:
                solid_ = 1
            if (dp - 1) >= 0:
                pixelcolor = layer(dp).getpixel(startpos)
                if not eq(pixelcolor, rgb(255, 255, 255)):
                    pixelcolor = layer((dp - 1)).getpixel(startpos)
                    if eq(pixelcolor, rgb(255, 255, 255)):
                        solid_ = 0
            if solid_ == 1:
                for d in span(0, 2):
                    if ((dp + d) <= dmax) & ((dp + d) >= dmin):
                        if rad <= 10:
                            layer((dp + d)).copypixels(member("mushroomStubsGraf"), (rect(startpos, startpos) + (rect((-rad), (-rad), rad, rad) * rect(radw, 1, radw, 1))), rect(0, (1 + (d * 20)), 20, (1 + ((d + 1) * 20))), D({"color": G.colr, "ink": 36}))
                            if low(G.gdLayer) != "c":
                                gradient(G.gdLayer, (dp + d)).copypixels(member("mushroomStubsGrad"), (rect(startpos, startpos) + (rect((-rad), (-rad), rad, rad) * rect(radw, 1, radw, 1))), rect(0, (1 + (d * 20)), 20, (1 + ((d + 1) * 20))), D({"ink": 39}))
                        else:
                            layer((dp + d)).copypixels(member("mushroomStubsGraf"), (rect(startpos, startpos) + (rect((-rad), (-rad), rad, rad) * rect(radw, 1, radw, 1))), rect(20, (1 + (d * 40)), 60, (1 + ((d + 1) * 40))), D({"color": G.colr, "ink": 36}))
                            if low(G.gdLayer) != "c":
                                gradient(G.gdLayer, (dp + d)).copypixels(member("mushroomStubsGrad"), (rect(startpos, startpos) + (rect((-rad), (-rad), rad, rad) * rect(radw, 1, radw, 1))), rect(20, (1 + (d * 40)), 60, (1 + ((d + 1) * 40))), D({"ink": 39}))
                    else:
                        break


def intrepid_applyfancygrower(q=None, c=None, eftc=None):
    q2 = None
    c2 = None
    d = None
    lr = None
    mdpnt = None
    headpos = None
    pnt = None
    lastdir = None
    blnd = None
    blnd2 = None
    wdth = None
    searchbase = None
    quadstodraw = None
    dir = None
    lastpnt = None
    movedir = None
    tst = None
    tstpnt = None
    rct = None
    qd = None
    var = None
    tlpos = None
    qdd = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    case1 = low(G.lrSup)
    if case1 == "all":
        d = random(29)
    elif case1 == "1":
        d = random(9)
    elif case1 == "2":
        d = ((random(10) - 1) + 10)
    elif case1 == "3":
        d = ((random(10) - 1) + 20)
    elif case1 == "1:st and 2:nd":
        d = random(19)
    elif case1 == "2:nd and 3:rd":
        d = ((random(20) - 1) + 10)
    else:
        d = random(29)
    lr = ((1 + (d > 9)) + (d > 19))
    if not kind(q2, c2, lr):
        mdpnt = givemiddleoftile(P(q, c))
        headpos = (mdpnt + P((-11 + random(21)), (-11 + random(21))))
        pnt = P(headpos.loch, headpos.locv)
        lastdir = (119 + random(121))
        blnd = 1
        blnd2 = 1
        wdth = 0.5
        searchbase = 50
        quadstodraw = L([])
        while pnt.locv < 30000:
            dir = (130 + random(100))
            dir = lerp(lastdir, dir, 0.35)
            lastpnt = pnt
            pnt = (pnt + (degtovec(dir) * 30.0))
            if searchbase > 0:
                movedir = P(0, 0)
                for tmp_tst in list(L([P(-1, 0), P(1, 0), P(1, 1), P(0, 1), P(-1, 1)])):
                    tst = tmp_tst
                    tstpnt = ((givegridpos(lastpnt) + G.gRenderCameraTilePos) + tst)
                    if (((tstpnt.loch > 0) & (tstpnt.loch < (G.gLOprops.size.loch - 1))) & (tstpnt.locv > 0)) & (tstpnt.locv < (G.gLOprops.size.locv - 1)):
                        movedir = (movedir + (tst * amount(tstpnt.loch, tstpnt.locv)))
                pnt = (pnt + ((movedir / 100.0) * searchbase))
                searchbase = (searchbase - 1.5)
                pnt = (lastpnt + movetopoint(lastpnt, pnt, 30.0))
            lastdir = dir
            rct = ((lastpnt + pnt) / 2.0)
            rct = rect(rct, rct)
            rct = (rct + rect((-10 * wdth), -25, (10 * wdth), 25))
            qd = rotatetoquad(rct, lookatpoint(lastpnt, pnt))
            if random(2) == 1:
                qd = flipquadh(qd)
            wdth = (wdth + ((random(1000) / 1000.0) / 5.0))
            if wdth > 1:
                wdth = 1
            var = random(13)
            if tb(G.skyRootsFix):
                quadstodraw.add(L([qd, rect(((var - 1) * 20), 1, (var * 20), 51), blnd]))
            else:
                layer(d).copypixels(member("fancyBushGraf"), qd, rect(((var - 1) * 20), 1, (var * 20), 51), D({"color": G.colr, "ink": 36}))
                copypixelstoeffectcolor(G.gdLayer, d, qd, "fancyBushGrad", rect(((var - 1) * 20), 1, (var * 20), 51), 0.5, blnd)
            blnd = (blnd * 0.85)
            if blnd2 > 0:
                rct = ((lastpnt + pnt) / 2.0)
                rct = rect(rct, rct)
                rct = (rct + rect(-12, -36, 12, 36))
                qd = rotatetoquad(rct, lookatpoint(lastpnt, pnt))
                copypixelstoeffectcolor(G.gdLayer, d, qd, "softBrush1", member("softBrush1").rect, 0.5, blnd2)
                blnd2 = (blnd2 - 0.15)
            tlpos = (givegridpos(pnt) + G.gRenderCameraTilePos)
            if tb(G.skyRootsFix) & (not withinboundsoflevel(tlpos)):
                return
            if not tlpos.inside(rect(1, 1, (G.gLOprops.size.loch + 1), (G.gLOprops.size.locv + 1))):
                break
            elif solidafamv(tlpos, lr) == 1:
                break
        if tb(G.skyRootsFix):
            for tmp_qdd in list(quadstodraw):
                qdd = tmp_qdd
                layer(d).copypixels(member("fancyBushGraf"), qdd[1], qdd[2], D({"color": G.colr, "ink": 36}))
                copypixelstoeffectcolor(G.gdLayer, d, qdd[1], "fancyBushGrad", qdd[2], 0.5, qdd[3])


def intrepid_applyicegrower(q=None, c=None, eftc=None):
    q2 = None
    c2 = None
    d = None
    lr = None
    mdpnt = None
    headpos = None
    pnt = None
    lastdir = None
    blnd = None
    blnd2 = None
    wdth = None
    searchbase = None
    quadstodraw = None
    dir = None
    lastpnt = None
    movedir = None
    tst = None
    tstpnt = None
    rct = None
    qd = None
    var = None
    tlpos = None
    qdd = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    case2 = low(G.lrSup)
    if case2 == "all":
        d = random(29)
    elif case2 == "1":
        d = random(9)
    elif case2 == "2":
        d = ((random(10) - 1) + 10)
    elif case2 == "3":
        d = ((random(10) - 1) + 20)
    elif case2 == "1:st and 2:nd":
        d = random(19)
    elif case2 == "2:nd and 3:rd":
        d = ((random(20) - 1) + 10)
    else:
        d = random(29)
    lr = ((1 + (d > 9)) + (d > 19))
    if not kind(q2, c2, lr):
        mdpnt = givemiddleoftile(P(q, c))
        headpos = (mdpnt + P((-11 + random(21)), (-11 + random(21))))
        pnt = P(headpos.loch, headpos.locv)
        lastdir = (140 + random(80))
        blnd = 1
        blnd2 = 1
        wdth = 0.2
        searchbase = 50
        quadstodraw = L([])
        while pnt.locv < 30000:
            dir = (179 + random(2))
            dir = lerp(lastdir, dir, 0.35)
            lastpnt = pnt
            pnt = (pnt + (degtovec(dir) * 30.0))
            if searchbase > 0:
                movedir = P(0, 0)
                for tmp_tst in list(L([P(-1, 0), P(1, 0), P(1, 1), P(0, 1), P(-1, 1)])):
                    tst = tmp_tst
                    tstpnt = ((givegridpos(lastpnt) + G.gRenderCameraTilePos) + tst)
                    if (((tstpnt.loch > 0) & (tstpnt.loch < (G.gLOprops.size.loch - 1))) & (tstpnt.locv > 0)) & (tstpnt.locv < (G.gLOprops.size.locv - 1)):
                        movedir = (movedir + (tst * amount(tstpnt.loch, tstpnt.locv)))
                pnt = (pnt + ((movedir / 100.0) * searchbase))
                searchbase = (searchbase - 1.5)
                pnt = (lastpnt + movetopoint(lastpnt, pnt, 30.0))
            lastdir = dir
            rct = ((lastpnt + pnt) / 2.0)
            rct = rect(rct, rct)
            rct = (rct + rect((-10 * wdth), -25, (10 * wdth), 25))
            qd = rotatetoquad(rct, lookatpoint(lastpnt, pnt))
            if random(2) == 1:
                qd = flipquadh(qd)
            wdth = (wdth + ((random(1000) / 1000.0) / 5.0))
            if wdth > 1:
                wdth = 1
            var = random(13)
            if tb(G.skyRootsFix):
                quadstodraw.add(L([qd, rect(((var - 1) * 20), 1, (var * 20), 51), blnd]))
            else:
                layer(d).copypixels(member("iceBushGraf"), qd, rect(((var - 1) * 20), 1, (var * 20), 51), D({"color": G.colr, "ink": 36}))
                copypixelstoeffectcolor(G.gdLayer, d, qd, "iceBushGrad", rect(((var - 1) * 20), 1, (var * 20), 51), 0.5, blnd)
            blnd = (blnd * 0.85)
            if blnd2 > 0:
                rct = ((lastpnt + pnt) / 2.0)
                rct = rect(rct, rct)
                rct = (rct + rect(-12, -36, 12, 36))
                qd = rotatetoquad(rct, lookatpoint(lastpnt, pnt))
                copypixelstoeffectcolor(G.gdLayer, d, qd, "softBrush1", member("softBrush1").rect, 0.5, blnd2)
                blnd2 = (blnd2 - 0.15)
            tlpos = (givegridpos(pnt) + G.gRenderCameraTilePos)
            if tb(G.skyRootsFix) & (not withinboundsoflevel(tlpos)):
                return
            if not tlpos.inside(rect(1, 1, (G.gLOprops.size.loch + 1), (G.gLOprops.size.locv + 1))):
                break
            elif solidafamv(tlpos, lr) == 1:
                break
        if tb(G.skyRootsFix):
            for tmp_qdd in list(quadstodraw):
                qdd = tmp_qdd
                layer(d).copypixels(member("iceBushGraf"), qdd[1], qdd[2], D({"color": G.colr, "ink": 36}))
                copypixelstoeffectcolor(G.gdLayer, d, qdd[1], "iceBushGrad", qdd[2], 0.5, qdd[3])


def intrepid_applygrassgrower(q=None, c=None, eftc=None):
    q2 = None
    c2 = None
    d = None
    lr = None
    mdpnt = None
    headpos = None
    pnt = None
    lastdir = None
    blnd = None
    blnd2 = None
    wdth = None
    searchbase = None
    quadstodraw = None
    dir = None
    lastpnt = None
    movedir = None
    tst = None
    tstpnt = None
    rct = None
    qd = None
    var = None
    tlpos = None
    qdd = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    case3 = low(G.lrSup)
    if case3 == "all":
        d = random(29)
    elif case3 == "1":
        d = random(9)
    elif case3 == "2":
        d = ((random(10) - 1) + 10)
    elif case3 == "3":
        d = ((random(10) - 1) + 20)
    elif case3 == "1:st and 2:nd":
        d = random(19)
    elif case3 == "2:nd and 3:rd":
        d = ((random(20) - 1) + 10)
    else:
        d = random(29)
    lr = ((1 + (d > 9)) + (d > 19))
    if not kind(q2, c2, lr):
        mdpnt = givemiddleoftile(P(q, c))
        headpos = (mdpnt + P((-11 + random(21)), (-11 + random(21))))
        pnt = P(headpos.loch, headpos.locv)
        lastdir = (119 + random(121))
        blnd = 1
        blnd2 = 1
        wdth = 0.3
        searchbase = 50
        quadstodraw = L([])
        while pnt.locv < 30000:
            dir = (179 + random(2))
            dir = lerp(lastdir, dir, 0.35)
            lastpnt = pnt
            pnt = (pnt + (degtovec(dir) * 30.0))
            if searchbase > 0:
                movedir = P(0, 0)
                for tmp_tst in list(L([P(-1, 0), P(1, 0), P(1, 1), P(0, 1), P(-1, 1)])):
                    tst = tmp_tst
                    tstpnt = ((givegridpos(lastpnt) + G.gRenderCameraTilePos) + tst)
                    if (((tstpnt.loch > 0) & (tstpnt.loch < (G.gLOprops.size.loch - 1))) & (tstpnt.locv > 0)) & (tstpnt.locv < (G.gLOprops.size.locv - 1)):
                        movedir = (movedir + (tst * amount(tstpnt.loch, tstpnt.locv)))
                pnt = (pnt + ((movedir / 100.0) * searchbase))
                searchbase = (searchbase - 1.5)
                pnt = (lastpnt + movetopoint(lastpnt, pnt, 30.0))
            lastdir = dir
            rct = ((lastpnt + pnt) / 2.0)
            rct = rect(rct, rct)
            rct = (rct + rect((-10 * wdth), -25, (10 * wdth), 25))
            qd = rotatetoquad(rct, lookatpoint(lastpnt, pnt))
            if random(2) == 1:
                qd = flipquadh(qd)
            wdth = (wdth + ((random(1000) / 1000.0) / 5.0))
            if wdth > 1:
                wdth = 1
            var = random(13)
            if tb(G.skyRootsFix):
                quadstodraw.add(L([qd, rect(((var - 1) * 20), 1, (var * 20), 51), blnd]))
            else:
                layer(d).copypixels(member("grassBushGraf"), qd, rect(((var - 1) * 20), 1, (var * 20), 51), D({"color": G.colr, "ink": 36}))
                copypixelstoeffectcolor(G.gdLayer, d, qd, "grassBushGrad", rect(((var - 1) * 20), 1, (var * 20), 51), 0.5, blnd)
            blnd = (blnd * 0.85)
            tlpos = (givegridpos(pnt) + G.gRenderCameraTilePos)
            if tb(G.skyRootsFix) & (not withinboundsoflevel(tlpos)):
                return
            if not tlpos.inside(rect(1, 1, (G.gLOprops.size.loch + 1), (G.gLOprops.size.locv + 1))):
                break
            elif solidafamv(tlpos, lr) == 1:
                break
        if tb(G.skyRootsFix):
            for tmp_qdd in list(quadstodraw):
                qdd = tmp_qdd
                layer(d).copypixels(member("grassBushGraf"), qdd[1], qdd[2], D({"color": G.colr, "ink": 36}))
                copypixelstoeffectcolor(G.gdLayer, d, qdd[1], "grassBushGrad", qdd[2], 0.5, qdd[3])


def init_applycustomeffect(q=None, c=None, effectr=None, efname=None):
    q2 = None
    c2 = None
    mtrx = None
    ceff = None
    i = None
    iefs = None
    j = None
    jef = None
    effgraf = None
    repeatl = None
    totallayers = None
    num = None
    totalimagelayers = None
    currentimagelayer = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    mtrx = effectr.mtrx
    ceff = None
    if G.gCustomEffects.getpos(efname) > 0:
        for i in span(1, G.gEffects.count):
            iefs = G.gEffects[i].efs
            for j in span(1, iefs.count):
                jef = iefs[j]
                if eq(jef.nm, efname):
                    ceff = jef
                    break
            if not nothing(ceff):
                break
    if not nothing(ceff):
        effgraf = member("previewImprt")
        if not eq(G.gLastImported, ceff.nm):
            member("previewImprt").importfileinto(cat("Effects/", ceff.nm, ".png"))
            effgraf.name = "previewImprt"
            G.gLastImported = ceff.nm
        effgraf = effgraf.image
        repeatl = L([1])
        if ceff.findpos("repeatL") > 0:
            repeatl = ceff.repeatl
        totallayers = 0
        for tmp_num in list(repeatl):
            num = tmp_num
            totallayers = (totallayers + num)
        totalimagelayers = repeatl.count
        currentimagelayer = 0
        case1 = low(ceff.tp)
        if case1 in ("standardplant", "standardhanger", "standardclinger"):
            init_applycustomstandardplant(q, c, effectr, ceff, effgraf, repeatl, totallayers)
        elif case1 in ("grower", "hanger", "clinger"):
            init_applycustomgrower(q, c, effectr, ceff, effgraf, repeatl, totallayers)
        elif case1 in ("individual", "individualhanger", "individualclinger"):
            init_applycustomindividual(q, c, effectr, ceff, effgraf, repeatl, totallayers)
        elif case1 == "wall":
            init_applycustomwall(q, c, effectr, ceff, effgraf, repeatl, totallayers)
        elif case1 == "texture":
            init_applycustomefftexture(q, c, effectr, ceff, effgraf)


def init_applycustomstandardplant(q=None, c=None, effectr=None, ceff=None, effgraf=None, repeatl=None, totallayers=None):
    q2 = None
    c2 = None
    mtrx = None
    totalimagelayers = None
    currentimagelayer = None
    lsl = None
    amount_ = None
    layer_ = None
    solidcheck = None
    i = None
    repeatltemp = None
    pnt = None
    clingermult = None
    d = None
    var = None
    rot = None
    sz = None
    flp = None
    rootamt = None
    qd = None
    useeffcol = None
    dl = None
    grab = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    mtrx = effectr.mtrx
    totalimagelayers = repeatl.count
    currentimagelayer = 0
    case2 = low(G.lrSup)
    if case2 == "all":
        lsl = L([1, 2, 3])
    elif case2 == "1":
        lsl = L([1])
    elif case2 == "2":
        lsl = L([2])
    elif case2 == "3":
        lsl = L([3])
    elif case2 == "1:st and 2:nd":
        lsl = L([1, 2])
    elif case2 == "2:nd and 3:rd":
        lsl = L([2, 3])
    else:
        lsl = L([1, 2, 3])
    amount_ = 17
    if ceff.findpos("placeAmt") > 0:
        amount_ = ceff.placeamt
    for tmp_layer in list(lsl):
        layer_ = tmp_layer
        solidcheck = solidafamv(P(q2, (c2 + 1)), layer_)
        if low(ceff.tp) == "standardhanger":
            solidcheck = solidafamv(P(q2, (c2 - 1)), layer_)
        elif low(ceff.tp) == "standardclinger":
            solidcheck = (solidafamv(P((q2 - 1), c2), layer_) + solidafamv(P((q2 + 1), c2), layer_))
        if (not solid(q2, c2, layer_)) & (solidcheck >= 1):
            for i in span(1, ((mtrx[q2][c2] * 0.01) * amount_)):
                repeatltemp = repeatl.duplicate()
                currentimagelayer = 0
                pnt = init_givegroundposcustom(q, c, layer_, ceff.tp)
                clingermult = (givemiddleoftile(P(q, c)).loch > pnt.loch)
                d = (random(9) + ((layer_ - 1) * 10))
                var = random(ceff.vars)
                if tb(ceff.findpos("strengthAffectVar")):
                    var = random(restrict(toint(((ceff.vars * ((mtrx[q2][c2] - 11) + random(21))) * 0.01)), 1, ceff.vars))
                rot = 0
                if tb(ceff.findpos("randRot")):
                    rot = (random(((ceff.randrot * 2) + 1)) - ceff.randrot)
                sz = ((random(41) + 79) / 100.0)
                if tb(ceff.findpos("szVar")):
                    if eq(ceff.szvar[1], ceff.szvar[2]):
                        sz = ceff.szvar[1]
                    elif tb(ceff.findpos("strengthAffectSize")):
                        sz = ((ceff.szvar[1] * (1.0 - power((mtrx[q2][c2] / 100.0), 0.85))) + (ceff.szvar[2] * power((mtrx[q2][c2] / 100.0), 0.85)))
                    else:
                        sz = ((random(((ceff.szvar[2] * 1000.0) - (ceff.szvar[1] * 1000.0))) / 1000.0) + ceff.szvar[1])
                rot = 0
                if tb(ceff.findpos("rotVar")):
                    rot = (random(((ceff.rotvar * 2) + 1)) - ceff.rotvar)
                case3 = low(ceff.tp)
                if case3 == "standardhanger":
                    rot = (rot + 180)
                elif case3 == "standardclinger":
                    if clingermult == 1:
                        rot = (rot + 90)
                    else:
                        rot = (rot + 270)
                flp = 0
                if tb(ceff.findpos("randomFlip")):
                    if tb(ceff.randomflip):
                        flp = (random(2) - 1)
                rootamt = 5
                if tb(ceff.findpos("rootAmt")):
                    rootamt = ceff.rootamt
                qd = rotaterectaroundpoint(rect(((-(ceff.pxlsz.loch / 2.0)) * sz), ((-ceff.pxlsz.locv) * sz), ((ceff.pxlsz.loch / 2.0) * sz), rootamt), pnt, rot)
                if tb(flp):
                    qd = flipquadh(qd)
                useeffcol = 0
                if tb(ceff.findpos("pickColor")):
                    if tb(ceff.pickcolor):
                        useeffcol = 1
                for dl in span(0, (totallayers - 1)):
                    if (d + dl) > 29:
                        break
                    grab = rect((ceff.pxlsz.loch * (var - 1)), (1 + (ceff.pxlsz.locv * currentimagelayer)), (ceff.pxlsz.loch * var), (1 + (ceff.pxlsz.locv * (currentimagelayer + 1))))
                    if tb(useeffcol):
                        layer((d + dl)).copypixels(effgraf, qd, grab, D({"color": G.colr, "ink": 36}))
                        if not eq(G.colr, color(0, 255, 0)):
                            if tb(ceff.findpos("hasGrad")):
                                if tb(ceff.hasgrad):
                                    grab = (grab + rect(0, (ceff.pxlsz.locv * totalimagelayers), 0, (ceff.pxlsz.locv * totalimagelayers)))
                            copypixelstoeffectcolor(G.gdLayer, (d + dl), qd, "previewImprt", grab, 0.5)
                    else:
                        layer((d + dl)).copypixels(effgraf, qd, grab, D({"ink": 36}))
                        if tb(ceff.findpos("forceGrad")):
                            if tb(ceff.forcegrad):
                                grab = (grab + rect(0, (ceff.pxlsz.locv * totalimagelayers), 0, (ceff.pxlsz.locv * totalimagelayers)))
                                copypixelstoeffectcolor("A", (d + dl), qd, "previewImprt", grab, 0.5)
                                copypixelstoeffectcolor("B", (d + dl), qd, "previewImprt", grab, 0.5)
                    repeatltemp[1] = (repeatltemp[1] - 1)
                    if not repeatltemp[1]:
                        repeatltemp.deleteat(1)
                        currentimagelayer = (currentimagelayer + 1)
                        if repeatltemp.count == 0:
                            break


def init_givegroundposcustom(q=None, c=None, l=None, t=None):
    q2 = None
    c2 = None
    mdpnt = None
    pnt = None
    side = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    mdpnt = givemiddleoftile(P(q, c))
    pnt = mdpnt
    case4 = low(t)
    if case4 == "standardplant":
        pnt = (mdpnt + P((-11 + random(21)), 10))
        if kind(q2, c2, l) == 3:
            pnt.locv = ((pnt.locv - (pnt.loch - mdpnt.loch)) - 5)
        elif kind(q2, c2, l) == 2:
            pnt.locv = ((pnt.locv - (mdpnt.loch - pnt.loch)) - 5)
    elif case4 == "standardhanger":
        pnt = (mdpnt - P((-11 + random(21)), 10))
        if kind(q2, c2, l) == 4:
            pnt.locv = ((pnt.locv + (pnt.loch - mdpnt.loch)) + 5)
        elif kind(q2, c2, l) == 5:
            pnt.locv = ((pnt.locv + (mdpnt.loch - pnt.loch)) + 5)
    elif case4 == "standardclinger":
        case5 = low(G.effSide)
        if case5 == "l":
            side = 1
            pnt = (mdpnt - P(10, (-11 + random(21))))
        elif case5 == "r":
            side = 2
            pnt = (mdpnt + P(10, (-11 + random(21))))
        else:
            side = random(2)
            pnt = (mdpnt + P((10 * (((side - 1) * 2) - 1)), (-11 + random(21))))
        if eq(kind(q2, c2, l), (5 - side)):
            pnt.loch = (pnt.loch + (((pnt.locv - mdpnt.locv) + 5) * (((side - 1) * 2) - 1)))
        elif eq(kind(q2, c2, l), (4 + side)):
            pnt.loch = (pnt.loch + (((mdpnt.locv - pnt.locv) + 5) * (((side - 1) * 2) - 1)))
    return pnt


def init_applycustomgrower(q=None, c=None, effectr=None, ceff=None, effgraf=None, repeatl=None, totallayers=None):
    q2 = None
    c2 = None
    mtrx = None
    totalimagelayers = None
    currentimagelayer = None
    repeatltip = None
    totallayerstip = None
    num = None
    totalimagelayerstip = None
    currentimagelayertip = None
    d = None
    lr = None
    growdir = None
    side = None
    doingtip = None
    sz = None
    blnd = None
    blnd2 = None
    varbias = None
    mdpnt = None
    pnt = None
    lastdir = None
    tlpos = None
    partstodraw = None
    drawquad = None
    pxlsz = None
    moveamt = None
    dir = None
    lastpnt = None
    qd = None
    flp = None
    partadded = None
    useeffcol = None
    part = None
    vars = None
    var = None
    templayers = None
    temprepeatl = None
    tempimagelayers = None
    dl = None
    grab = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    mtrx = effectr.mtrx
    totalimagelayers = repeatl.count
    currentimagelayer = 0
    repeatltip = L([1])
    if ceff.findpos("repeatLTip") > 0:
        repeatl = ceff.repeatltip
    totallayerstip = 0
    for tmp_num in list(repeatltip):
        num = tmp_num
        totallayerstip = (totallayerstip + num)
    totalimagelayerstip = repeatl.count
    currentimagelayertip = 0
    if (random(100) < mtrx[q2][c2]) & (random(3) > 1):
        case6 = low(G.lrSup)
        if case6 == "all":
            d = random(29)
        elif case6 == "1":
            d = random(9)
        elif case6 == "2":
            d = ((random(10) - 1) + 10)
        elif case6 == "3":
            d = ((random(10) - 1) + 20)
        elif case6 == "1:st and 2:nd":
            d = random(19)
        elif case6 == "2:nd and 3:rd":
            d = ((random(20) - 1) + 10)
        else:
            d = random(29)
        lr = ((1 + (d > 9)) + (d > 19))
        case7 = low(ceff.tp)
        if case7 == "grower":
            growdir = 180
        elif case7 == "hanger":
            growdir = 0
        elif case7 == "clinger":
            side = (random(2) - 1)
            if low(G.effSide) == "l":
                side = 0
            elif low(G.effSide) == "r":
                side = 1
            if side == 1:
                growdir = 90
            else:
                growdir = 270
        doingtip = 0
        if tb(ceff.findpos("tipGraf")):
            doingtip = 1
        sz = 1.0
        blnd = 1.0
        blnd2 = 1.0
        varbias = 0
        if ceff.findpos("heightAffectVar") > 0:
            if ceff.heightaffectvar < 0:
                varbias = 1
        mdpnt = givemiddleoftile(P(q, c))
        pnt = (mdpnt + P((random(21) - 11), (random(21) - 11)))
        lastdir = ((growdir + random(((ceff.initrotvar * 2) + 1))) - ceff.initrotvar)
        if tb(ceff.findpos("szChange")):
            sz = ceff.szchange[1]
        tlpos = (givegridpos(pnt) + G.gRenderCameraTilePos)
        if tb(solidafamv(tlpos, lr)):
            return
        partstodraw = L([])
        drawquad = (1 - G.skyRootsFix)
        while (((pnt.locv < ((G.gLOprops.size.locv * 20) + 3000)) & (pnt.locv > -3000)) & (pnt.loch < ((G.gLOprops.size.loch * 20) + 3000))) & (pnt.loch > -3000):
            if doingtip == 1:
                pxlsz = ceff.tippxlsz
                moveamt = ceff.tipmoveamt
            else:
                pxlsz = ceff.pxlsz
                moveamt = ceff.segmentmoveamt
            dir = ((growdir + random(((ceff.segmentrotvar * 2) + 1))) - ceff.segmentrotvar)
            dir = lerp(lastdir, dir, ceff.segmentrotpull)
            lastpnt = pnt
            pnt = (pnt + (degtovec(dir) * moveamt))
            lastdir = dir
            qd = ((lastpnt + pnt) / 2.0)
            qd = (rect(qd, qd) + rect((((-pxlsz.loch) * sz) / 2.0), ((-pxlsz.locv) / 2.0), ((pxlsz.loch * sz) / 2.0), (pxlsz.locv / 2.0)))
            qd = rotatetoquadfix(qd, lookatpoint(lastpnt, pnt))
            flp = 0
            if tb(ceff.findpos("randomFlip")):
                if tb(ceff.randomflip):
                    flp = (random(2) - 1)
            if tb(flp):
                qd = flipquadh(qd)
            partadded = D({"qd": qd, "qd2": 0, "doingtip": doingtip, "blnd": blnd, "blnd2": blnd2})
            partstodraw.add(partadded)
            if tb(ceff.findpos("effectFadeOut")):
                blnd = (blnd * ceff.effectfadeout)
            else:
                blnd = (blnd * 0.85)
            if tb(ceff.findpos("effectFadeOut2")):
                blnd2 = max(0.0, (blnd2 - ceff.effectfadeout2))
                qd = ((lastpnt + pnt) / 2.0)
                qd = (rect(qd, qd) + rect((((-pxlsz.loch) * sz) / 1.6), ((-pxlsz.locv) / 1.6), ((pxlsz.loch * sz) / 1.6), (pxlsz.locv / 1.6)))
                qd = rotatetoquadfix(qd, lookatpoint(lastpnt, pnt))
                if tb(flp):
                    qd = flipquadh(qd)
                partadded.qd2 = qd
            if tb(ceff.findpos("szChange")):
                sz = restrict((sz + ((random(1000) / 1000.0) * ceff.szchange[3])), min(ceff.szchange[1], ceff.szchange[2]), max(ceff.szchange[1], ceff.szchange[2]))
            doingtip = 0
            tlpos = (givegridpos(pnt) + G.gRenderCameraTilePos)
            if tb(G.skyRootsFix) & (not withinboundsoflevel(tlpos)):
                drawquad = 0
                break
            if tb(solidafamv(tlpos, lr)):
                drawquad = 1
                break
        useeffcol = 0
        if tb(ceff.findpos("pickColor")):
            if tb(ceff.pickcolor):
                useeffcol = 1
        if tb(drawquad):
            for tmp_part in list(partstodraw):
                part = tmp_part
                if part.doingtip == 1:
                    vars = ceff.tipvars
                    pxlsz = ceff.tippxlsz
                else:
                    vars = ceff.vars
                    pxlsz = ceff.pxlsz
                if tb(part.doingtip):
                    effgraf = member("previewImprt")
                    if not eq(G.gLastImported, ceff.tipgraf):
                        member("previewImprt").importfileinto(cat("Effects/", ceff.tipgraf, ".png"))
                        effgraf.name = "previewImprt"
                        G.gLastImported = ceff.tipgraf
                    effgraf = effgraf.image
                var = random(vars)
                if tb(ceff.findpos("heightAffectVar")) & (part.doingtip != 1):
                    varbias = restrict((varbias + ceff.heightaffectvar), 0, 1)
                    var = random(restrict(toint((vars * varbias)), 1, vars))
                templayers = totallayers
                temprepeatl = repeatl.duplicate()
                if tb(part.doingtip):
                    templayers = totallayerstip
                    temprepeatl = repeatltip.duplicate()
                currentimagelayer = 0
                tempimagelayers = temprepeatl.count
                for dl in span(0, (templayers - 1)):
                    if (d + dl) > 29:
                        break
                    grab = rect((pxlsz.loch * (var - 1)), (1 + (pxlsz.locv * currentimagelayer)), (pxlsz.loch * var), (1 + (pxlsz.locv * (currentimagelayer + 1))))
                    if tb(useeffcol):
                        layer((d + dl)).copypixels(effgraf, part.qd, grab, D({"color": G.colr, "ink": 36}))
                        if not eq(G.colr, color(0, 255, 0)):
                            grab = (grab + rect(0, (pxlsz.locv * tempimagelayers), 0, (pxlsz.locv * tempimagelayers)))
                            copypixelstoeffectcolor(G.gdLayer, (d + dl), part.qd, "previewImprt", grab, 0.5, part.blnd)
                            if (tb(ceff.findpos("effectFadeOut2")) & (part.blnd2 > 0)) & (not part.doingtip):
                                copypixelstoeffectcolor(G.gdLayer, (d + dl), part.qd2, "softBrush1", member("softBrush1").rect, 0.5, part.blnd2)
                    else:
                        layer((d + dl)).copypixels(effgraf, part.qd, grab, D({"ink": 36}))
                        if tb(ceff.findpos("forceGrad")):
                            if tb(ceff.forcegrad):
                                grab = (grab + rect(0, (pxlsz.locv * tempimagelayers), 0, (pxlsz.locv * tempimagelayers)))
                                copypixelstoeffectcolor("A", (d + dl), part.qd, "previewImprt", grab, 0.5, part.blnd)
                                copypixelstoeffectcolor("B", (d + dl), part.qd, "previewImprt", grab, 0.5, part.blnd)
                    temprepeatl[1] = (temprepeatl[1] - 1)
                    if not temprepeatl[1]:
                        temprepeatl.deleteat(1)
                        currentimagelayer = (currentimagelayer + 1)
                        if temprepeatl.count == 0:
                            break
                if tb(part.doingtip):
                    effgraf = member("previewImprt")
                    if not eq(G.gLastImported, ceff.nm):
                        member("previewImprt").importfileinto(cat("Effects/", ceff.nm, ".png"))
                        effgraf.name = "previewImprt"
                        G.gLastImported = ceff.nm
                    effgraf = effgraf.image


def init_applycustomindividual(q=None, c=None, effectr=None, ceff=None, effgraf=None, repeatl=None, totallayers=None):
    q2 = None
    c2 = None
    mtrx = None
    totalimagelayers = None
    currentimagelayer = None
    d = None
    lr = None
    solidcheck = None
    mdpnt = None
    pnt = None
    clingerside = None
    var = None
    sz = None
    rot = None
    flp = None
    rootamt = None
    qd = None
    useeffcol = None
    dl = None
    grab = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    mtrx = effectr.mtrx
    totalimagelayers = repeatl.count
    currentimagelayer = 0
    case8 = low(G.lrSup)
    if case8 == "all":
        d = random(29)
    elif case8 == "1":
        d = random(9)
    elif case8 == "2":
        d = ((random(10) - 1) + 10)
    elif case8 == "3":
        d = ((random(10) - 1) + 20)
    elif case8 == "1:st and 2:nd":
        d = random(19)
    elif case8 == "2:nd and 3:rd":
        d = ((random(20) - 1) + 10)
    else:
        d = random(29)
    lr = ((1 + (d > 9)) + (d > 19))
    solidcheck = solidafamv(P(q2, (c2 + 1)), lr)
    if low(ceff.tp) == "individualhanger":
        solidcheck = solidafamv(P(q2, (c2 - 1)), lr)
    elif low(ceff.tp) == "individualclinger":
        solidcheck = (solidafamv(P((q2 - 1), c2), lr) + solidafamv(P((q2 + 1), c2), lr))
    if (not solid(q2, c2, lr)) & tb(solidcheck):
        mdpnt = givemiddleoftile(P(q, c))
        pnt = (mdpnt + P((random(21) - 11), 10))
        if low(ceff.tp) == "individualhanger":
            pnt = (mdpnt + P((random(21) - 11), -10))
        elif low(ceff.tp) == "individualclinger":
            clingerside = ((-solidafamv(P((q2 - 1), c2), lr)) + solidafamv(P((q2 + 1), c2), lr))
            pnt = (mdpnt + P((10 * clingerside), (random(21) - 11)))
        var = random(ceff.vars)
        if tb(ceff.findpos("strengthAffectVar")):
            var = random(restrict(toint(((ceff.vars * ((mtrx[q2][c2] - 11) + random(21))) * 0.01)), 1, ceff.vars))
        sz = ((random(41) + 79) / 100.0)
        if tb(ceff.findpos("szVar")):
            if eq(ceff.szvar[1], ceff.szvar[2]):
                sz = ceff.szvar[1]
            else:
                sz = ((random(((ceff.szvar[2] * 1000.0) - (ceff.szvar[1] * 1000.0))) / 1000.0) + ceff.szvar[1])
        rot = 0
        if tb(ceff.findpos("rotVar")):
            rot = (random(((ceff.rotvar * 2) + 1)) - ceff.rotvar)
        if low(ceff.tp) == "individualhanger":
            rot = (rot + 180)
        elif low(ceff.tp) == "individualclinger":
            rot = ((rot + 180) + (90 * clingerside))
        flp = 0
        if tb(ceff.findpos("randomFlip")):
            if tb(ceff.randomflip):
                flp = (random(2) - 1)
        rootamt = 5
        if tb(ceff.findpos("rootAmt")):
            rootamt = ceff.rootamt
        qd = rotaterectaroundpoint(rect(((-(ceff.pxlsz.loch / 2.0)) * sz), ((-ceff.pxlsz.locv) * sz), ((ceff.pxlsz.loch / 2.0) * sz), rootamt), pnt, rot)
        if tb(flp):
            qd = flipquadh(qd)
        useeffcol = 0
        if tb(ceff.findpos("pickColor")):
            if tb(ceff.pickcolor):
                useeffcol = 1
        for dl in span(0, (totallayers - 1)):
            grab = rect((ceff.pxlsz.loch * (var - 1)), (1 + (ceff.pxlsz.locv * currentimagelayer)), (ceff.pxlsz.loch * var), (1 + (ceff.pxlsz.locv * (currentimagelayer + 1))))
            if tb(useeffcol):
                layer((d + dl)).copypixels(effgraf, qd, grab, D({"color": G.colr, "ink": 36}))
                if not eq(G.colr, color(0, 255, 0)):
                    if tb(ceff.findpos("hasGrad")):
                        if tb(ceff.hasgrad):
                            grab = (grab + rect(0, (ceff.pxlsz.locv * totalimagelayers), 0, (ceff.pxlsz.locv * totalimagelayers)))
                    copypixelstoeffectcolor(G.gdLayer, (d + dl), qd, "previewImprt", grab, 0.5)
            else:
                layer((d + dl)).copypixels(effgraf, qd, grab, D({"ink": 36}))
                if tb(ceff.findpos("forceGrad")):
                    if tb(ceff.forcegrad):
                        grab = (grab + rect(0, (ceff.pxlsz.locv * totalimagelayers), 0, (ceff.pxlsz.locv * totalimagelayers)))
                        copypixelstoeffectcolor("A", (d + dl), qd, "previewImprt", grab, 0.5)
                        copypixelstoeffectcolor("B", (d + dl), qd, "previewImprt", grab, 0.5)
            repeatl[1] = (repeatl[1] - 1)
            if not repeatl[1]:
                repeatl.deleteat(1)
                currentimagelayer = (currentimagelayer + 1)
                if repeatl.count == 0:
                    break


def init_applycustomwall(q=None, c=None, effectr=None, ceff=None, effgraf=None, repeatl=None, totallayers=None):
    q2 = None
    c2 = None
    mtrx = None
    totalimagelayers = None
    currentimagelayer = None
    dmin = None
    dmax = None
    mdpnt = None
    amount_ = None
    k = None
    pnt = None
    sz = None
    x = None
    canplace = None
    d = None
    lr = None
    cl = None
    dp = None
    rad = None
    dr = None
    temppt = None
    var = None
    grab = None
    rot = None
    flp = None
    qd = None
    useeffcol = None
    j = None
    oqd = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    mtrx = effectr.mtrx
    totalimagelayers = repeatl.count
    currentimagelayer = 0
    case9 = low(G.lrSup)
    if case9 == "all":
        dmin = 0
        dmax = 29
    elif case9 == "1":
        dmin = 0
        dmax = 9
    elif case9 == "2":
        dmin = 10
        dmax = 19
    elif case9 == "3":
        dmin = 20
        dmax = 29
    elif case9 == "1:st and 2:nd":
        dmin = 0
        dmax = 19
    elif case9 == "2:nd and 3:rd":
        dmin = 10
        dmax = 29
    else:
        dmin = 0
        dmax = 29
    mdpnt = givemiddleoftile(P(q, c))
    amount_ = 20
    if ceff.findpos("placeAmt") > 0:
        amount_ = ceff.placeamt
    for k in span(1, max(1, toint(((amount_ * mtrx[q2][c2]) / 100.0)))):
        pnt = (mdpnt + P((random(21) - 11), (random(21) - 11)))
        sz = ((random(41) + 79) / 100.0)
        if tb(ceff.findpos("szVar")):
            if eq(ceff.szvar[1], ceff.szvar[2]):
                sz = ceff.szvar[1]
            elif tb(ceff.findpos("strengthAffectSize")):
                x = restrict(((mtrx[q2][c2] - 11) + random(21)), 1, 100)
                sz = ((ceff.szvar[1] * (1.0 - power((x / 100.0), 0.85))) + (ceff.szvar[2] * power((x / 100.0), 0.85)))
            else:
                sz = (((random((((ceff.szvar[2] * 1000.0) - (ceff.szvar[1] * 1000.0)) + 1)) - 1) / 1000.0) + ceff.szvar[1])
        canplace = 0
        d = -1
        lr = 0
        cl = color(255, 255, 255)
        for dp in span(toint(dmin), dmax):
            rad = (sz / 2.0)
            for tmp_dr in list(L([P(0, 0), P(-1, 0), P(0, -1), P(0, 1), P(1, 0)])):
                dr = tmp_dr
                temppt = P(toint((pnt.loch + (dr.loch * rad))), toint((pnt.locv + (dr.locv * rad))))
                if not eq(layer(dp).getpixel(temppt.loch, temppt.locv), color(255, 255, 255)):
                    canplace = 1
                    cl = layer(dp).getpixel(temppt.loch, temppt.locv)
                    if ceff.findpos("can3D") > 0:
                        if (ceff.can3d == 1) | ((ceff.can3d == 2) & tb(G.effectIn3D)):
                            d = max(0, (dp - 2))
                        else:
                            d = dp
                    else:
                        d = dp
                    lr = ((1 + (d > 9)) + (d > 19))
                    break
            if canplace == 1:
                break
        if (canplace == 1) & (ceff.findpos("requireSolid") > 0):
            if ceff.requiresolid == 1:
                canplace = solidafamv(P(q2, c2), lr)
        if (canplace == 1) & (d > -1):
            d = restrict(((d - 1) + random(2)), dmin, dmax)
            var = random(ceff.vars)
            if tb(ceff.findpos("strengthAffectVar")):
                var = random(restrict(toint(((ceff.vars * ((mtrx[q2][c2] - 11) + random(21))) * 0.01)), 1, ceff.vars))
            grab = rect((ceff.pxlsz.loch * (var - 1)), 1, (ceff.pxlsz.loch * var), (1 + ceff.pxlsz.locv))
            rot = 0
            if tb(ceff.findpos("randomRotat")):
                if tb(ceff.randomrotat):
                    rot = (random(361) - 1)
            flp = 0
            if tb(ceff.findpos("randomFlip")):
                if tb(ceff.randomflip):
                    flp = (random(2) - 1)
            qd = (rect(pnt, pnt) + rect((-(ceff.pxlsz / 2.0)), (ceff.pxlsz / 2.0)))
            qd = rotatetoquadfix(qd, rot)
            if tb(flp):
                qd = flipquadh(qd)
            useeffcol = 0
            if tb(ceff.findpos("pickColor")):
                if tb(ceff.pickcolor):
                    useeffcol = 1
            if tb(ceff.findpos("outline")):
                if tb(ceff.outline):
                    for tmp_j in list(L([L([P(-1, -1), color(0, 0, 255)]), L([P(-0, -1), color(0, 0, 255)]), L([P(-1, -0), color(0, 0, 255)]), L([P(1, 1), color(255, 0, 0)]), L([P(0, 1), color(255, 0, 0)]), L([P(1, 0), color(255, 0, 0)])])):
                        j = tmp_j
                        oqd = L([(qd[1] + j[1]), (qd[2] + j[1]), (qd[3] + j[1]), (qd[4] + j[1])])
                        layer(d).copypixels(effgraf, oqd, grab, D({"color": j[2], "ink": 36}))
            if tb(useeffcol):
                layer(d).copypixels(effgraf, qd, grab, D({"color": G.colr, "ink": 36}))
                if not eq(G.colr, color(0, 255, 0)):
                    if tb(ceff.findpos("hasGrad")):
                        if tb(ceff.hasgrad):
                            grab = (grab + rect(0, ceff.pxlsz.locv, 0, ceff.pxlsz.locv))
                    copypixelstoeffectcolor(G.gdLayer, d, qd, "previewImprt", grab, 0.5)
            else:
                layer(d).copypixels(effgraf, qd, grab, D({"ink": 36}))
                if tb(ceff.findpos("forceGrad")):
                    if tb(ceff.forcegrad):
                        grab = (grab + rect(0, ceff.pxlsz.locv, 0, ceff.pxlsz.locv))
                        copypixelstoeffectcolor("A", d, qd, "previewImprt", grab, 0.5)
                        copypixelstoeffectcolor("B", d, qd, "previewImprt", grab, 0.5)


def init_applycustomefftexture(q=None, c=None, effectr=None, ceff=None, effgraf=None):
    q2 = None
    c2 = None
    mtrx = None
    layerimages = None
    layerimagesa = None
    layerimagesb = None
    dldld = None
    dmin = None
    dmax = None
    clrmask = None
    maskred = None
    maskgreen = None
    maskblue = None
    maskeffa = None
    maskeffb = None
    bleed = None
    useeffcol = None
    placeamt = None
    affop = None
    requiresolid = None
    fc = None
    dt = None
    lr = None
    lraddc = None
    sld = None
    deepeffect = None
    effst = None
    placecount = None
    placed = None
    pnt = None
    var = None
    lch = None
    lcv = None
    gtcl = None
    lr2 = None
    layerlr = None
    layerlra = None
    layerlrb = None
    layerlrab = None
    lrclr = None
    gradclr = None
    q2 = (q + G.gRenderCameraTilePos.loch)
    c2 = (c + G.gRenderCameraTilePos.locv)
    mtrx = effectr.mtrx
    layerimages = L([])
    layerimagesa = L([])
    layerimagesb = L([])
    for dldld in span(0, 29):
        layerimages.add(layer(dldld))
        layerimagesa.add(gradient("A", dldld))
        layerimagesb.add(gradient("B", dldld))
    case10 = low(G.lrSup)
    if case10 == "all":
        dmin = 0
        dmax = 29
    elif case10 == "1":
        dmin = 0
        dmax = 9
    elif case10 == "2":
        dmin = 10
        dmax = 19
    elif case10 == "3":
        dmin = 20
        dmax = 29
    elif case10 == "1:st and 2:nd":
        dmin = 0
        dmax = 19
    elif case10 == "2:nd and 3:rd":
        dmin = 10
        dmax = 29
    else:
        dmin = 0
        dmax = 29
    clrmask = 2
    if tb(ceff.findpos("clrMask")):
        clrmask = ceff.clrmask
    maskred = (bitand(clrmask, 1) == 1)
    maskgreen = (bitand(clrmask, 2) == 2)
    maskblue = (bitand(clrmask, 4) == 4)
    maskeffa = (bitand(clrmask, 8) == 8)
    maskeffb = (bitand(clrmask, 16) == 16)
    bleed = 0
    useeffcol = 0
    if tb(ceff.findpos("pickColor")):
        if tb(ceff.pickcolor):
            useeffcol = 1
    if tb(ceff.findpos("bleed")):
        bleed = ceff.bleed
    placeamt = 20
    if tb(ceff.findpos("placeAmt")):
        placeamt = ceff.placeamt
    affop = 0.05
    if tb(ceff.findpos("affectOpenAreas")):
        affop = ceff.affectopenareas
    requiresolid = 0
    if tb(ceff.findpos("requireSolid")):
        requiresolid = ceff.requiresolid
    fc = (affop + ((1.0 - affop) * (1 - ((1 - solidafamv(P(q2, c2), 3)) * requiresolid))))
    for dt in span(1, 30):
        lr = (30 - dt)
        if (lr == 9) | (lr == 19):
            lraddc = ((1 + (dt > 9)) + (dt > 19))
            sld = (1 - ((1 - solid(q2, c2, lraddc)) * requiresolid))
            fc = (affop + ((1.0 - affop) * (1 - ((1 - solidafamv(P(q2, c2), lraddc)) * requiresolid))))
        deepeffect = 0
        if (((not lr) | (lr == 10)) | (lr == 20)) | (not sld):
            deepeffect = 1
        effst = mtrx[q2][c2]
        placecount = ((((effst * (0.2 + (0.8 * deepeffect))) * 0.01) * placeamt) * fc)
        if (lr >= dmin) & (lr <= dmax):
            for placed in span(1, placecount):
                pnt = (givemiddleoftile(P(q, c)) + P((random(21) - 11), (random(21) - 11)))
                if tb(deepeffect):
                    pnt = ((P((q - 1), (c - 1)) * 20) + P(random(20), random(20)))
                else:
                    if random(2) == 1:
                        pnt = ((P((q - 1), (c - 1)) * 20) + P((1 + (19 * (random(2) - 1))), random(20)))
                    else:
                        pnt = ((P((q - 1), (c - 1)) * 20) + P(random(20), (1 + (19 * (random(2) - 1)))))
                var = random(ceff.vars)
                if tb(ceff.findpos("strengthAffectVar")):
                    if tb(ceff.strengthaffectvar):
                        var = random(restrict(toint(((ceff.vars * ((effst - 11) + random(21))) * 0.01)), 1, ceff.vars))
                for lch in span(0, (ceff.pxlsz.loch - 1)):
                    for lcv in span(0, (ceff.pxlsz.locv - 1)):
                        gtcl = effgraf.getpixel((lch + ((var - 1) * ceff.pxlsz.loch)), (lcv + 1))
                        if not eq(gtcl, G.DRWhite):
                            for lr2 in span(toint(lr), restrict((lr + bleed), dmin, 29)):
                                layerlr = layerimages[(lr2 + 1)]
                                layerlra = layerimagesa[(lr2 + 1)]
                                layerlrb = layerimagesb[(lr2 + 1)]
                                layerlrab = L([layerlra, layerlrb])
                                lrclr = layerlr.getpixel(((pnt.loch - div(ceff.pxlsz.loch, 2)) + lch), ((pnt.locv - div(ceff.pxlsz.locv, 2)) + lcv))
                                if tb(init_doescolorfitmask(lrclr, maskred, maskgreen, maskblue, maskeffa, maskeffb)):
                                    if tb(useeffcol):
                                        layerlr.setpixel(((pnt.loch - div(ceff.pxlsz.loch, 2)) + lch), ((pnt.locv - div(ceff.pxlsz.locv, 2)) + lcv), G.colr)
                                        if tb(ceff.findpos("hasGrad")):
                                            if tb(ceff.hasgrad):
                                                gradclr = effgraf.getpixel((lch + ((var - 1) * ceff.pxlsz.loch)), ((lcv + 1) + ceff.pxlsz.locv))
                                                if low(G.gdLayer) != "c":
                                                    layerlrab[((low(G.gdLayer) == "a") + ((low(G.gdLayer) == "b") * 2))].setpixel(((pnt.loch - div(ceff.pxlsz.loch, 2)) + lch), ((pnt.locv - div(ceff.pxlsz.locv, 2)) + lcv), gradclr)
                                    else:
                                        layerlr.setpixel(((pnt.loch - div(ceff.pxlsz.loch, 2)) + lch), ((pnt.locv - div(ceff.pxlsz.locv, 2)) + lcv), gtcl)
                                        if tb(ceff.findpos("forceGrad")):
                                            if tb(ceff.forcegrad):
                                                gradclr = effgraf.getpixel((lch + ((var - 1) * ceff.pxlsz.loch)), ((lcv + 1) + ceff.pxlsz.locv))
                                                layerlra.setpixel(((pnt.loch - div(ceff.pxlsz.loch, 2)) + lch), ((pnt.locv - div(ceff.pxlsz.locv, 2)) + lcv), gradclr)
                                                layerlrb.setpixel(((pnt.loch - div(ceff.pxlsz.loch, 2)) + lch), ((pnt.locv - div(ceff.pxlsz.locv, 2)) + lcv), gradclr)


def init_doescolorfitmask(clr=None, maskred=None, maskgreen=None, maskblue=None, maskeffa=None, maskeffb=None):
    if tb(maskred) & (eq(clr, color(255, 0, 0))):
        return 1
    if tb(maskgreen) & (eq(clr, color(0, 255, 0))):
        return 1
    if tb(maskblue) & (eq(clr, color(0, 0, 255))):
        return 1
    if tb(maskeffa):
        if tb(maskred) & (eq(clr, color(150, 0, 150))):
            return 1
        if tb(maskgreen) & (eq(clr, color(255, 0, 255))):
            return 1
        if tb(maskblue) & (eq(clr, color(255, 150, 255))):
            return 1
    if tb(maskeffb):
        if tb(maskred) & (eq(clr, color(0, 150, 150))):
            return 1
        if tb(maskgreen) & (eq(clr, color(0, 255, 255))):
            return 1
        if tb(maskblue) & (eq(clr, color(150, 255, 255))):
            return 1
    return 0


def dirveclb(pointa=None, pointb=None):
    pointb = (pointb - pointa)
    if eq(pointb, P(0, 0)):
        return P(0, 1)
    else:
        return div(pointb, lsqrt(((pointb.loch * pointb.loch) + (pointb.locv * pointb.locv))))


def rotatetoquadfix(rct=None, deg=None):
    mdpt = None
    halfwidth = None
    halfheight = None
    mdpt = P(((rct.left + rct.right) * 0.5), ((rct.top + rct.bottom) * 0.5))
    halfwidth = ((rct.right - rct.left) / 2.0)
    halfheight = ((rct.bottom - rct.top) / 2.0)
    if mod(tofloat(deg), 360.0) == 0.0:
        return L([P(rct.left, rct.top), P(rct.right, rct.top), P(rct.right, rct.bottom), P(rct.left, rct.bottom)])
    elif mod(tofloat(deg), 360.0) == 180.0:
        return L([P(rct.right, rct.bottom), P(rct.left, rct.bottom), P(rct.left, rct.top), P(rct.right, rct.top)])
    elif mod(tofloat(deg), 360.0) == 90.0:
        return L([(mdpt + P((-halfheight), halfwidth)), (mdpt + P((-halfheight), (-halfwidth))), (mdpt + P(halfheight, (-halfwidth))), (mdpt + P(halfheight, halfwidth))])
    elif mod(tofloat(deg), 360.0) == 270.0:
        return L([(mdpt + P(halfheight, (-halfwidth))), (mdpt + P(halfheight, halfwidth)), (mdpt + P((-halfheight), halfwidth)), (mdpt + P((-halfheight), (-halfwidth)))])
    else:
        return rotatetoquad(rct, deg)


def rotatepnt(pnt=None, ang=None):
    dist = None
    ang = ((((ang + lookatpoint(P(0, 0), pnt)) - 90) * pi) / 180.0)
    dist = lsqrt(((pnt.loch * pnt.loch) + (pnt.locv * pnt.locv)))
    return P((cos(ang) * dist), (sin(ang) * dist))


def rotaterectaroundpoint(rct=None, pt=None, ang=None):
    tl = None
    tr = None
    br = None
    bl = None
    tl = rotatepnt(P(rct.left, rct.top), ang)
    tr = rotatepnt(P(rct.right, rct.top), ang)
    br = rotatepnt(P(rct.right, rct.bottom), ang)
    bl = rotatepnt(P(rct.left, rct.bottom), ang)
    return L([(pt + tl), (pt + tr), (pt + br), (pt + bl)])


def flipquadh(qd=None):
    return L([qd[2], qd[1], qd[4], qd[3]])


def vectoradlb(vec=None):
    if not vec.loch:
        if vec.locv < 0:
            return ((-pi) / 2.0)
        else:
            return (pi / 2.0)
    elif vec.loch < 0:
        return (atan(div(vec.locv, vec.loch)) - pi)
    else:
        return atan(div(vec.locv, vec.loch))


def vertfliprect(rct=None):
    return L([P(rct.right, rct.top), P(rct.left, rct.top), P(rct.left, rct.bottom), P(rct.right, rct.bottom)])


def lerppnt(a=None, b=None, val=None):
    return P(lerp(a.loch, b.loch, val), lerp(a.locv, b.locv, val))


def degtovecfac2(deg=None, fach=None, facv=None):
    rad = None
    deg = (deg + 90)
    deg = (-deg)
    rad = ((tofloat((deg / 360.0)) * pi) * 2)
    return P(((-cos(rad)) * fach), (sin(rad) * facv))


def givedirfor90degrtoline(pnt1=None, pnt2=None):
    x1 = None
    y1 = None
    x2 = None
    y2 = None
    ydiff = None
    xdiff = None
    dir = None
    newdir = None
    newpnt = None
    fac = None
    x1 = pnt1.loch
    y1 = pnt1.locv
    x2 = pnt2.loch
    y2 = pnt2.locv
    ydiff = (y1 - y2)
    xdiff = (x1 - x2)
    if bool(xdiff):
        dir = div(ydiff, xdiff)
    else:
        dir = 1
    if bool(dir):
        newdir = (-1.0 / dir)
    else:
        newdir = 1
    newpnt = P(1, newdir)
    fac = 1
    if x2 < x1:
        if y2 < y1:
            fac = 1
        else:
            fac = -1
    else:
        if y2 < y1:
            fac = 1
        else:
            fac = -1
    newpnt = (newpnt * fac)
    newpnt = div(newpnt, diag(P(0, 0), newpnt))
    return newpnt


def rotatepntfromorigo(pnt=None, org=None, rotat=None):
    realdir = None
    diagonal = None
    newdir = None
    vec = None
    rotatedpnt = None
    realdir = lookatpoint(org, pnt)
    diagonal = diag(org, pnt)
    newdir = (realdir - rotat)
    vec = degtovec(newdir)
    rotatedpnt = (org + (vec * diagonal))
    return rotatedpnt


def lerpvector(a=None, b=None, l=None):
    return P(lerp(a.loch, b.loch, l), lerp(a.locv, b.locv, l))


def bezier(a=None, ca=None, b=None, cb=None, f=None):
    middlecontrol = None
    middlecontrol = lerpvector(ca, cb, f)
    ca = lerpvector(a, ca, f)
    cb = lerpvector(cb, b, f)
    ca = lerpvector(ca, middlecontrol, f)
    cb = lerpvector(middlecontrol, cb, f)
    return lerpvector(ca, cb, f)


def spheredepth(startradius=None, depthamount=None):
    if not depthamount:
        return startradius
    elif depthamount > startradius:
        return 0
    else:
        return lsqrt((power(startradius, 2) - power(depthamount, 2)))


def randomrange(minimum=None, maximum=None):
    return (min(minimum, maximum) + random(abs((maximum - minimum))))


def hermiteinterpolation(p1=None, v1=None, p2=None, v2=None, t=None):
    t2 = None
    t3 = None
    t2 = (t * t)
    t3 = (t2 * t)
    return bezier(p1, (p1 + (v1 * 3)), p2, (p2 + (v2 * -3)), t)


def mag(pnt=None):
    return lsqrt(((pnt.loch * pnt.loch) + (pnt.locv * pnt.locv)))


def distancebetweenpoints(p1=None, p2=None):
    dif = None
    dif = (p1 - p2)
    return mag(dif)


def clamp(a=None, mn=None, mx=None):
    return min(max(a, mn), mx)


def maprange(a1=None, a2=None, b1=None, b2=None, s=None):
    return (b1 + div(((s - a1) * (b2 - b1)), (a2 - a1)))


def sign(a=None):
    if a > 0:
        return 1
    elif a < 0:
        return -1
    return 0


def maxabs(a=None, b=None):
    if abs(a) > abs(b):
        return a
    return b


def vectodeg(pnt=None):
    normalizedpoint = None
    normalizedpoint = div(pnt, mag(pnt))
    return (atan(div((-normalizedpoint.loch), normalizedpoint.locv)) * 57.2958)


def drawlumpysphereatpoint(pnt=None, layer_=None, rad=None, depthrad=None, col=None):
    lyr = None
    drawrec = None
    layeroffset = None
    factor = None
    currentrad = None
    currentlayer = None
    lyr = clamp(layer_, 0, 29)
    if not depthrad:
        drawrec = rect((pnt.loch - rad), (pnt.locv - rad), (pnt.loch + rad), (pnt.locv + rad))
        drawrec = rotatetoquad(drawrec, random(360))
        member(cat("layer", lyr)).copypixels(member("lumpyCircle"), drawrec, member("lumpyCircle").rect, D({"color": col, "ink": 36}))
        return
    for layeroffset in span(0, depthrad):
        factor = (tofloat(layeroffset) / tofloat((depthrad + 1.0)))
        currentrad = (rad * (1.0 - power(factor, 1.5)))
        drawrec = rect((pnt.loch - currentrad), (pnt.locv - currentrad), (pnt.loch + currentrad), (pnt.locv + currentrad))
        drawrec = rotatetoquad(drawrec, random(360))
        currentlayer = clamp((lyr - layeroffset), 0, 29)
        layer(currentlayer).copypixels(member("lumpyCircle"), drawrec, member("lumpyCircle").rect, D({"color": col, "ink": 36}))


def drawlumpysphereline(res=None, pnt1=None, lyr1=None, rad1=None, dpthrad1=None, pnt2=None, lyr2=None, rad2=None, dpthrad2=None, col=None):
    pointdist = None
    iterations = None
    iteration = None
    factor = None
    pnt = None
    lyr = None
    dpthrad = None
    rad = None
    pointdist = distancebetweenpoints(pnt1, pnt2)
    iterations = div(pointdist, res)
    for iteration in span(0, toint(iterations)):
        factor = (tofloat(iteration) / tofloat(iterations))
        pnt = lerpvector(pnt1, pnt2, factor)
        lyr = toint(lerp(lyr1, lyr2, factor))
        dpthrad = lerp(dpthrad1, dpthrad2, factor)
        rad = lerp(rad1, rad2, factor)
        drawlumpysphereatpoint(pnt, lyr, rad, dpthrad, col)


def drawleaf(pnt=None, lyr=None, rot=None, xrot=None, glowintensity=None, effectlayer=None):
    variant = None
    drawarea = None
    col = None
    uoffset = None
    voffset = None
    imgarea = None
    variant = (random(7) - 1)
    drawarea = rect((pnt.loch - 12), (pnt.locv - 24), (pnt.loch + 12), (pnt.locv + 24))
    drawarea = rotatetoquad(drawarea, rot)
    col = color(0, 255, 0)
    if low(effectlayer) == "b":
        col = color(0, 255, 255)
    elif low(effectlayer) == "a":
        col = color(255, 0, 255)
    uoffset = (variant * 24)
    voffset = (xrot * 48)
    imgarea = rect((0 + uoffset), (1 + voffset), (24 + uoffset), (49 + voffset))
    member(cat("layer", lyr)).copypixels(member("fezTreeGraf"), drawarea, imgarea, D({"color": col, "ink": 36}))
    copypixelstoeffectcolor(effectlayer, lyr, drawarea, "fezTreeGrad", imgarea, 1)


def drawfeztreebranchsegment(res=None, pnt1=None, lyr1=None, rad1=None, dpthrad1=None, v1=None, pnt2=None, lyr2=None, rad2=None, dpthrad2=None, v2=None, lumpinessmin=None, lumpinessmax=None, col=None, curvepoints=None):
    pointdist = None
    iterations = None
    iteration = None
    factor = None
    pnt = None
    lyr = None
    dpthrad = None
    rad = None
    pointdist = distancebetweenpoints(pnt1, pnt2)
    iterations = div(pointdist, res)
    for iteration in span(0, toint(iterations)):
        factor = (tofloat(iteration) / tofloat(iterations))
        pnt = hermiteinterpolation(pnt1, v1, pnt2, v2, factor)
        lyr = toint(lerp(lyr1, lyr2, factor))
        dpthrad = lerp(dpthrad1, dpthrad2, factor)
        rad = lerp(rad1, rad2, factor)
        curvepoints.add(L([pnt, lyr]))
        drawlumpysphereatpoint(pnt, lyr, (rad + randomrange(lumpinessmin, lumpinessmax)), dpthrad, col)


def drawfeztreeatposition(treebasepos=None, treebaseangle=None, treeleavespos=None, treeleavessize=None, treeleavesangle=None, treelayer=None, effectlayer=None, leafdensity=None):
    leavesradiusx = None
    leavesradiusy = None
    leavesarea = None
    leavesperimeter = None
    depthoscillations = None
    depthmaxoffset = None
    branchpath = None
    offsetamountx = None
    offsetamounty = None
    iterations = None
    subdivideindex = None
    newbranchpath = None
    offsetindex = None
    ind = None
    currentpoint = None
    nextpoint = None
    middlepoint = None
    pointdist = None
    amounttooffsetx = None
    amounttooffsety = None
    branchpathdirections = None
    branchindex = None
    dir = None
    originaldirmag = None
    totaldistance = None
    currentdistance = None
    currentdistances = None
    curvepoints = None
    pnt1 = None
    pnt2 = None
    v1 = None
    v2 = None
    factor1 = None
    factor2 = None
    layer1 = None
    layer2 = None
    thickness1 = None
    thickness2 = None
    avgthick = None
    lumpinessmin = None
    lumpinessmax = None
    wirecount = None
    w = None
    wireradiusmin = None
    wireradiusmax = None
    index1 = None
    startpoint = None
    endpoint = None
    slackpoint = None
    slacklength = None
    lastpos = None
    lastlayer = None
    lastwireradius = None
    t = None
    f = None
    lerp1p = None
    lerp2p = None
    currentpos = None
    currentlayer = None
    wireradius = None
    rootcount = None
    root = None
    connectionindex = None
    startpos = None
    startlayer = None
    hoffset = None
    hdirection = None
    vdirection = None
    endpos = None
    endlayer = None
    startcurvederivative = None
    endcurvederivative = None
    blleafpoint = None
    brleafpoint = None
    tlleafpoint = None
    trleafpoint = None
    leafblobcount = None
    lblob = None
    blobsize = None
    bloboffsetradius = None
    tbloboffset = None
    lbloboffset = None
    rbloboffset = None
    xlerp = None
    ylerp = None
    blerp = None
    tlerp = None
    blobpos = None
    blobdepth = None
    bloblayer = None
    fleafcount = None
    fleaf = None
    leafpos = None
    leafspacepnt = None
    normalizedpoint = None
    leafrot = None
    leaflayer = None
    weirddisttoedge = None
    leafxrot = None
    sleafcount = None
    sleaf = None
    leafside = None
    sidelerp = None
    leafhorizontaloffsetvector = None
    hoffsetamount = None
    voffsetamount = None
    danglecount = None
    dangleindex = None
    lerpfactor = None
    danglepos = None
    dangleposbottom = None
    danglelayer = None
    deriv = None
    dangleradius = None
    dangleendradius = None
    leavesradiusx = treeleavessize.loch
    leavesradiusy = treeleavessize.locv
    leavesarea = ((leavesradiusx * 2) * (leavesradiusy * 2))
    leavesperimeter = ((leavesradiusx * 2) + (leavesradiusy * 4))
    depthoscillations = randomrange(1, 3)
    depthmaxoffset = randomrange(1, 7)
    branchpath = L([treebasepos, treeleavespos])
    offsetamountx = 0.8
    offsetamounty = 0.1
    for iterations in span(0, 1):
        subdivideindex = random((branchpath.count - 1))
        newbranchpath = L([])
        offsetindex = 1
        ind = 1
        tmp_ind = 1
        while tmp_ind <= branchpath.count:
            ind = tmp_ind
            currentpoint = branchpath[ind]
            newbranchpath.add(currentpoint)
            if eq(subdivideindex, ind):
                nextpoint = branchpath[(ind + 1)]
                middlepoint = lerpvector(currentpoint, nextpoint, 0.5)
                pointdist = distancebetweenpoints(currentpoint, nextpoint)
                amounttooffsetx = ((pointdist * 0.5) * offsetamountx)
                amounttooffsety = ((pointdist * 0.5) * offsetamounty)
                middlepoint = (middlepoint + P(randomrange((-amounttooffsetx), amounttooffsetx), randomrange((-amounttooffsety), amounttooffsety)))
                newbranchpath.add(middlepoint)
            tmp_ind = toint(ind) + 1
        branchpath = newbranchpath
    branchpathdirections = L([(degtovec((treebaseangle + randomrange(-10, 10))) * -25)])
    tmp_branchIndex = 2
    while tmp_branchIndex <= (branchpath.count - 1):
        branchindex = tmp_branchIndex
        dir = (branchpath[(branchindex + 1)] - branchpath[(branchindex - 1)])
        originaldirmag = mag(dir)
        dir = (dir * P(2, 1))
        dir = (div(dir, mag(dir)) * originaldirmag)
        branchpathdirections.add((dir * 0.2))
        tmp_branchIndex = toint(branchindex) + 1
    branchpathdirections.add((degtovec(tofloat(treeleavesangle)) * 30))
    totaldistance = 0
    for branchindex in span(1, (branchpath.count - 1)):
        totaldistance = (totaldistance + distancebetweenpoints(branchpath[branchindex], branchpath[(branchindex + 1)]))
    currentdistance = 0
    currentdistances = L([])
    curvepoints = L([])
    tmp_branchIndex = 1
    while tmp_branchIndex <= (branchpath.count - 1):
        branchindex = tmp_branchIndex
        pnt1 = branchpath[branchindex]
        pnt2 = branchpath[(branchindex + 1)]
        v1 = branchpathdirections[branchindex]
        v2 = branchpathdirections[(branchindex + 1)]
        factor1 = div(currentdistance, totaldistance)
        currentdistances.add(currentdistance)
        currentdistance = (currentdistance + distancebetweenpoints(pnt1, pnt2))
        factor2 = div(currentdistance, totaldistance)
        currentdistances.add(currentdistance)
        layer1 = toint(max(1, ((sin(((depthoscillations * 3.1416) * factor1)) * depthmaxoffset) + treelayer)))
        layer2 = toint(max(1, ((sin(((depthoscillations * 3.1416) * factor2)) * depthmaxoffset) + treelayer)))
        thickness1 = (6 + (12 * (1 - lsqrt(factor1))))
        thickness2 = (6 + (12 * (1 - lsqrt(factor2))))
        avgthick = ((thickness1 + thickness2) * 0.5)
        lumpinessmin = 0
        lumpinessmax = toint((avgthick * 0.23))
        drawfeztreebranchsegment(2.5, pnt1, layer1, thickness1, 2, v1, pnt2, layer2, thickness2, 2, v2, lumpinessmin, lumpinessmax, color(0, 255, 0), curvepoints)
        tmp_branchIndex = toint(branchindex) + 1
    wirecount = randomrange(0, 8)
    for w in span(1, wirecount):
        wireradiusmin = randomrange(1, 2)
        wireradiusmax = (wireradiusmin + 2)
        index1 = random((curvepoints.count - 6))
        startpoint = curvepoints[index1]
        endpoint = curvepoints[randomrange((index1 + 5), curvepoints.count)]
        slackpoint = L([lerpvector(startpoint[1], endpoint[1], 0.5), toint(lerp(startpoint[2], endpoint[2], 0.5))])
        slacklength = randomrange(40, 150)
        slackpoint[1] = (slackpoint[1] + P(0, slacklength))
        lastpos = startpoint[1]
        lastlayer = startpoint[2]
        lastwireradius = wireradiusmax
        for t in span(1, 8):
            f = (tofloat(t) / 8.0)
            lerp1p = lerpvector(startpoint[1], slackpoint[1], f)
            lerp2p = lerpvector(slackpoint[1], endpoint[1], f)
            currentpos = lerpvector(lerp1p, lerp2p, f)
            currentlayer = toint(lerp(startpoint[2], endpoint[2], f))
            wireradius = (abs((f - 0.5)) * 2.0)
            wireradius = clamp(maprange(1.0, 0.3, 1.0, 0.0, wireradius), 0.0, 1.0)
            wireradius = lerp(wireradiusmin, wireradiusmax, (wireradius * wireradius))
            wireradius = (wireradius + randomrange(-1, 0))
            drawlumpysphereline(1, lastpos, lastlayer, lastwireradius, 0, currentpos, currentlayer, wireradius, 0, color(0, 255, 0))
            lastpos = currentpos
            lastlayer = currentlayer
            lastwireradius = wireradius
    rootcount = randomrange(2, 12)
    for root in span(1, rootcount):
        connectionindex = randomrange(1, 12)
        startpos = curvepoints[connectionindex][1]
        startlayer = curvepoints[connectionindex][2]
        hoffset = randomrange(-30, 30)
        hdirection = degtovec((treebaseangle + 90))
        vdirection = (-degtovec(treebaseangle))
        endpos = ((treebasepos + (hdirection * hoffset)) + (vdirection * 20))
        endlayer = clamp((startlayer + randomrange(-10, 10)), 1, 29)
        startcurvederivative = (((hdirection * sign(hoffset)) * 30) + (vdirection * 10))
        endcurvederivative = (((hdirection * sign(hoffset)) * 5) + (vdirection * 20))
        drawfeztreebranchsegment(1.5, startpos, startlayer, 6, 2, startcurvederivative, endpos, endlayer, 2, 2, endcurvederivative, -1, 2, color(0, 255, 0), L([]))
    blleafpoint = (treeleavespos + (degtovec((tofloat(treeleavesangle) + 90)) * leavesradiusx))
    brleafpoint = (treeleavespos + (degtovec((tofloat(treeleavesangle) - 90)) * leavesradiusx))
    tlleafpoint = (blleafpoint + ((degtovec(tofloat(treeleavesangle)) * leavesradiusy) * 2))
    trleafpoint = (brleafpoint + ((degtovec(tofloat(treeleavesangle)) * leavesradiusy) * 2))
    leafblobcount = (toint((leavesarea * 0.0075)) + 1)
    for lblob in span(1, leafblobcount):
        blobsize = randomrange(12, 25)
        bloboffsetradius = (blobsize * 0.8)
        tbloboffset = (degtovec(tofloat(treeleavesangle)) * (-bloboffsetradius))
        lbloboffset = (degtovec((tofloat(treeleavesangle) + 90)) * (-bloboffsetradius))
        rbloboffset = (lbloboffset * -1)
        xlerp = (tofloat(random(10000)) / 10000.0)
        ylerp = (tofloat(random(10000)) / 10000.0)
        blerp = lerpvector((blleafpoint + lbloboffset), (brleafpoint + rbloboffset), xlerp)
        tlerp = lerpvector(((tlleafpoint + lbloboffset) + tbloboffset), ((trleafpoint + rbloboffset) + tbloboffset), xlerp)
        blobpos = lerpvector(blerp, tlerp, ylerp)
        blobdepth = toint(maprange(12, 25, 3, 6, blobsize))
        bloblayer = randomrange((treelayer - (10 - blobdepth)), treelayer)
        drawlumpysphereatpoint(blobpos, bloblayer, blobsize, blobdepth, color(0, 255, 0))
    fleafcount = toint(((leavesarea * 0.02) * leafdensity))
    for fleaf in span(1, fleafcount):
        xlerp = (tofloat(random(10000)) / 10000.0)
        ylerp = (tofloat(random(10000)) / 10000.0)
        blerp = lerpvector(blleafpoint, brleafpoint, xlerp)
        tlerp = lerpvector(tlleafpoint, trleafpoint, xlerp)
        leafpos = (lerpvector(blerp, tlerp, ylerp) + P((randomrange(-20, 20) * (1 - ylerp)), randomrange(-5, 5)))
        leafspacepnt = P((xlerp - 0.5), ylerp)
        normalizedpoint = div(leafspacepnt, mag(leafspacepnt))
        leafrot = (atan(div((-normalizedpoint.loch), normalizedpoint.locv)) * 57.2958)
        leafrot = ((leafrot + treeleavesangle) + randomrange(-15, 15))
        leaflayer = randomrange((treelayer - 12), (treelayer - 10))
        weirddisttoedge = max(abs((leafspacepnt.loch * 2)), leafspacepnt.locv)
        leafxrot = toint(maprange(0, 1, 3, 0, weirddisttoedge))
        drawleaf(leafpos, toint(clamp(leaflayer, 0, 29)), leafrot, leafxrot, 0.5, effectlayer)
    sleafcount = toint(((leavesperimeter * 0.57) * leafdensity))
    for sleaf in span(1, sleafcount):
        leafside = random(3)
        sidelerp = (tofloat(random(10000)) / 10000.0)
        leafpos = treeleavespos
        leafspacepnt = P(0, 0)
        leafhorizontaloffsetvector = P(0, 0)
        if leafside == 1:
            leafpos = lerpvector(blleafpoint, tlleafpoint, sidelerp)
            leafspacepnt = P(-0.5, leafside)
            leafhorizontaloffsetvector = degtovec((tofloat(treeleavesangle) + 90))
        elif leafside == 2:
            leafpos = lerpvector(tlleafpoint, trleafpoint, sidelerp)
            leafspacepnt = P((leafside - 0.5), 1)
        elif leafside == 3:
            leafpos = lerpvector(brleafpoint, trleafpoint, sidelerp)
            leafspacepnt = P(0.5, leafside)
            leafhorizontaloffsetvector = degtovec((tofloat(treeleavesangle) - 90))
        normalizedpoint = div((leafpos - treeleavespos), mag((leafpos - treeleavespos)))
        leafrot = (atan(div((-normalizedpoint.loch), normalizedpoint.locv)) * 57.2958)
        leafrot = leafrot
        leafxrot = 0
        leaflayer = randomrange((treelayer - 10), (treelayer + 3))
        hoffsetamount = ((power((1 - sidelerp), 3) * power((tofloat(random(10000)) / 10000.0), 4)) * 20)
        voffsetamount = (power((tofloat(random(10000)) / 10000.0), 5) * 20)
        leafpos = ((leafpos + (leafhorizontaloffsetvector * hoffsetamount)) + (degtovec(tofloat(treeleavesangle)) * maxabs(randomrange(-5, 5), voffsetamount)))
        drawleaf(leafpos, toint(clamp(leaflayer, 0, 29)), leafrot, leafxrot, 0.5, effectlayer)
    danglecount = randomrange(2, 5)
    for dangleindex in span(0, danglecount):
        lerpfactor = (tofloat(random(10000)) / 10000.0)
        danglepos = (lerpvector(blleafpoint, brleafpoint, lerpfactor) + (randomrange(0, -5) * degtovec(tofloat(treeleavesangle))))
        dangleposbottom = (danglepos + P(0, randomrange(30, 80)))
        danglelayer = randomrange((treelayer - 5), treelayer)
        deriv = P(0, 1)
        dangleradius = randomrange(0.2, 1)
        dangleendradius = (dangleradius + 1)
        drawfeztreebranchsegment(1.5, danglepos, danglelayer, dangleradius, 0, deriv, dangleposbottom, danglelayer, dangleendradius, 1, deriv, -1, 2, color(0, 255, 0), L([]))
