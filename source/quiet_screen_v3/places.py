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

import words_more as _WM   # 8.90: the screen's words in Spanish, Portuguese, Italian, Dutch and German (beside this file)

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
    # is brought there for the view. Its English name is La Citadelle, at her word (18 December 2026: "Instead of calling it
    # "The Citadelle" please call it "La Citadelle" instead please")
    dict(id="citadelle", world="elven", en="La Citadelle", fr="La Citadelle",
         len="Across the water, La Citadelle keeps watch from its mountain.",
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
    # 5.0 (25 December 2026): the four simple scenes the owner chose among the first drawings of the Quiet Screen (a moonlit lake, the moon in
    # mist, dusk, a lantern), on one quiet lake (land: which pictures they stand on, embedded once for all four). scene: what the screen
    # draws for it; glyph: the sign on the place key; bren, brfr, brht: its breathing words (db...: by day, where they differ; None: the
    # screen's own words for still water)
    dict(id="moonlake", world="elven", land="lake", scene="moon", glyph="\U0001f319", en="Moonlit lake", fr="Lac au clair de lune", ht="Lak anba lalin",
         len="A full moon stands over the quiet lake.", lfr="Une pleine lune veille sur le lac tranquille.", lht="Yon plenn lin kanpe sou lak trankil la.",
         dlen="A pale moon lingers over the quiet lake.", dlfr="Une lune pâle s’attarde sur le lac tranquille.", dlht="Yon lalin pal rete sou lak trankil la.",
         bren="Breathe in as its light grows, and out as it dims.", brfr="Inspirez quand sa lumière grandit, expirez quand elle pâlit.",
         brht="Rale souf ou lè limyè li ap grandi, epi lage l lè l ap bese.", dbr=False),
    dict(id="mistlake", world="elven", land="lake", scene="mist", glyph="\U0001f32b\ufe0f", en="Moon in mist", fr="Lune dans la brume", ht="Lalin nan bwouya",
         len="Mist drifts over the hills and across the moon.", lfr="La brume glisse sur les collines et devant la lune.", lht="Bwouya ap glise sou mòn yo epi devan lalin nan.",
         dlen="The morning mist drifts over the hills.", dlfr="La brume du matin glisse sur les collines.", dlht="Bwouya maten an ap glise sou mòn yo.",
         bren="Breathe in as the light grows, and out as it softens.", brfr="Inspirez quand la lumière grandit, expirez quand elle s’adoucit.",
         brht="Rale souf ou lè limyè a ap grandi, epi lage l lè l ap vin pi dou.", dbr=False),
    dict(id="dusklake", world="elven", land="lake", scene="dusk", glyph="\U0001f305", en="Dusk", fr="Crépuscule", ht="Labrin",
         len="The light has set behind the hills.", lfr="La lumière s’est couchée derrière les collines.", lht="Limyè a kouche dèyè mòn yo.",
         bren="Breathe in as its glow rises, and out as it fades.", brfr="Inspirez quand sa lueur monte, expirez quand elle s’efface.",
         brht="Rale souf ou lè limyè li ap monte, epi lage l lè l ap disparèt."),
    dict(id="lanternlake", world="elven", land="lake", scene="lantern", glyph="\U0001f3ee", en="Lantern", fr="Lanterne", ht="Lantèn",
         len="A paper lantern floats near you on the still lake.", lfr="Une lanterne de papier flotte près de vous sur le lac immobile.",
         lht="Yon lantèn an papye ap flote toupre w sou lak trankil la.",
         bren="Breathe in as it grows, and out as it shrinks.", brfr="Inspirez quand elle grandit, expirez quand elle rapetisse.",
         brht="Rale souf ou lè l ap vin pi gwo, epi lage l lè l ap vin pi piti."),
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
                    imagined="Each city is an imagined view, not an exact likeness.", scenes="Quiet scenes",
                    placeS="The quiet scene", placesS="Choose a city or a quiet scene"),
            fr=dict(place="La cité sur l’autre rive", places="Choisir la cité sur l’autre rive",
                    imagined="Chaque cité est une vue imaginée, non une reproduction exacte.", scenes="Scènes calmes",
                    placeS="La scène calme", placesS="Choisir une cité ou une scène calme"),
            ht=dict(place="Vil ki lòt bò dlo a", places="Chwazi vil ki lòt bò dlo a",
                    imagined="Chak vil se yon vizyon nou imajine, li pa yon kopi egzak.", scenes="Sèn kalm",
                    placeS="Sèn kalm lan", placesS="Chwazi yon vil oswa yon sèn kalm"))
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
    en=dict(waterL="Water", thLotus="Pink lotus", thWlBlue="Blue water lily", thWlWhite="White water lily", thHibiscus="Red hibiscus",
            thDahlia="Red dahlia", thMlily="Madonna lily", thMship="Minoan ship", thMoonflower="Moonflower", thCereus="Night-blooming cereus",
            thPomegranate="Pomegranate blossom", thReedboat="Reed boat", thWhiteship="White sailing ship", middle="In the middle", lantern="Lantern", nothing="Nothing", lily="Water lily", float="Glass float",
            boat="Paper boat",
            hintNone="Drag to look around. Scroll or pinch to come closer. Press the land, the water or the sky.",
            hintLily="Drag to look around. Scroll or pinch to come closer. Press the land, the water, the sky or the water lily.",
            hintFloat="Drag to look around. Scroll or pinch to come closer. Press the land, the water, the sky or the glass float.",
            hintBoat="Drag to look around. Scroll or pinch to come closer. Press the land, the water, the sky or the paper boat."),
    fr=dict(waterL="Eau", thLotus="Lotus rose", thWlBlue="Nénuphar bleu", thWlWhite="Nénuphar blanc", thHibiscus="Hibiscus rouge",
            thDahlia="Dahlia rouge", thMlily="Lis de la Madone", thMship="Navire minoen", thMoonflower="Fleur de lune", thCereus="Reine de la nuit",
            thPomegranate="Fleur de grenadier", thReedboat="Barque de roseaux", thWhiteship="Voilier blanc", placeOwn="Celui du lieu",
            hintThing="Faites glisser pour regarder autour. Faites défiler ou pincez pour vous approcher. "
                      "Touchez la terre, l’eau, le ciel ou ce qui flotte.", middle="Au milieu", lantern="Lanterne", nothing="Rien", lily="Nénuphar", float="Flotteur en verre",
            boat="Bateau en papier",
            hintNone="Faites glisser pour regarder autour. Faites défiler ou pincez pour vous approcher. "
                     "Touchez la terre, l’eau ou le ciel.",
            hintLily="Faites glisser pour regarder autour. Faites défiler ou pincez pour vous approcher. "
                     "Touchez la terre, l’eau, le ciel ou le nénuphar.",
            hintFloat="Faites glisser pour regarder autour. Faites défiler ou pincez pour vous approcher. "
                      "Touchez la terre, l’eau, le ciel ou le flotteur en verre.",
            hintBoat="Faites glisser pour regarder autour. Faites défiler ou pincez pour vous approcher. "
                     "Touchez la terre, l’eau, le ciel ou le bateau en papier."),
    ht=dict(waterL="Dlo", thLotus="Lotis woz", thWlBlue="Flè sou dlo ble", thWlWhite="Flè sou dlo blan", thHibiscus="Choublak wouj",
            thDahlia="Dalya wouj", thMlily="Lis blan", thMship="Batò minoyen", thMoonflower="Flè lalin", thCereus="Rèn lannwit",
            thPomegranate="Flè grenad", thReedboat="Kannòt wozo", thWhiteship="Batò blan ak vwal", placeOwn="Pa kote a",
            hintThing="Glise pou gade toupatou. Woule oswa pense pou pwoche. Peze tè a, dlo a, syèl la oswa sa k ap flote a.", middle="Nan mitan", lantern="Lantèn", nothing="Anyen", lily="Flè sou dlo", float="Boul vè",
            boat="Batò papye",
            hintNone="Glise pou gade toupatou. Woule oswa pense pou pwoche. Peze tè a, dlo a oswa syèl la.",
            hintLily="Glise pou gade toupatou. Woule oswa pense pou pwoche. Peze tè a, dlo a, syèl la oswa flè a.",
            hintFloat="Glise pou gade toupatou. Woule oswa pense pou pwoche. Peze tè a, dlo a, syèl la oswa boul vè a.",
            hintBoat="Glise pou gade toupatou. Woule oswa pense pou pwoche. Peze tè a, dlo a, syèl la oswa batò papye a."))

