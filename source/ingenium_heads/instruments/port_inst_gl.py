"""port_inst.py OUT_DIR : the engine of Phaistos's live instruments (phx_inst3d.js, .css) made Ingenium's own (in preparation, 26 December 2026):
its words, its pages, its materials in Ingenium's violet, lilac, silver and pearl, its sky and lights, every name Ingenium's (IngInst3D,
ihx- classes); Phaistos's twelve instruments taken out and Ingenium's own put in (ing_builders.js)."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
PH = os.path.join(HERE, "..", "vendor") if os.path.isdir(os.path.join(HERE, "..", "vendor")) else os.path.join(HERE, "..", "..", "phaistos_heads", "instruments")   # (27 December 2026: each app stands on its own; Ingenium keeps its own copy in vendor/)
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
s = open(os.path.join(PH, "phx_inst3d.js"), encoding="utf-8").read()
def once(a, b):
    global s
    if s.count(a) != 1: sys.exit("port_inst.py: found %d times: %r" % (s.count(a), a[:90]))
    s = s.replace(a, b)
i = s.index("*/") + 2
s = ("/* INGENIUM \u00b7 THE HEADS' INSTRUMENTS, LIVE (in preparation, 26 December 2026; made by source/ingenium_heads/instruments/port_inst.py from\n"
     "   Phaistos's engine). The owner's words: \"I want you to further improve and refine Ingenium's live 3D instruments so that they are on the\n"
     "   same level and standards as Phaistos\", and \"They need to match Ingenium's theme, design, animation and identity\". */") + s[i:]
once("if (W.PhxInst3D) return;", "if (W.IngInst3D) return;")
a = s.index("  var T = {"); b = s.index("  function lang()")
T = r'''  var T = {
    en: { key: "Choose this header's instrument", title: "The instrument", hint: "Press one to set it here. It is kept on this device.", now: "shown now", close: "Close",
          turret: ["The turret", "Five chambers round Ingenium's star. Drag it round and let it spin; press a chamber."],
          movement: ["The movement", "A gear for each model, turning with the blend. Press a gear."],
          starchart: ["Star chart", "A star wheel turning in its silver ring, the Guide's rooms named round the rim. Press a room's name; drag to turn the sky."],
          globe: ["Celestial globe", "A star globe in its meridian and horizon rings, the rooms named on the horizon. Press a room's name; drag to spin it."],
          watch: ["Watch movement", "A movement seen through its crystal back, the rooms engraved round the rim. Press a room's name, a wheel, or the balance."],
          orrery: ["Orrery", "A planet for each room, round Ingenium's star. Press a planet; drag to set them turning."],
          sextant: ["Sextant", "Its arm points at the room open, with a stud on the arc for each room. Press a stud or drag the arm."],
          book: ["Guidebook", "Its pages turn to the room open. Press the right page for the next room, the left page for the one before."],
          gyro: ["Gyroscope", "A rotor spinning in its rings, with a mark on the outer ring for each room. Press a mark."],
          dial: ["Combination dial", "Each room is a sector under the index. Press a stud, or turn the knob."],
          panel: ["Control panel", "A lamp for each room round the great knob, and switches and dials to play with. Press a lamp."],
          model: "Model", room: "Room", none: "No model chosen yet", pick: "Choose two or more models in step 1", gb: "{n} GB for a model" },
    fr: { key: "Choisir l\u2019instrument de cet en-t\u00eate", title: "L\u2019instrument", hint: "Appuyez sur l\u2019un d\u2019eux pour le mettre ici. Il est gard\u00e9 sur cet appareil.", now: "affich\u00e9", close: "Fermer",
          turret: ["La tourelle", "Cinq chambres autour de l\u2019\u00e9toile d\u2019Ingenium. Faites-la tourner\u00a0; appuyez sur une chambre."],
          movement: ["Le mouvement", "Un engrenage par mod\u00e8le, qui tourne avec le m\u00e9lange. Appuyez sur un engrenage."],
          starchart: ["Carte du ciel", "Une roue d\\u2019\\u00e9toiles tournant dans son anneau d\\u2019argent, les salles du Guide nomm\\u00e9es tout autour. Appuyez sur le nom d\\u2019une salle\\u00a0; faites tourner le ciel."],
          globe: ["Globe c\\u00e9leste", "Un globe d\\u2019\\u00e9toiles dans ses anneaux, les salles nomm\\u00e9es sur l\\u2019horizon. Appuyez sur le nom d\\u2019une salle\\u00a0; faites-le tourner."],
          watch: ["Mouvement de montre", "Un mouvement vu par son fond de cristal, les salles grav\\u00e9es tout autour. Appuyez sur le nom d\\u2019une salle, une roue ou le balancier."],
          orrery: ["Plan\u00e9taire", "Une plan\u00e8te par salle, autour de l\u2019\u00e9toile d\u2019Ingenium. Appuyez sur une plan\u00e8te\u00a0; faites-les tourner."],
          sextant: ["Sextant", "Son bras montre la salle ouverte, avec un plot sur l\u2019arc pour chaque salle. Appuyez sur un plot ou faites glisser le bras."],
          book: ["Livre-guide", "Ses pages tournent vers la salle ouverte. Appuyez sur la page de droite pour la salle suivante, sur celle de gauche pour la pr\u00e9c\u00e9dente."],
          gyro: ["Gyroscope", "Un rotor qui tourne dans ses anneaux, avec une marque sur l\u2019anneau ext\u00e9rieur pour chaque salle. Appuyez sur une marque."],
          dial: ["Cadran \u00e0 combinaison", "Chaque salle est un secteur sous l\u2019index. Appuyez sur un plot ou tournez le bouton."],
          panel: ["Tableau de commande", "Un voyant par salle autour du grand bouton, et des interrupteurs et des cadrans pour jouer. Appuyez sur un voyant."],
          model: "Mod\u00e8le", room: "Salle", none: "Aucun mod\u00e8le choisi", pick: "Choisissez deux mod\u00e8les ou plus \u00e0 l\u2019\u00e9tape 1", gb: "{n} Go par mod\u00e8le" },
    ht: { key: "Chwazi enstriman t\u00e8t paj sa a", title: "Enstriman an", hint: "Peze youn pou mete l isit la. Li rete sou apar\u00e8y sa a.", now: "sa k la kounye a", close: "F\u00e8men",
          turret: ["Touy\u00e8l la", "Senk chanm otou zetwal Ingenium. Fe l vire; peze yon chanm."],
          movement: ["Mouvman an", "Yon angrenaj pou chak mod\u00e8l, ki vire ak melanj lan. Peze yon angrenaj."],
          starchart: ["Kat zetwal", "Yon wou zetwal k ap vire nan bag ajan li, sal Gid la ekri tout otou. Peze non yon sal; rale pou f\\u00e8 syel la vire."],
          globe: ["Gl\\u00f2b syel", "Yon gl\\u00f2b zetwal nan bag li yo, sal yo ekri sou orizon an. Peze non yon sal; rale pou f\\u00e8 l vire."],
          watch: ["Mekanis m\\u00f2nt", "Yon mekanis ou w\\u00e8 atrav\\u00e8 do kristal li, sal yo grave tout otou. Peze non yon sal, yon wou oswa balansye a."],
          orrery: ["Planetary\u00f2m", "Yon plan\u00e8t pou chak sal, otou zetwal Ingenium. Peze yon plan\u00e8t; rale pou f\u00e8 yo vire."],
          sextant: ["Sekstan", "Bra li montre sal ki louvri a, ak yon pwen sou ak la pou chak sal. Peze yon pwen oswa rale bra a."],
          book: ["Liv gid", "Paj li yo vire sou sal ki louvri a. Peze paj adwat la pou sal ki vin apre a, paj agoch la pou sa ki te anvan an."],
          gyro: ["Jiwosk\u00f2p", "Yon wot\u00f2 k ap vire nan bag li yo, ak yon mak sou bag dey\u00f2 a pou chak sal. Peze yon mak."],
          dial: ["Kadran konbinezon", "Chak sal se yon sekt\u00e8 anba end\u00e8ks la. Peze yon pwen, oswa vire bouton an."],
          panel: ["Tablo kontw\u00f2l", "Yon limy\u00e8 pou chak sal otou gwo bouton an, ak ent\u00e8ript\u00e8 ak kadran pou jwe. Peze yon limy\u00e8."],
          model: "Mod\u00e8l", room: "Sal", none: "Pa gen mod\u00e8l ki chwazi", pick: "Chwazi de mod\u00e8l oswa plis nan etap 1", gb: "{n} GB pou yon mod\u00e8l" },
    es: { key: "Elegir el instrumento de esta cabecera", title: "El instrumento", hint: "Pulsa uno para ponerlo aqu\u00ed. Se guarda en este dispositivo.", now: "a la vista", close: "Cerrar",
          turret: ["La torreta", "Cinco c\u00e1maras alrededor de la estrella de Ingenium. Hazla girar; pulsa una c\u00e1mara."],
          movement: ["El mecanismo", "Un engranaje por modelo, que gira con la mezcla. Pulsa un engranaje."],
          starchart: ["Carta celeste", "Una rueda de estrellas que gira en su anillo de plata, con las salas de la Gu\\u00eda nombradas alrededor. Pulsa el nombre de una sala; arrastra para girar el cielo."],
          globe: ["Globo celeste", "Un globo de estrellas en sus anillos, con las salas nombradas en el horizonte. Pulsa el nombre de una sala; arr\\u00e1stralo para girarlo."],
          watch: ["Mecanismo de reloj", "Un mecanismo visto por su fondo de cristal, con las salas grabadas alrededor. Pulsa el nombre de una sala, una rueda o el volante."],
          orrery: ["Planetario", "Un planeta por sala, alrededor de la estrella de Ingenium. Pulsa un planeta; arr\u00e1stralos para que giren."],
          sextant: ["Sextante", "Su brazo se\u00f1ala la sala abierta, con un bot\u00f3n en el arco por cada sala. Pulsa un bot\u00f3n o arrastra el brazo."],
          book: ["Libro gu\u00eda", "Sus p\u00e1ginas pasan a la sala abierta. Pulsa la p\u00e1gina derecha para la sala siguiente, la izquierda para la anterior."],
          gyro: ["Giroscopio", "Un rotor que gira en sus anillos, con una marca en el anillo exterior por cada sala. Pulsa una marca."],
          dial: ["Dial de combinaci\u00f3n", "Cada sala es un sector bajo el \u00edndice. Pulsa un bot\u00f3n o gira la perilla."],
          panel: ["Panel de mandos", "Una luz por sala alrededor de la gran perilla, e interruptores y diales para jugar. Pulsa una luz."],
          model: "Modelo", room: "Sala", none: "A\u00fan no hay modelo elegido", pick: "Elige dos o m\u00e1s modelos en el paso 1", gb: "{n} GB por modelo" },
    pt: { key: "Escolher o instrumento deste cabe\u00e7alho", title: "O instrumento", hint: "Toque em um para coloc\u00e1-lo aqui. Ele fica guardado neste dispositivo.", now: "em exibi\u00e7\u00e3o", close: "Fechar",
          turret: ["A torre", "Cinco c\u00e2maras em torno da estrela do Ingenium. Gire-a; toque em uma c\u00e2mara."],
          movement: ["O mecanismo", "Uma engrenagem para cada modelo, girando com a mistura. Toque em uma engrenagem."],
          starchart: ["Carta celeste", "Uma roda de estrelas girando em seu anel de prata, com as salas do Guia nomeadas ao redor. Toque no nome de uma sala; arraste para girar o c\\u00e9u."],
          globe: ["Globo celeste", "Um globo de estrelas em seus an\\u00e9is, com as salas nomeadas no horizonte. Toque no nome de uma sala; arraste para gir\\u00e1-lo."],
          watch: ["Mecanismo de rel\\u00f3gio", "Um mecanismo visto pelo fundo de cristal, com as salas gravadas ao redor. Toque no nome de uma sala, numa roda ou no balan\\u00e7o."],
          orrery: ["Planet\u00e1rio", "Um planeta para cada sala, em torno da estrela do Ingenium. Toque em um planeta; arraste para faz\u00ea-los girar."],
          sextant: ["Sextante", "Seu bra\u00e7o aponta a sala aberta, com um pino no arco para cada sala. Toque em um pino ou arraste o bra\u00e7o."],
          book: ["Livro-guia", "Suas p\u00e1ginas viram para a sala aberta. Toque na p\u00e1gina da direita para a pr\u00f3xima sala, na da esquerda para a anterior."],
          gyro: ["Girosc\u00f3pio", "Um rotor girando em seus an\u00e9is, com uma marca no anel externo para cada sala. Toque em uma marca."],
          dial: ["Disco de combina\u00e7\u00e3o", "Cada sala \u00e9 um setor sob o \u00edndice. Toque em um pino ou gire o bot\u00e3o."],
          panel: ["Painel de controle", "Uma luz para cada sala em torno do grande bot\u00e3o, e interruptores e mostradores para brincar. Toque em uma luz."],
          model: "Modelo", room: "Sala", none: "Nenhum modelo escolhido ainda", pick: "Escolha dois ou mais modelos na etapa 1", gb: "{n} GB por modelo" },
    it: { key: "Scegli lo strumento di questa intestazione", title: "Lo strumento", hint: "Premine uno per metterlo qui. Resta su questo dispositivo.", now: "in vista", close: "Chiudi",
          turret: ["La torretta", "Cinque camere attorno alla stella di Ingenium. Falla girare; premi una camera."],
          movement: ["Il movimento", "Un ingranaggio per ogni modello, che gira con la miscela. Premi un ingranaggio."],
          starchart: ["Carta celeste", "Una ruota di stelle che gira nel suo anello d\\u2019argento, con le sale della Guida nominate attorno. Premi il nome di una sala; trascina per girare il cielo."],
          globe: ["Globo celeste", "Un globo di stelle nei suoi anelli, con le sale nominate sull\\u2019orizzonte. Premi il nome di una sala; trascinalo per farlo girare."],
          watch: ["Movimento d\\u2019orologio", "Un movimento visto dal fondello di cristallo, con le sale incise attorno. Premi il nome di una sala, una ruota o il bilanciere."],
          orrery: ["Planetario", "Un pianeta per ogni sala, attorno alla stella di Ingenium. Premi un pianeta; trascinali per farli girare."],
          sextant: ["Sestante", "Il suo braccio indica la sala aperta, con un perno sull\u2019arco per ogni sala. Premi un perno o trascina il braccio."],
          book: ["Libro guida", "Le sue pagine girano verso la sala aperta. Premi la pagina destra per la sala seguente, la sinistra per la precedente."],
          gyro: ["Giroscopio", "Un rotore che gira nei suoi anelli, con un segno sull\u2019anello esterno per ogni sala. Premi un segno."],
          dial: ["Quadrante a combinazione", "Ogni sala \u00e8 un settore sotto l\u2019indice. Premi un perno o gira la manopola."],
          panel: ["Pannello di comando", "Una spia per ogni sala attorno alla grande manopola, e interruttori e quadranti con cui giocare. Premi una spia."],
          model: "Modello", room: "Sala", none: "Nessun modello scelto", pick: "Scegli due o pi\u00f9 modelli al passo 1", gb: "{n} GB per un modello" },
    nl: { key: "Kies het instrument van deze kop", title: "Het instrument", hint: "Druk op een om het hier te zetten. Het blijft op dit apparaat bewaard.", now: "nu te zien", close: "Sluiten",
          turret: ["De revolver", "Vijf kamers rond de ster van Ingenium. Laat hem draaien; druk op een kamer."],
          movement: ["Het uurwerk", "Een tandwiel voor elk model, dat met de mix meedraait. Druk op een tandwiel."],
          starchart: ["Sterrenkaart", "Een sterrenschijf die draait in zijn zilveren ring, met de zalen van de Gids rondom genoemd. Druk op de naam van een zaal; sleep om de hemel te draaien."],
          globe: ["Hemelglobe", "Een sterrenglobe in zijn ringen, met de zalen op de horizon genoemd. Druk op de naam van een zaal; sleep om hem te draaien."],
          watch: ["Uurwerk", "Een uurwerk gezien door zijn kristallen achterkant, met de zalen rondom gegraveerd. Druk op de naam van een zaal, een rad of de onrust."],
          orrery: ["Planetarium", "Een planeet voor elke zaal, rond de ster van Ingenium. Druk op een planeet; sleep om ze te laten draaien."],
          sextant: ["Sextant", "De arm wijst de open zaal aan, met een knopje op de boog voor elke zaal. Druk op een knopje of sleep de arm."],
          book: ["Gidsboek", "De bladzijden slaan om naar de open zaal. Druk op de rechterbladzijde voor de volgende zaal, op de linker voor de vorige."],
          gyro: ["Gyroscoop", "Een rotor die draait in zijn ringen, met een merkteken op de buitenste ring voor elke zaal. Druk op een merkteken."],
          dial: ["Cijferslot", "Elke zaal is een vak onder de wijzer. Druk op een knopje of draai aan de knop."],
          panel: ["Bedieningspaneel", "Een lampje voor elke zaal rond de grote knop, en schakelaars en meters om mee te spelen. Druk op een lampje."],
          model: "Model", room: "Zaal", none: "Nog geen model gekozen", pick: "Kies twee of meer modellen in stap 1", gb: "{n} GB voor een model" },
    de: { key: "Das Instrument dieses Kopfes w\u00e4hlen", title: "Das Instrument", hint: "Dr\u00fcck eines, um es hierher zu setzen. Es bleibt auf diesem Ger\u00e4t.", now: "jetzt zu sehen", close: "Schlie\u00dfen",
          turret: ["Der Revolver", "F\u00fcnf Kammern um den Stern von Ingenium. Lass ihn drehen; dr\u00fcck eine Kammer."],
          movement: ["Das Uhrwerk", "Ein Zahnrad f\u00fcr jedes Modell, das sich mit der Mischung dreht. Dr\u00fcck ein Zahnrad."],
          starchart: ["Sternkarte", "Eine Sternscheibe, die sich in ihrem Silberring dreht, die R\\u00e4ume der Anleitung ringsum genannt. Dr\\u00fcck den Namen eines Raums; zieh, um den Himmel zu drehen."],
          globe: ["Himmelsglobus", "Ein Sternglobus in seinen Ringen, die R\\u00e4ume am Horizont genannt. Dr\\u00fcck den Namen eines Raums; zieh, um ihn zu drehen."],
          watch: ["Uhrwerk", "Ein Uhrwerk, durch seinen Kristallboden gesehen, die R\\u00e4ume ringsum graviert. Dr\\u00fcck den Namen eines Raums, ein Rad oder die Unruh."],
          orrery: ["Planetarium", "Ein Planet f\u00fcr jeden Raum, um den Stern von Ingenium. Dr\u00fcck einen Planeten; zieh, damit sie kreisen."],
          sextant: ["Sextant", "Sein Arm zeigt auf den offenen Raum, mit einem Knopf auf dem Bogen f\u00fcr jeden Raum. Dr\u00fcck einen Knopf oder zieh den Arm."],
          book: ["Reisef\u00fchrer", "Seine Seiten bl\u00e4ttern zum offenen Raum. Dr\u00fcck die rechte Seite f\u00fcr den n\u00e4chsten Raum, die linke f\u00fcr den vorigen."],
          gyro: ["Kreisel", "Ein Rotor, der sich in seinen Ringen dreht, mit einer Marke am \u00e4u\u00dferen Ring f\u00fcr jeden Raum. Dr\u00fcck eine Marke."],
          dial: ["Zahlenschloss", "Jeder Raum ist ein Feld unter dem Zeiger. Dr\u00fcck einen Knopf oder dreh am Rad."],
          panel: ["Schaltpult", "Eine Lampe f\u00fcr jeden Raum um den gro\u00dfen Drehknopf, und Schalter und Anzeigen zum Spielen. Dr\u00fcck eine Lampe."],
          model: "Modell", room: "Raum", none: "Noch kein Modell gew\u00e4hlt", pick: "W\u00e4hle in Schritt 1 zwei oder mehr Modelle", gb: "{n} GB f\u00fcr ein Modell" }
  };
'''
s = s[:a] + T + s[b:]
a = s.index("  var PAGES = {"); b = s.index("  var KEEP = ")
s = s[:a] + '''  var PAGES = {
    models: { head: ".tr-head", spot: ".tr-scene", list: ["turret"], kind: "models", grow: 1.0 },
    blend: { head: ".bx-head", spot: ".bx-move", list: ["movement"], kind: "blend", grow: 1.0 },
    guide: { head: ".ihx-plaque.ihx-guide", spot: ".skh-obj", list: ["starchart", "orrery", "book", "globe"], kind: "rooms", grow: 1.0 },
    settings: { head: ".ihx-plaque.ihx-settings", spot: ".skh-obj", list: ["watch", "dial", "gyro", "panel"], kind: "rooms", grow: 1.0 }
  };
''' + s[b:]
once('var KEEP = "phx-instruments";', 'var KEEP = "ing-instruments";')
s = s.replace("state.phxInst", "state.ingInst")
# the materials, in Ingenium's own colours
for a2, b2 in (("color: 0xffb54a, metalness: 1, roughness: r == null ? 0.22 : r, clearcoat: 0.25", "color: 0xc4abf6, metalness: 1, roughness: r == null ? 0.26 : r, clearcoat: 0.3"),
               ("color: 0xf5cf86, metalness: 1, roughness: 0.28", "color: 0xe9e6f3, metalness: 1, roughness: 0.2"),
               ("color: 0xc8793a, metalness: 1, roughness: 0.34", "color: 0x8d6ad8, metalness: 1, roughness: 0.3"),
               ("color: 0x07163f, metalness: 0.1, roughness: 0.18, clearcoat: 1, clearcoatRoughness: 0.08", "color: 0x251350, metalness: 0.15, roughness: 0.16, clearcoat: 1, clearcoatRoughness: 0.06"),
               ("color: 0xeee2c8, metalness: 0, roughness: 0.38, clearcoat: 0.3", "color: 0xf4f0fc, metalness: 0, roughness: 0.32, clearcoat: 0.55")):
    once(a2, b2)
# its sky, for the metal to mirror: lavender and pearl by day, deep violet with lilac light by night
once('if (nt) { gr.addColorStop(0, "#03070f"); gr.addColorStop(0.42, "#0b1a36"); gr.addColorStop(0.5, "#1a2c4e"); gr.addColorStop(0.56, "#0a1428"); gr.addColorStop(1, "#05080f"); }',
     'if (nt) { gr.addColorStop(0, "#0b0a10"); gr.addColorStop(0.44, "#151321"); gr.addColorStop(0.5, "#3c3852"); gr.addColorStop(0.56, "#141220"); gr.addColorStop(1, "#060509"); }')
once('else { gr.addColorStop(0, "#4f86c4"); gr.addColorStop(0.36, "#9cc2e6"); gr.addColorStop(0.5, "#eef3f6"); gr.addColorStop(0.56, "#b9ab90"); gr.addColorStop(1, "#6d6250"); }',
     'else { gr.addColorStop(0, "#fdfcff"); gr.addColorStop(0.42, "#ebe8f4"); gr.addColorStop(0.5, "#cdc8dc"); gr.addColorStop(0.56, "#8e899c"); gr.addColorStop(1, "#38353f"); }')
s = s.replace('lg.addColorStop(0, "rgba(255,196,120,.95)"); lg.addColorStop(1, "rgba(255,160,80,0)");', 'lg.addColorStop(0, "rgba(236,234,255,.55)"); lg.addColorStop(1, "rgba(220,215,255,0)");')
s = s.replace('kg.addColorStop(0, "rgba(255,190,110,.9)"); kg.addColorStop(1, "rgba(255,150,70,0)");', 'kg.addColorStop(0, "rgba(190,150,255,.85)"); kg.addColorStop(1, "rgba(140,90,255,0)");')
once('var lamp = new THREE.PointLight(0xffb36b, 2.4, 0, 2);', 'var lamp = new THREE.PointLight(0xd8ccff, 1.4, 0, 2);')
once('var moon = new THREE.DirectionalLight(0xb8cbff, 0.9);', 'var moon = new THREE.DirectionalLight(0xf2f2ff, 1.5);')
once('L.add(new THREE.HemisphereLight(0x22355c, 0x0a0f1a, 0.35));', 'L.add(new THREE.HemisphereLight(0x3a3650, 0x08070c, 0.45));')
once('var sun = new THREE.DirectionalLight(0xfff4e2, 2.1);', 'var sun = new THREE.DirectionalLight(0xfbf8ff, 2.0);')
once('L.add(new THREE.HemisphereLight(0xdfeaf7, 0x9c8d70, 0.75));', 'L.add(new THREE.HemisphereLight(0xefeaff, 0xb2a6d8, 0.8));')
# Phaistos's twelve out, Ingenium's own in
a = s.index("  MAKE.armillary = function (ctx) {"); b = s.index("  var HEADS = {}, ACTIVE = null")
s = s[:a] + open(os.path.join(HERE, "ing_gl.js"), encoding="utf-8").read() + "\n" + s[b:]
# the engine waits for the models before it mounts them; a head whose model has not come is left as it was
once("function makeAll() { if (!W.THREE) return false; THREE = W.THREE;", "var GLREADY = false;\n  function makeAll() { if (!W.THREE) return false; THREE = W.THREE; if (!GLREADY) { loadModels().then(function () { GLREADY = true; makeAll(); }); return false; }")
once("H.inst = MAKE[id](ctx); H.ctx = ctx; H.scene.add(H.inst.root);", "H.inst = MAKE[id](ctx); if (!H.inst) { H.inst = { root: new THREE.Group(), size: 3, tick: function () { return false; }, parts: function () { return []; } }; } H.ctx = ctx; H.scene.add(H.inst.root);")
once("HEADS[pg] = H; build(H); wire(H); picker(H); seat(H);", "HEADS[pg] = H; build(H); wire(H); if (PAGES[pg].list.length > 1) picker(H); seat(H);")
# the exposure the renders were made at: a little under by Day (nothing washes out), a little over by Night (the metal keeps its light)
once("r.shadowMap.enabled = !!H.inst.shadows || !H.nt; r.render(H.scene, H.cam);", "r.shadowMap.enabled = !!H.inst.shadows || !H.nt; r.toneMappingExposure = H.nt ? 1.3 : 0.92; r.render(H.scene, H.cam);")
s = s.replace("W.PhxInst3D", "W.IngInst3D").replace("__phxI3", "__ingI3").replace('"Phaistos: the instrument', '"Ingenium: the instrument')
s = re.sub(r"(?<![A-Za-z0-9_])phx-", "ihx-", s)
left = [m for m in re.findall(r"Phaistos|PHX_|Phx[A-Z]", re.sub(r"/\*.*?\*/", "", s, flags=re.S))]
if left: sys.exit("port_inst.py: the engine still names Phaistos: %s" % left[:5])
open(os.path.join(out, "ing_inst3d.js"), "w", encoding="utf-8").write(s)
c = open(os.path.join(PH, "phx_inst3d.css"), encoding="utf-8").read()
c = re.sub(r"/\*.*?\*/", "", c, flags=re.S)
COL = {"#e8c479": "#c9b4f0", "#f3dc9c": "#ddd0f6", "#d9b766": "#b49be6", "#c9a456": "#a585dc", "#c99a33": "#8f6ad0", "#b88d3e": "#8a66c8", "#8a6a2a": "#5e3fa0",
       "#6b4f1d": "#47307a", "#6f5216": "#4b3282", "#f6e7bf": "#ece4fb", "#f3dfae": "#e6dcf8", "#fff3d6": "#f7f2ff", "#14233f": "#241a37", "#0d1b33": "#171025",
       "#0b1730": "#120c20", "#16243a": "#1c1233", "#f8fbfe": "#fcfaff", "#f4f8fc": "#f6f2fc", "#eef2f8": "#f3effa"}
for a2, b2 in COL.items(): c = re.sub(re.escape(a2) + r"\b", b2, c, flags=re.I)
c = re.sub(r"(?<![A-Za-z0-9_])phx-", "ihx-", c).replace("#phx-z", "#ihx-z")
open(os.path.join(out, "ing_inst3d.css"), "w", encoding="utf-8").write("/* INGENIUM \u00b7 THE HEADS' INSTRUMENTS (port_inst.py, from Phaistos's engine's sheet, in Ingenium's colours) */\n" + c)
print("port_inst.py: ing_inst3d.js %d bytes, ing_inst3d.css %d bytes" % (len(s), len(c)))
