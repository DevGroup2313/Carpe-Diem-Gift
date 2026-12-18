"""The cities for the Quiet Screen's far shore (version 3.1), shared by every app that carries the screen.

Each city was rendered in 3D in Blender (blender/land_ancient.py, blender/land_vale.py and blender/land_city.py) and exported for the screen by
blender/land_export.py: four pictures (PREFIX_land.jpg, _lights.jpg, _mask.png, _glow.jpg) and their measures (PREFIX.json);
and, rendered again by day (land_real, LAND_DAY=1; land_export.py day=1), the city in the sun (PREFIX_day_land.jpg and
PREFIX_day.json), which the screen shows by day (3.2).
Each city is an imagined view, not an exact likeness (the ancient ones follow the broad outline of what is known of the
place, with much of the detail invented); the screen says so under its list of cities.

For an app's build:
  blocks(prefix, land_dir)    the cities' pictures as blocks of the page, one a city, each read only when it is chosen
                              (<script type="application/json" id="PREFIX-place-ID">)
  js(prefix, app)             the wiring's part: PLACES, and places() for QuietScreen.create({places: places, place: ...}),
                              in the app's language (English or French) each time it is asked
  words(app)                  the app's own breathing words (English and French): the lantern, and the app's last words
  DEFAULT[app]                the city each app shows until she chooses another
"""
import base64, json, os

# id, night, names and the line said about the city (before the breathing words), in English and in French; where the
# night's line would be wrong in the sun, its own line by day (dlen, dlfr)
PLACES = [
    dict(id="alexandria", world="elven", en="Alexandria", fr="Alexandrie",
         len="Across the harbour, the lighthouse of Alexandria keeps watch.",
         lfr="De l’autre côté du port, le phare d’Alexandrie veille.",
         ht="Aleksandri", lht="Lòt bò pò a, fa Aleksandri a ap veye."),
    dict(id="thebes", world="elven", en="Thebes", fr="Thèbes",
         len="Across the Nile, Thebes sleeps beneath its cliffs.",
         lfr="De l’autre côté du Nil, Thèbes dort au pied de ses falaises.",
         dlen="Across the Nile, Thebes rests beneath its cliffs.",
         dlfr="De l’autre côté du Nil, Thèbes repose au pied de ses falaises.",
         ht="Tèb", lht="Lòt bò Nil la, Tèb ap dòmi anba falèz li yo.",
         dlht="Lòt bò Nil la, Tèb ap repoze anba falèz li yo."),
    dict(id="babylon", world="elven", en="Babylon", fr="Babylone",
         len="Across the river, the great tower of Babylon rises over its gardens.",
         lfr="De l’autre côté du fleuve, la grande tour de Babylone domine ses jardins.",
         ht="Babilòn", lht="Lòt bò rivyè a, gwo tou Babilòn nan leve pi wo pase jaden li yo."),
    dict(id="tenochtitlan", world="elven", en="Tenochtitlan", fr="Tenochtitlan",
         len="Across the lake, Tenochtitlan rests between its volcanoes.",
         lfr="De l’autre côté du lac, Tenochtitlan repose entre ses volcans.",
         ht="Tenochtitlan", lht="Lòt bò lak la, Tenochtitlan ap repoze ant vòlkan li yo."),
    dict(id="minoan", world="elven", en="A Minoan town", fr="Une ville minoenne",
         len="Across the bay, a Minoan town sleeps below the mountain.",
         lfr="De l’autre côté de la baie, une ville minoenne dort au pied de la montagne.",
         dlen="Across the bay, a Minoan town rests below the mountain.",
         dlfr="De l’autre côté de la baie, une ville minoenne repose au pied de la montagne.",
         ht="Yon vil minoyen", lht="Lòt bò lanmè a, yon vil minoyen ap dòmi anba mòn nan.",
         dlht="Lòt bò lanmè a, yon vil minoyen ap repoze anba mòn nan."),
    dict(id="angkor", world="elven", en="Angkor", fr="Angkor",
         len="Across the moat, the towers of Angkor stand in the night.",
         lfr="De l’autre côté des douves, les tours d’Angkor se dressent dans la nuit.",
         dlen="Across the moat, the towers of Angkor stand in the sun.",
         dlfr="De l’autre côté des douves, les tours d’Angkor se dressent au soleil.",
         ht="Angkor", lht="Lòt bò fose a, tou Angkor yo kanpe nan nwit lan.",
         dlht="Lòt bò fose a, tou Angkor yo kanpe nan solèy la."),
    # 4.5 (18 December 2026): the Citadelle Laferriere on the real ground of its mountain (quiet_v3/haiti); the water before it
    # is brought there for the view
    dict(id="citadelle", world="elven", en="The Citadelle", fr="La Citadelle",
         len="Across the water, the Citadelle keeps watch from its mountain.",
         lfr="De l’autre côté de l’eau, la Citadelle veille du haut de sa montagne.",
         ht="Sitadèl la", lht="Lòt bò dlo a, Sitadèl la ap veye sou tèt mòn li."),
    dict(id="vale", world="elven", en="The elven valley", fr="La vallée des elfes",
         len="Across the lake, the elven halls glow among the falls.",
         lfr="De l’autre côté du lac, les demeures des elfes brillent parmi les cascades.",
         dlen="Across the lake, the elven halls stand among the falls.",
         dlfr="De l’autre côté du lac, les demeures des elfes se dressent parmi les cascades.",
         ht="Vale elf yo", lht="Lòt bò lak la, kay elf yo ap klere nan mitan kaskad yo.",
         dlht="Lòt bò lak la, kay elf yo kanpe nan mitan kaskad yo."),
    dict(id="isle", world="elven", en="Númenor", fr="Númenor",
         len="Across the harbour, the white tower of Númenor keeps its silver light.",
         lfr="De l’autre côté du port, la tour blanche de Númenor garde sa lumière d’argent.",
         dlen="Across the harbour, Númenor shines in the sun.",
         dlfr="De l’autre côté du port, Númenor brille au soleil.",
         ht="Númenor", lht="Lòt bò pò a, tou blan Númenor a kenbe limyè ajan li.",
         dlht="Lòt bò pò a, Númenor ap klere nan solèy la."),
    dict(id="shire", world="elven", en="The Shire", fr="La Comté",
         len="Across the pool, the round windows of the Shire glow on the hill.",
         lfr="De l’autre côté de l’étang, les fenêtres rondes de la Comté brillent sur la colline.",
         dlen="Across the pool, the Shire rests in the sun among its gardens.",
         dlfr="De l’autre côté de l’étang, la Comté repose au soleil parmi ses jardins.",
         ht="Shire la", lht="Lòt bò letan an, fenèt won Shire la ap klere sou ti mòn nan.",
         dlht="Lòt bò letan an, Shire la ap repoze nan solèy la, nan mitan jaden li yo."),
    dict(id="city", world="starlit", en="Velaris", fr="Velaris",
         len="Across the water, Velaris, the city of starlight, keeps its lamps lit.",
         lfr="De l’autre côté de l’eau, Velaris, la cité de la lumière des étoiles, garde ses lampes allumées.",
         dlen="Across the water, Velaris rests in the sun.",
         dlfr="De l’autre côté de l’eau, Velaris repose au soleil.",
         ht="Velaris", lht="Lòt bò dlo a, Velaris, vil limyè zetwal yo, kenbe lanp li yo limen.",
         dlht="Lòt bò dlo a, Velaris ap repoze nan solèy la."),
]
IDS = [p["id"] for p in PLACES]
DEFAULT = dict(carpe="alexandria", forge="babylon", phaistos="minoan", ingenium="city", clavis="city")