# 4.6 (19 December 2026): a place that can be visited (her words of 18 December 2026: "The Citadelle is too far away and can barely
# be seen even when I zoom in but I want to actually see it and explore it and navigate and interact with it"; on 19 December she
# approved two pictures of La Citadelle, by Day and by Night, and asked for the visit in every app). A key on the screen opens the
# place over the whole screen: a drag looks round, the wheel or a pinch comes closer, a card tells about it. Its words:
_VIS = dict(
    en=dict(visBack="Back to the Quiet screen", visHint="Drag to look around. Scroll or pinch to come closer.",
            visWait="Opening {name}\u2026", visFail="{name} could not open here: "),
    fr=dict(visBack="Retour \u00e0 l\u2019\u00e9cran calme",
            visHint="Faites glisser pour regarder autour. Faites d\u00e9filer ou pincez pour vous approcher.",
            visWait="{name} s\u2019ouvre\u2026", visFail="{name} n\u2019a pas pu s\u2019ouvrir ici\u00a0: "),
    ht=dict(visBack="Retounen nan ekran kalm", visHint="Glise pou gade toupatou. Woule oswa pense pou pwoche.",
            visWait="{name} ap louvri\u2026", visFail="{name} pa t ka louvri isit la: "))
# each place that can be visited: its key, its card (title, the line under it, its paragraphs and a closing note) in English,
# French and Haitian Creole. La Citadelle's card: each sentence checked on 19 December 2026 against the English Wikipedia's
# "Citadelle Laferri\u00e8re" (its place, heights and distances, Christophe's commission, 1805 and 1820, 1811, the French incursion
# that never came, the 20,000 workers and one in ten, the 365 cannons, the largest fortress in Haiti and one of the largest in the
# New World, the burial in an inner courtyard, the earthquakes, the repairs of the 1980s with UNESCO and the World Monuments Fund,
# and the World Heritage listing of 1982 with the Sans-Souci Palace) and "Henri Christophe" (his death on 8 October 1820).
# Britannica's and UNESCO's own pages refused to be read by a program that day.
VISITS = dict(
    citadelle=dict(
        en=dict(key="Visit La Citadelle", about="About La Citadelle", title="La Citadelle",
                sub="Citadelle Laferri\u00e8re, above Milot, in the north of Haiti",
                paras=["La Citadelle stands on the mountain called Bonnet \u00e0 l\u2019\u00c9v\u00eaque, at about 900 metres, some 8 kilometres "
                       "uphill from the town of Milot and 27 kilometres south of the city of Cap-Ha\u00eftien.",
                       "Henri Christophe, a general in the Haitian army and the chief administrator of the country\u2019s northern "
                       "regions, commissioned it in 1805, and it was completed in 1820. In 1811 he declared himself king of Northern Haiti.",
                       "It was built to help the newly independent First Empire of Haiti defend itself against a possible French "
                       "incursion, which never came.",
                       "Up to 20,000 people worked on it, and about one in ten of them are believed to have died.",
                       "The Haitians armed it with 365 cannons of different sizes. It is the largest fortress in Haiti and one of the "
                       "largest in the New World.",
                       "Christophe died in 1820, and loyal followers buried him in one of its inner courtyards.",
                       "It has withstood many earthquakes, and it has been repaired several times, among them in the 1980s with help "
                       "from UNESCO and the World Monuments Fund.",
                       "In 1982 UNESCO named it a World Heritage Site, together with the Sans-Souci Palace."],
                note=["The picture is a view made in 3D on the real ground of its mountain, not a photograph.",
                      "Sources: the English Wikipedia\u2019s articles \u201cCitadelle Laferri\u00e8re\u201d and \u201cHenri Christophe\u201d, "
                      "read on 19 December 2026."]),
        fr=dict(key="Visiter la Citadelle", about="\u00c0 propos de la Citadelle", title="La Citadelle",
                sub="La Citadelle Laferri\u00e8re, au-dessus de Milot, dans le nord d\u2019Ha\u00efti",
                paras=["La Citadelle se dresse sur la montagne appel\u00e9e Bonnet \u00e0 l\u2019\u00c9v\u00eaque, \u00e0 environ 900 m\u00e8tres "
                       "d\u2019altitude, \u00e0 quelque 8 kilom\u00e8tres en mont\u00e9e de la ville de Milot et \u00e0 27 kilom\u00e8tres au sud de "
                       "la ville du Cap-Ha\u00eftien.",
                       "Henri Christophe, g\u00e9n\u00e9ral de l\u2019arm\u00e9e ha\u00eftienne et administrateur en chef des r\u00e9gions du nord "
                       "du pays, en a ordonn\u00e9 la construction en 1805, et elle a \u00e9t\u00e9 achev\u00e9e en 1820. En 1811, il s\u2019est "
                       "proclam\u00e9 roi du nord d\u2019Ha\u00efti.",
                       "Elle a \u00e9t\u00e9 b\u00e2tie pour aider le Premier Empire d\u2019Ha\u00efti, nouvellement ind\u00e9pendant, \u00e0 se "
                       "d\u00e9fendre contre une \u00e9ventuelle incursion fran\u00e7aise, qui n\u2019est jamais venue.",
                       "Jusqu\u2019\u00e0 20\u202f000 personnes y ont travaill\u00e9, et l\u2019on estime qu\u2019environ une sur dix y est morte.",
                       "Les Ha\u00eftiens l\u2019ont arm\u00e9e de 365 canons de tailles diverses. C\u2019est la plus grande forteresse "
                       "d\u2019Ha\u00efti et l\u2019une des plus grandes du Nouveau Monde.",
                       "Christophe est mort en 1820, et des fid\u00e8les l\u2019ont inhum\u00e9 dans l\u2019une de ses cours int\u00e9rieures.",
                       "Elle a r\u00e9sist\u00e9 \u00e0 de nombreux tremblements de terre et a \u00e9t\u00e9 r\u00e9par\u00e9e \u00e0 plusieurs reprises, "
                       "notamment dans les ann\u00e9es 1980, avec l\u2019aide de l\u2019UNESCO et du World Monuments Fund.",
                       "En 1982, l\u2019UNESCO l\u2019a inscrite au patrimoine mondial, avec le palais Sans-Souci."],
                note=["L\u2019image est une vue faite en 3D sur le relief r\u00e9el de sa montagne, et non une photographie.",
                      "Sources\u00a0: les articles \u00ab\u202fCitadelle Laferri\u00e8re\u202f\u00bb et \u00ab\u202fHenri Christophe\u202f\u00bb de "
                      "Wikip\u00e9dia en anglais, lus le 19\u00a0d\u00e9cembre 2026."]),
        ht=dict(key="Vizite Sitad\u00e8l la", about="Kons\u00e8nan Sitad\u00e8l la", title="Sitad\u00e8l la",
                sub="Sitad\u00e8l Lafery\u00e8, anwo Milo, nan n\u00f2 Ayiti",
                paras=["Sitad\u00e8l la kanpe sou m\u00f2n yo rele Bonnet \u00e0 l\u2019\u00c9v\u00eaque la, anviwon 900 m\u00e8t wot\u00e8, apeprè 8 "
                       "kilom\u00e8t pou monte depi vil Milo, ak 27 kilom\u00e8t nan sid vil Okap.",
                       "Henri Christophe, yon jeneral nan lame ayisyen an ki te ch\u00e8f administrasyon rejyon n\u00f2 peyi a, te k\u00f2mande "
                       "konstriksyon li an 1805, e yo te fini li an 1820. An 1811, li te pwoklame t\u00e8t li wa N\u00f2 Ayiti.",
                       "Yo te bati li pou ede Premye Anpi Ayiti a, ki te f\u00e8k endepandan, defann t\u00e8t li kont yon atak frans\u00e8 ki te "
                       "ka rive, men ki pa t janm vini.",
                       "Jiska 20\u202f000 moun te travay sou li, e yo kw\u00e8 apeprè youn sou dis ladan yo te mouri.",
                       "Ayisyen yo te ame li ak 365 kanon tout gwos\u00e8. Se pi gwo f\u00f2 nan Ayiti, e youn nan pi gwo nan Nouvo Mond lan.",
                       "Christophe te mouri an 1820, e moun ki te rete fid\u00e8l av\u00e8k li yo te antere li nan youn nan lakou anndan li yo.",
                       "Li te reziste anpil tranbleman t\u00e8, e yo te repare li plizy\u00e8 fwa, tankou nan ane 1980 yo, av\u00e8k \u00e8d UNESCO ak "
                       "World Monuments Fund.",
                       "An 1982, UNESCO te mete li sou lis Patrimwan Mondyal la, ansanm ak Pal\u00e8 Sans-Souci."],
                note=["Imaj la se yon vi yo f\u00e8 an 3D sou vre t\u00e8 m\u00f2n li an, se pa yon foto.",
                      "Sous: atik \u00ab\u202fCitadelle Laferri\u00e8re\u202f\u00bb ak \u00ab\u202fHenri Christophe\u202f\u00bb nan Wikipedia an angle, "
                      "nou li yo 19 desanm 2026."]),
        w=1650, h=1050),
)


