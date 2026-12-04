"""The cities for the Quiet Screen's far shore (version 3.1), shared by every app that carries the screen.

Each city was rendered in 3D in Blender (blender/land_ancient.py and blender/land_city.py) and exported for the screen by
blender/land_export.py: four pictures (PREFIX_land.jpg, _lights.jpg, _mask.png, _glow.jpg) and their measures (PREFIX.json).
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

# id, night, names and the line said about the city (before the breathing words), in English and in French
PLACES = [
    dict(id="alexandria", world="elven", en="Alexandria", fr="Alexandrie",
         len="Across the harbour, the lighthouse of Alexandria keeps watch.",
         lfr="De l’autre côté du port, le phare d’Alexandrie veille."),
    dict(id="thebes", world="elven", en="Thebes", fr="Thèbes",
         len="Across the Nile, Thebes sleeps beneath its cliffs.",
         lfr="De l’autre côté du Nil, Thèbes dort au pied de ses falaises."),
    dict(id="babylon", world="elven", en="Babylon", fr="Babylone",
         len="Across the river, the great tower of Babylon rises over its gardens.",
         lfr="De l’autre côté du fleuve, la grande tour de Babylone domine ses jardins."),
    dict(id="tenochtitlan", world="elven", en="Tenochtitlan", fr="Tenochtitlan",
         len="Across the lake, Tenochtitlan rests between its volcanoes.",
         lfr="De l’autre côté du lac, Tenochtitlan repose entre ses volcans."),
    dict(id="minoan", world="elven", en="A Minoan town", fr="Une ville minoenne",
         len="Across the bay, a Minoan town sleeps below the mountain.",
         lfr="De l’autre côté de la baie, une ville minoenne dort au pied de la montagne."),
    dict(id="angkor", world="elven", en="Angkor", fr="Angkor",
         len="Across the moat, the towers of Angkor stand in the night.",
         lfr="De l’autre côté des douves, les tours d’Angkor se dressent dans la nuit."),
    dict(id="city", world="starlit", en="The starlit city", fr="La cité étoilée",
         len="Across the water, the starlit city keeps its lamps lit.",
         lfr="De l’autre côté de l’eau, la cité étoilée garde ses lampes allumées."),
]
IDS = [p["id"] for p in PLACES]
DEFAULT = dict(carpe="alexandria", forge="babylon", phaistos="minoan", ingenium="city", clavis="city")

# the breathing words: the lantern brightens as she breathes in and dims as she breathes out; then each app's last words
_IN_EN, _IN_FR = "Breathe in as the lantern brightens, and out as it dims.", "Inspirez quand la lanterne s’éclaire, expirez quand elle pâlit."
_LAST = dict(
    carpe=("The day will wait for you.", "La journée vous attendra."),
    forge=("The fire is banked, and your work will keep.", "Le feu couve sous la cendre, et votre ouvrage vous attend."),
    phaistos=("Stay as long as you like.", "Restez aussi longtemps que vous le souhaitez."),
    ingenium=("Stay as long as you like.", "Restez aussi longtemps que vous le souhaitez."),
    clavis=("Stay as long as you like.", "Restez aussi longtemps que vous le souhaitez."),
)
# the place key and its list
_KEY = dict(en=dict(place="The city on the far shore", places="Choose the city on the far shore",
                    imagined="Each city is an imagined view, not an exact likeness."),
            fr=dict(place="La cité sur l’autre rive", places="Choisir la cité sur l’autre rive",
                    imagined="Chaque cité est une vue imaginée, non une reproduction exacte."))


def words(app):
    """the app's breathing words and its place key's, in English and French: {'en': {...}, 'fr': {...}}"""
    en, fr = _LAST[app]
    out = dict(en=dict(breathe=_IN_EN + " " + en, stay=en), fr=dict(breathe=_IN_FR + " " + fr, stay=fr))
    for lang in ("en", "fr"):
        out[lang].update(_KEY[lang])
    return out


def land(pre):
    """one city's land for the screen: its four pictures as data: addresses, and its measures"""
    def data(suffix, kind):
        return "data:%s;base64,%s" % (kind, base64.b64encode(open(pre + suffix, "rb").read()).decode("ascii"))
    meta = json.load(open(pre + ".json", encoding="utf-8"))
    for k in ("az", "el", "glow", "skyline", "size"):
        if k not in meta:
            raise SystemExit("places: %s.json has no %s" % (pre, k))
    return dict(land=data("_land.jpg", "image/jpeg"), lights=data("_lights.jpg", "image/jpeg"), mask=data("_mask.png", "image/png"),
                glow=data("_glow.jpg", "image/jpeg"), meta=meta)


def blocks(prefix, land_dir):
    """every city's pictures as blocks of the page, one a city (read only when it is chosen)"""
    out = []
    for p in PLACES:
        js = json.dumps(land(os.path.join(land_dir, p["id"])), separators=(",", ":"))
        if "</" in js:
            raise SystemExit("places: the block of %s would close itself" % p["id"])
        out.append('<script type="application/json" id="%s-place-%s">%s</script>' % (prefix, p["id"], js))
    return "\n".join(out)


def js(prefix, fr_test="fr()"):
    """the wiring's part (ES5): PLACES, the blocks read once each, and places() in the app's language. fr_test: the app's own
    way of asking whether it is in French."""
    rows = ",\n    ".join("{id:%s,world:%s,en:%s,fr:%s,len:%s,lfr:%s}" % tuple(json.dumps(p[k], ensure_ascii=False) for k in
                                                                        ("id", "world", "en", "fr", "len", "lfr")) for p in PLACES)
    return ("  /* the cities for the far shore (Quiet Screen 3.1), each read from its own block only when it is chosen */\n"
            "  var PLACES = [\n    " + rows + "];\n"
            "  var PLACE_LANDS = {};\n"
            "  function placeLand(id) { if (!PLACE_LANDS.hasOwnProperty(id)) { PLACE_LANDS[id] = null; try { var n = document.getElementById('" + prefix +
            "-place-' + id); if (n) PLACE_LANDS[id] = JSON.parse(n.textContent); } catch (e) { PLACE_LANDS[id] = null; } } return PLACE_LANDS[id]; }\n"
            "  function places() { var f = " + fr_test + "; return PLACES.map(function (p) { return { id: p.id, world: p.world, name: f ? p.fr : p.en, "
            "line: f ? p.lfr : p.len, land: function () { return placeLand(p.id); } }; }); }\n")