# the breathing words: the lantern brightens as she breathes in and dims as she breathes out; then each app's last words
_IN_EN, _IN_FR = "Breathe in as the lantern brightens, and out as it dims.", "Inspirez quand la lanterne s’éclaire, expirez quand elle pâlit."
_IN_HT = "Rale souf ou lè lantèn nan ap klere pi fò, epi lage l lè limyè a ap bese."
_LAST = dict(
    carpe=("The day will wait for you.", "La journée vous attendra."),
    forge=("The fire is banked, and your work will keep.", "Le feu couve sous la cendre, et votre ouvrage vous attend."),
    phaistos=("Stay as long as you like.", "Restez aussi longtemps que vous le souhaitez."),
    ingenium=("Stay as long as you like.", "Restez aussi longtemps que vous le souhaitez."),
    clavis=("Stay as long as you like.", "Restez aussi longtemps que vous le souhaitez."),
)
# 3.3: the same last words in Haitian Creole
_LAST_HT = dict(carpe="Jounen an ap tann ou.", forge="Dife a kouvri anba sann, epi travay ou ap tann ou.",
                phaistos="Rete otan ou vle.", ingenium="Rete otan ou vle.", clavis="Rete otan ou vle.")
# the place key and its list
_KEY = dict(en=dict(place="The city on the far shore", places="Choose the city on the far shore",
                    imagined="Each city is an imagined view, not an exact likeness."),
            fr=dict(place="La cité sur l’autre rive", places="Choisir la cité sur l’autre rive",
                    imagined="Chaque cité est une vue imaginée, non une reproduction exacte."),
            ht=dict(place="Vil ki lòt bò dlo a", places="Chwazi vil ki lòt bò dlo a",
                    imagined="Chak vil se yon vizyon nou imajine, li pa yon kopi egzak."))