# 4.7: the weather (the panel's Sky part): fair, passing showers, or rain whose strength changes by itself
_WX = dict(
    en=dict(weatherL="Weather", fair="Fair", showers="Showers", rain="Rain"),
    fr=dict(weatherL="Temps", fair="Beau temps", showers="Averses", rain="Pluie"),
    ht=dict(weatherL="Tan", fair="Bèl tan", showers="Ti lapli", rain="Lapli"))


_OBW = dict(
    en=dict(placeOwn="The place's own",
            hintThing="Drag to look around. Scroll or pinch to come closer. Press the land, the water, the sky or what floats on it."),
    fr=dict(placeOwn="Celui du lieu",
            hintThing="Faites glisser pour regarder autour. Faites défiler ou pincez pour vous approcher. "
                      "Touchez la terre, l’eau, le ciel ou ce qui flotte."),
    ht=dict(placeOwn="Pa kote a",
            hintThing="Glise pou gade toupatou. Woule oswa pense pou pwoche. Peze tè a, dlo a, syèl la oswa sa k ap flote a."))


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
        out[lang].update(_WX[lang])
        out[lang].update(_OBW[lang])
        out[lang].update(_VIS[lang])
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
    """every word the screen says, in the eight languages (8.90; until then in English, French and Haitian Creole), for an app that
    speaks with Ingenium's words. A word one of them lacks stops the build: it would be read in English there"""
    out = words(app)
    for lang in ("en", "fr", "ht"):
        out[lang].update(_OWN[lang])
    for lang, w in _WM.words(app).items():
        out[lang] = w
    for lang, w in out.items():
        lost = [k for k in out["en"] if not str(w.get(k) or "").strip()]
        if lost:
            raise SystemExit("places: the Quiet Screen's words in %s lack %s" % (lang, ", ".join(lost)))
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
    if "cuts" in meta:
        # the land's filmed waterfalls, and the land with its water at one moment (blender/land_falls.py set)
        for (k, f, kind) in (("cut", "_falls.webp", "image/webp"), ("still", "_still.jpg", "image/jpeg"), ("dstill", "_day_still.jpg", "image/jpeg")):
            if os.path.exists(pre + f):
                out[k] = data(f, kind)
    return out


def ready(land_dir):
    """the cities whose four night pictures and measures are in land_dir (Ingenium 8.35: a city still being rendered waits)"""
    return [p for p in PLACES if all(os.path.exists(os.path.join(land_dir, p.get("land", p["id"]) + s)) for s in ("_land.jpg", "_lights.jpg", "_mask.png", "_glow.jpg", ".json"))]


def blocks(prefix, land_dir):
    """every ready city's pictures as blocks of the page, one a city (read only when it is chosen)"""
    out, done = [], set()
    for p in ready(land_dir):
        pid = p.get("land", p["id"])                 # (5.0: the four simple scenes stand on one lake, carried once)
        if pid in done:
            continue
        done.add(pid)
        js = json.dumps(land(os.path.join(land_dir, pid)), separators=(",", ":"))
        if "</" in js:
            raise SystemExit("places: the block of %s would close itself" % pid)
        out.append('<script type="application/json" id="%s-place-%s">%s</script>' % (prefix, pid, js))
    return "\n".join(out)


def visit_ready(visit_dir):
    """the places whose visit has its pictures in visit_dir: ID_day.jpg, ID_night.jpg, ID_motion.png and ID.json (4.6)"""
    if not visit_dir:
        return []
    return [i for i in VISITS if all(os.path.exists(os.path.join(visit_dir, i + s)) for s in ("_day.jpg", "_night.jpg", "_motion.png", ".json"))]