# 4.0: the corner key and its panel (the view, its light, the sky and the screen), in every app
_CTL = dict(
    en=dict(ctl="The view and its light", whole="Back to the whole view", explore="Explore", close="Close",
            lightDay="Light of the day", lightNight="Light of the night", lHour="By the hour", lDawn="Dawn", lMorning="Morning",
            lNoon="Noon", lAfternoon="Afternoon", lGolden="Golden hour", lDusk="Dusk", lMoonrise="Moonrise", lMoonlight="Moonlight",
            lDeep="Deep night", byHourNow="by the hour", view="View", zoom="Closeness", closer="Closer", further="Further",
            lookLeft="Look left", lookRight="Look right", lookUp="Look up", lookDown="Look down", wholeL="Whole view", cityL="City",
            sky="Sky", clouds="Clouds", calm="Calm", breezy="Breezy", windy="Windy", birds="Birds passing", stars="Falling stars",
            screenL="Screen", wordsL="Words on the screen", motion="Motion", motionApp="As the app", motionOn="Always moving",
            soundL="Soft sound", volume="Volume",
            hint="Drag to look around. Scroll or pinch to come closer. Press the land, the water, the sky or the lantern."),
    fr=dict(ctl="La vue et sa lumière", whole="Revenir à la vue entière", explore="Explorer", close="Fermer",
            lightDay="Lumière du jour", lightNight="Lumière de la nuit", lHour="Selon l’heure", lDawn="Aube", lMorning="Matin",
            lNoon="Midi", lAfternoon="Après-midi", lGolden="Heure dorée", lDusk="Crépuscule", lMoonrise="Lever de lune",
            lMoonlight="Clair de lune", lDeep="Nuit profonde", byHourNow="selon l’heure", view="Vue", zoom="Proximité",
            closer="Plus près", further="Plus loin", lookLeft="Regarder à gauche", lookRight="Regarder à droite",
            lookUp="Regarder en haut", lookDown="Regarder en bas", wholeL="Vue entière", cityL="Cité", sky="Ciel", clouds="Nuages",
            calm="Calme", breezy="Brise", windy="Vent", birds="Oiseaux de passage", stars="Étoiles filantes", screenL="Écran",
            wordsL="Mots à l’écran", motion="Mouvement", motionApp="Comme l’application", motionOn="Toujours en mouvement",
            soundL="Son doux", volume="Volume",
            hint="Faites glisser pour regarder autour. Faites défiler ou pincez pour vous approcher. "
                 "Touchez la terre, l’eau, le ciel ou la lanterne."),
    ht=dict(ctl="Vi a ak limyè li", whole="Retounen nan tout vi a", explore="Eksplore", close="Fèmen",
            lightDay="Limyè lajounen", lightNight="Limyè lannwit", lHour="Dapre lè a", lDawn="Douvanjou", lMorning="Maten",
            lNoon="Midi", lAfternoon="Apremidi", lGolden="Lè dore", lDusk="Labrin", lMoonrise="Lalin k ap leve",
            lMoonlight="Limyè lalin", lDeep="Gwo lannwit", byHourNow="dapre lè a", view="Vi", zoom="Distans", closer="Pi pre",
            further="Pi lwen", lookLeft="Gade agoch", lookRight="Gade adwat", lookUp="Gade anwo", lookDown="Gade anba",
            wholeL="Tout vi a", cityL="Vil", sky="Syèl", clouds="Nwaj", calm="Kalm", breezy="Ti van", windy="Gwo van",
            birds="Zwazo k ap pase", stars="Zetwal file", screenL="Ekran", wordsL="Mo sou ekran an", motion="Mouvman",
            motionApp="Menm jan ak app la", motionOn="Toujou ap bouje", soundL="Son dous", volume="Volim",
            hint="Glise pou gade toupatou. Woule oswa pense pou pwoche. Peze tè a, dlo a, syèl la oswa lantèn nan."))