def visit_data(visit_dir, pid, pics=None):
    """one visit's pictures, as its block holds them: {w, h, cy, mot, day: {pic}, night: {pic}} (mot: the motion map both share). pics: {"day": (bytes, mime),
    "night": (bytes, mime)} to carry other pictures than the folder's (Phaistos's own, with no purple)"""
    meta = json.load(open(os.path.join(visit_dir, pid + ".json"), encoding="utf-8"))
    def data(b, kind):
        return "data:%s;base64,%s" % (kind, base64.b64encode(b).decode("ascii"))
    out = dict(w=int(meta["w"]), h=int(meta["h"]), cy=float(meta.get("cy", 0.5)),
               mot=data(open(os.path.join(visit_dir, pid + "_motion.png"), "rb").read(), "image/png"))
    for lk in ("day", "night"):
        if pics and lk in pics:
            b, kind = pics[lk]
        else:
            b, kind = open(os.path.join(visit_dir, "%s_%s.jpg" % (pid, lk)), "rb").read(), "image/jpeg"
        out[lk] = dict(pic=data(b, kind))
    from PIL import Image
    import io
    for lk in ("day", "night"):
        im = Image.open(io.BytesIO(base64.b64decode(out[lk]["pic"].split(",", 1)[1])))
        if im.size != (out["w"], out["h"]):
            raise SystemExit("places: the visit of %s: its %s picture is %s, not %dx%d" % (pid, lk, im.size, out["w"], out["h"]))
    return out


def visit_blocks(vprefix, visit_dir, pics=None):
    """every ready visit's pictures as a block of the page, VPREFIX-ID (read only when the visit is opened; Ingenium names its
    block ing-scene-ID, so that its master page carries it beside the page, as it does the street of Babylon)"""
    out = []
    for pid in visit_ready(visit_dir):
        js = json.dumps(visit_data(visit_dir, pid, (pics or {}).get(pid)), separators=(",", ":"))
        if "</" in js:
            raise SystemExit("places: the visit block of %s would close itself" % pid)
        out.append('<script type="application/json" id="%s-%s">%s</script>' % (vprefix, pid, js))
    return "\n".join(out)

def js(prefix, fr_test="fr()", land_dir=None, lang=None, vprefix=None):
    """the wiring's part (ES5): PLACES, the blocks read once each, and places() in the app's language. fr_test: the app's own
    way of asking whether it is in French; lang (3.3): instead, the app's own way of asking for its language's code ("en", "fr",
    "ht" and, since 8.90, "es", "pt", "it", "nl" and "de"), each city then named and spoken of in that language.
    vprefix (4.6): the start of the id of a visit's block (VPREFIX-ID; PREFIX-visit if not given); a place brings its visit only where
    that block is in the page."""
    def row(p):
        v = dict(id=p["id"], world=p["world"], en=p["en"], fr=p["fr"], ht=p.get("ht", p["en"]),
                 len=p["len"], lfr=p["lfr"], lht=p.get("lht", p["len"]),
                 dlen=p.get("dlen", p["len"]), dlfr=p.get("dlfr", p["lfr"]), dlht=p.get("dlht", p.get("lht", p.get("dlen", p["len"]))))
        ks = ["id", "world", "en", "fr", "ht", "len", "lfr", "lht", "dlen", "dlfr", "dlht"]
        for c in (_WM.MORE if lang else ()):
            w = _WM.PLACES[p["id"]][c]
            v[c], v["l" + c], v["dl" + c] = w[0], w[1], w[-1]
            ks += [c, "l" + c, "dl" + c]
        if p.get("scene"):
            # 5.0: a quiet scene: the land it stands on, what the screen draws for it, its sign and its breathing words
            v.update(of=p["land"], scene=p["scene"], glyph=p["glyph"], bren=p["bren"], brfr=p["brfr"], brht=p["brht"], dbr=p.get("dbr", True))
            ks += ["of", "scene", "glyph", "bren", "brfr", "brht", "dbr"]
            for c in (_WM.MORE if lang else ()):
                v["br" + c] = _WM.SCENES[p["id"]][c]
                ks.append("br" + c)
        return "{" + ",".join("%s:%s" % (k, json.dumps(v[k], ensure_ascii=False)) for k in ks) + "}"
    rows = ",\n    ".join(row(p) for p in (ready(land_dir) if land_dir else PLACES))
    if lang:
        pick = ("  function places() { var c = String(" + lang + " || 'en'); if (" + json.dumps(["en", "fr", "ht"] + list(_WM.MORE)) + ".indexOf(c) < 0) c = 'en'; "
                "return PLACES.map(function (p) { return { id: p.id, world: p.world, name: p[c] || p.en, "
                "line: p['l' + c] || p.len, dayLine: p['dl' + c] || p.dlen, land: function () { return placeLand(p.of || p.id); }, "
                "scene: p.scene, glyph: p.glyph, breathe: p['br' + c] || p.bren, dayBreathe: p.dbr === false ? '' : null, "
                "visit: placeVisit(p.id, c) }; }); }\n")
    else:
        pick = ("  function places() { var f = " + fr_test + "; return PLACES.map(function (p) { return { id: p.id, world: p.world, name: f ? p.fr : p.en, "
                "line: f ? p.lfr : p.len, dayLine: f ? p.dlfr : p.dlen, land: function () { return placeLand(p.of || p.id); }, "
                "scene: p.scene, glyph: p.glyph, breathe: f ? p.brfr : p.bren, dayBreathe: p.dbr === false ? '' : null, "
                "visit: placeVisit(p.id, f ? 'fr' : 'en') }; }); }\n")
    return ("  /* the cities for the far shore (Quiet Screen 3.1; by day in the sun, 3.2; in Haitian Creole too, 3.3), each read from its own block\n"
            "     only when it is chosen */\n"
            "  var PLACES = [\n    " + rows + "];\n"
            "  var PLACE_LANDS = {}, PLACE_WAIT = {};\n"
            "  function placeLand(id) { if (!PLACE_LANDS.hasOwnProperty(id)) { PLACE_LANDS[id] = null; try { var n = document.getElementById('" + prefix +
            "-place-' + id); "
            # 5.0: a land kept beside the page (Phaistos keeps its largest so: carried.py) is fetched the first time it is wanted, by the
            # page's own ingFill, which checks it; the screen is told when it is in (the event qsc-land) and reads it again
            "if (n && n.getAttribute('data-defer') && !(n.textContent || '').replace(/\\s+/g, '') && typeof window.ingFill === 'function') { "
            "delete PLACE_LANDS[id]; if (!PLACE_WAIT[id]) { PLACE_WAIT[id] = 1; window.ingFill(n.id).then(function () { delete PLACE_LANDS[id]; "
            "try { window.dispatchEvent(new CustomEvent('qsc-land', { detail: id })); } catch (e) {} }, function () { PLACE_LANDS[id] = null; }); } return null; } "
            "if (n) PLACE_LANDS[id] = JSON.parse(n.textContent); } catch (e) { PLACE_LANDS[id] = null; } } return PLACE_LANDS[id]; }\n"
            + visit_js(vprefix or (prefix + "-visit"), bool(lang)) + pick)