# 4.5: what floats in the middle of the water (the panel's Water part), and the press line for each choice. Without the lantern a
# ring spreads over the water at each breath out, so the breathing words follow the ring
_NONE_EN = "Breathe out as a ring spreads over the water, and in as the water stills."
_NONE_FR = "Expirez quand un anneau s’étend sur l’eau, inspirez quand l’eau s’apaise."
_NONE_HT = "Lage souf ou lè yon wonn ap gaye sou dlo a, epi rale souf ou lè dlo a kalme."
_MID = dict(
    en=dict(waterL="Water", middle="In the middle", lantern="Lantern", nothing="Nothing", lily="Water lily", float="Glass float",
            boat="Paper boat",
            hintNone="Drag to look around. Scroll or pinch to come closer. Press the land, the water or the sky.",
            hintLily="Drag to look around. Scroll or pinch to come closer. Press the land, the water, the sky or the water lily.",
            hintFloat="Drag to look around. Scroll or pinch to come closer. Press the land, the water, the sky or the glass float.",
            hintBoat="Drag to look around. Scroll or pinch to come closer. Press the land, the water, the sky or the paper boat."),
    fr=dict(waterL="Eau", middle="Au milieu", lantern="Lanterne", nothing="Rien", lily="Nénuphar", float="Flotteur en verre",
            boat="Bateau en papier",
            hintNone="Faites glisser pour regarder autour. Faites défiler ou pincez pour vous approcher. "
                     "Touchez la terre, l’eau ou le ciel.",
            hintLily="Faites glisser pour regarder autour. Faites défiler ou pincez pour vous approcher. "
                     "Touchez la terre, l’eau, le ciel ou le nénuphar.",
            hintFloat="Faites glisser pour regarder autour. Faites défiler ou pincez pour vous approcher. "
                      "Touchez la terre, l’eau, le ciel ou le flotteur en verre.",
            hintBoat="Faites glisser pour regarder autour. Faites défiler ou pincez pour vous approcher. "
                     "Touchez la terre, l’eau, le ciel ou le bateau en papier."),
    ht=dict(waterL="Dlo", middle="Nan mitan", lantern="Lantèn", nothing="Anyen", lily="Flè sou dlo", float="Boul vè",
            boat="Batò papye",
            hintNone="Glise pou gade toupatou. Woule oswa pense pou pwoche. Peze tè a, dlo a oswa syèl la.",
            hintLily="Glise pou gade toupatou. Woule oswa pense pou pwoche. Peze tè a, dlo a, syèl la oswa flè a.",
            hintFloat="Glise pou gade toupatou. Woule oswa pense pou pwoche. Peze tè a, dlo a, syèl la oswa boul vè a.",
            hintBoat="Glise pou gade toupatou. Woule oswa pense pou pwoche. Peze tè a, dlo a, syèl la oswa batò papye a."))


def words(app):
    """the app's breathing words and its place key's, in English, French and Haitian Creole (3.3): {'en': {...}, 'fr': {...}, 'ht': {...}}"""
    en, fr = _LAST[app]
    ht = _LAST_HT[app]
    out = dict(en=dict(breathe=_IN_EN + " " + en, stay=en, breatheNone=_NONE_EN + " " + en),
               fr=dict(breathe=_IN_FR + " " + fr, stay=fr, breatheNone=_NONE_FR + " " + fr),
               ht=dict(breathe=_IN_HT + " " + ht, stay=ht, breatheNone=_NONE_HT + " " + ht))
    for lang in ("en", "fr", "ht"):
        out[lang].update(_KEY[lang])
        out[lang].update(_CTL[lang])
        out[lang].update(_MID[lang])
    return out


# 3.3: the screen's own keys and lines for the apps that speak with Ingenium's words (Ingenium, Phaistos and Clavis), in the three
# languages, as Ingenium's language files say them
_OWN = dict(en=dict(name="Quiet screen", big="Nothing needs doing right now.", back="I am ready to come back",
                    thought="💭 A thought came in", sound="♪ Soft sound"),
            fr=dict(name="Écran calme", big="Rien n’est à faire pour l’instant.", back="Je reviens",
                    thought="💭 Une pensée m’est venue", sound="♪ Son doux"),
            ht=dict(name="Ekran kalm", big="Pa gen anyen pou fè kounye a.", back="Mwen pare pou m retounen",
                    thought="💭 Yon lide vin nan tèt mwen", sound="♪ Son dous"))


def screen_words(app):
    """every word the screen says, in English, French and Haitian Creole, for an app that speaks with Ingenium's words"""
    out = words(app)
    for lang in ("en", "fr", "ht"):
        out[lang].update(_OWN[lang])
    return out

def land(pre):
    """one city's land for the screen: its four pictures as data: addresses, and its measures"""
    def data(suffix, kind):
        return "data:%s;base64,%s" % (kind, base64.b64encode(open(pre + suffix, "rb").read()).decode("ascii"))
    meta = json.load(open(pre + ".json", encoding="utf-8"))
    for k in ("az", "el", "glow", "skyline", "size"):
        if k not in meta:
            raise SystemExit("places: %s.json has no %s" % (pre, k))
    out = dict(land=data("_land.jpg", "image/jpeg"), lights=data("_lights.jpg", "image/jpeg"), mask=data("_mask.png", "image/png"),
               glow=data("_glow.jpg", "image/jpeg"), meta=meta)
    if os.path.exists(pre + "_day_land.jpg"):
        # by day: the city in the sun, the same size and place as the night's land (the night's mask serves)
        dm = json.load(open(pre + "_day.json", encoding="utf-8"))
        if dm.get("size") != meta["size"] or dm.get("el") != meta["el"]:
            raise SystemExit("places: %s by day is not the size or place of its night" % pre)
        out.update(day=data("_day_land.jpg", "image/jpeg"), dayMeta=dict(sun=dm.get("sun")))
    if os.path.exists(pre + "_sway.png"):
        # Quiet Screen 4.4: how much each point bends in the wind (grey, half size), for the trees that move
        out.update(sway=data("_sway.png", "image/png"))
    return out


def ready(land_dir):
    """the cities whose four night pictures and measures are in land_dir (Ingenium 8.35: a city still being rendered waits)"""
    return [p for p in PLACES if all(os.path.exists(os.path.join(land_dir, p["id"] + s)) for s in ("_land.jpg", "_lights.jpg", "_mask.png", "_glow.jpg", ".json"))]


def blocks(prefix, land_dir):
    """every ready city's pictures as blocks of the page, one a city (read only when it is chosen)"""
    out = []
    for p in ready(land_dir):
        js = json.dumps(land(os.path.join(land_dir, p["id"])), separators=(",", ":"))
        if "</" in js:
            raise SystemExit("places: the block of %s would close itself" % p["id"])
        out.append('<script type="application/json" id="%s-place-%s">%s</script>' % (prefix, p["id"], js))
    return "\n".join(out)


def js(prefix, fr_test="fr()", land_dir=None, lang=None):
    """the wiring's part (ES5): PLACES, the blocks read once each, and places() in the app's language. fr_test: the app's own
    way of asking whether it is in French; lang (3.3): instead, the app's own way of asking for its language's code ("en", "fr"
    or "ht"), each city then named and spoken of in that language (in English where a line is missing)."""
    def row(p):
        v = dict(id=p["id"], world=p["world"], en=p["en"], fr=p["fr"], ht=p.get("ht", p["en"]),
                 len=p["len"], lfr=p["lfr"], lht=p.get("lht", p["len"]),
                 dlen=p.get("dlen", p["len"]), dlfr=p.get("dlfr", p["lfr"]), dlht=p.get("dlht", p.get("lht", p.get("dlen", p["len"]))))
        return "{" + ",".join("%s:%s" % (k, json.dumps(v[k], ensure_ascii=False)) for k in
                              ("id", "world", "en", "fr", "ht", "len", "lfr", "lht", "dlen", "dlfr", "dlht")) + "}"
    rows = ",\n    ".join(row(p) for p in (ready(land_dir) if land_dir else PLACES))
    if lang:
        pick = ("  function places() { var c = String(" + lang + " || 'en'); if (c !== 'fr' && c !== 'ht') c = 'en'; "
                "return PLACES.map(function (p) { return { id: p.id, world: p.world, name: p[c] || p.en, "
                "line: p['l' + c] || p.len, dayLine: p['dl' + c] || p.dlen, land: function () { return placeLand(p.id); } }; }); }\n")
    else:
        pick = ("  function places() { var f = " + fr_test + "; return PLACES.map(function (p) { return { id: p.id, world: p.world, name: f ? p.fr : p.en, "
                "line: f ? p.lfr : p.len, dayLine: f ? p.dlfr : p.dlen, land: function () { return placeLand(p.id); } }; }); }\n")
    return ("  /* the cities for the far shore (Quiet Screen 3.1; by day in the sun, 3.2; in Haitian Creole too, 3.3), each read from its own block\n"
            "     only when it is chosen */\n"
            "  var PLACES = [\n    " + rows + "];\n"
            "  var PLACE_LANDS = {};\n"
            "  function placeLand(id) { if (!PLACE_LANDS.hasOwnProperty(id)) { PLACE_LANDS[id] = null; try { var n = document.getElementById('" + prefix +
            "-place-' + id); if (n) PLACE_LANDS[id] = JSON.parse(n.textContent); } catch (e) { PLACE_LANDS[id] = null; } } return PLACE_LANDS[id]; }\n"
            + pick)