def visit_js(vprefix, more=False):
    """4.6: the visits' words, and each visit's pictures read from its block (a block the page carries beside it is fetched
    first, by the page's own ingFill, which checks it) only when the visit is opened"""
    words = {}
    for pid, v in VISITS.items():
        words[pid] = dict(w=v["w"], h=v["h"])
        for lang in ("en", "fr", "ht"):
            words[pid][lang] = v[lang]
        for lang in (_WM.MORE if more else ()):
            w = _WM.VISITS[pid][lang]
            if len(w["paras"]) != len(v["en"]["paras"]) or len(w["note"]) != len(v["en"]["note"]) or set(w) != set(v["en"]):
                raise SystemExit("places: the card of %s in %s does not say what it says in English" % (pid, lang))
            words[pid][lang] = w
    return ("  /* 4.6: the places that can be visited, and their pictures, read from their own block only when the visit is opened */\n"
            "  var VISITS = " + json.dumps(words, ensure_ascii=False, separators=(",", ":")) + ";\n"
            "  var VISIT_PICS = {};\n"
            "  function visitPics(id) { if (VISIT_PICS[id]) return VISIT_PICS[id]; var bid = '" + vprefix + "-' + id;\n"
            "    var pr = Promise.resolve(typeof window.ingFill === 'function' ? window.ingFill(bid) : null).then(function () {\n"
            "      var n = document.getElementById(bid), t = n ? (n.textContent || '').trim() : ''; if (!t) throw new Error('its pictures are not in this copy');\n"
            "      return JSON.parse(t); });\n"
            "    VISIT_PICS[id] = pr; pr['catch'](function () { if (VISIT_PICS[id] === pr) delete VISIT_PICS[id]; }); return pr; }\n"
            "  function placeVisit(id, c) { var V = VISITS[id]; if (!V || !document.getElementById('" + vprefix + "-' + id)) return null;\n"
            "    var w = V[c] || V.en; return { key: w.key, about: w.about, title: w.title, sub: w.sub, paras: w.paras, note: w.note,\n"
            "      w: V.w, h: V.h, pics: function () { return visitPics(id); } }; }\n")
