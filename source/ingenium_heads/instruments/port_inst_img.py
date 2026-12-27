"""port_inst_img.py OUT_DIR : Ingenium's instruments as the owner's approved pictures in layers (27 December 2026).

Made from the engine port_inst_gl.py writes (its words in eight languages, its pages, the picker in the corner's well, the seat on a phone,
the rooms), with the live redraw taken out (the owner's words: "These are not the designs that I approved of. Please stop and put the ones
that I chose and not this mess") and ing_img.js put in its place: the very pictures she approved, cut into layers that turn."""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); out = sys.argv[1]; os.makedirs(out, exist_ok=True)
subprocess.run([sys.executable, os.path.join(HERE, "port_inst_gl.py"), out], check=True, stdout=subprocess.DEVNULL)
p = os.path.join(out, "ing_inst3d.js"); s = open(p, encoding="utf-8").read()
def cut(a, b, new=""):
    global s
    i = s.index(a); j = s.index(b, i); s = s[:i] + new + s[j:]
def once(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
# the light, the materials, the shapes and the models of the redraw: gone
cut("  /* ---------- the light, by Day and by Night", "  var HEADS = {}, ACTIVE = null, RAF = 0, LAST = 0, INTER = 0;", "  function spring(s, goal, dt, k, c) { s.v += (k * (goal - s.x) - c * s.v) * dt; s.x += s.v * dt; return s.x; }\n")
# its camera, scene and drawing: the layered pictures in their place
cut("  function frame(box, inst) {", "  function loop(ts) {", open(os.path.join(HERE, "ing_img.js"), encoding="utf-8").read() + "\n")
i = s.index("  function hitAt(H, e) { var r = H.stage.getBoundingClientRect(); var v = new THREE.Vector2("); j = s.index("return hs[0] || null; }\n", i) + len("return hs[0] || null; }\n"); s = s[:i] + s[j:]
once("var h = hitAt(H, e), o = h ? partOf(H, h.object) : null;", "var h = hitAt(H, e), o = h ? h.part : null;")
once("if (o && H.inst.press) { if (o.userData.pop) o.userData.pop.v += 7; H.inst.press(o, h); }", "if (o && H.inst && H.inst.press) { pop(H, h); H.inst.press(o, h); }")
once("var ps = H.inst && H.inst.parts ? H.inst.parts() : []; if (ps[0] && H.inst.press) H.inst.press(ps[0], null);", "if (H.inst && H.inst.press) { H.sink.v += 6; H.inst.press(\"_key\", null); }")
once("if (!W.THREE) return false; THREE = W.THREE; if (!GLREADY) { loadModels().then(function () { GLREADY = true; makeAll(); }); return false; }", "if (!imgs()) return false;")
# Mentes's and Concordia's new options (27 December 2026: "Crystal minds (Recommended),The bookwheel,The chassis of valves"; "The alembic
# (Recommended),The harmonograph,The tuning forks"), each beside the instrument the page had, chosen in the head's corner key
once('list: ["turret"]', 'list: ["turret", "cloches", "bookwheel", "valves"]')
once('list: ["movement"]', 'list: ["movement", "alembic", "harmonograph", "forks"]')
WORDS = {
 "en": [("cloches", "Crystal minds", "Five violet stones, one for each model kept, each under its own glass bell round a column with Ingenium's star. Press a bell to lift it."),
        ("bookwheel", "The bookwheel", "A reading wheel with five lecterns, an open book for each model kept, kept level as the wheel turns. Press a book, or turn the wheel."),
        ("valves", "The valves", "Five glass valves, one for each model kept, glowing lilac on a silver chassis. Press a valve to light it."),
        ("alembic", "The alembic", "Two flasks, one for each model joined, distilled into one before them. Press a flask, or the still."),
        ("harmonograph", "The harmonograph", "Two pendulums, one for each model joined, drawing one figure together on a pearl card. Press a bob to set it swinging."),
        ("forks", "The tuning forks", "Two silver forks a fifth apart on a sounding box, one for each model joined. Press a fork, or the mallet.")],
 "fr": [("cloches", "Esprits de cristal", "Cinq pierres violettes, une pour chaque mod\u00e8le gard\u00e9, chacune sous sa cloche de verre autour d\u2019une colonne \u00e0 l\u2019\u00e9toile d\u2019Ingenium. Appuyez sur une cloche pour la soulever."),
        ("bookwheel", "La roue \u00e0 livres", "Une roue de lecture \u00e0 cinq pupitres, un livre ouvert pour chaque mod\u00e8le gard\u00e9, toujours \u00e0 plat quand la roue tourne. Appuyez sur un livre, ou faites tourner la roue."),
        ("valves", "Les lampes", "Cinq lampes de verre, une pour chaque mod\u00e8le gard\u00e9, qui luisent lilas sur un ch\u00e2ssis d\u2019argent. Appuyez sur une lampe pour l\u2019allumer."),
        ("alembic", "L\u2019alambic", "Deux fioles, une pour chaque mod\u00e8le r\u00e9uni, distill\u00e9es en une seule devant elles. Appuyez sur une fiole, ou sur l\u2019alambic."),
        ("harmonograph", "L\u2019harmonographe", "Deux pendules, un pour chaque mod\u00e8le r\u00e9uni, qui tracent ensemble une seule figure sur une carte nacr\u00e9e. Appuyez sur un poids pour le lancer."),
        ("forks", "Les diapasons", "Deux diapasons d\u2019argent \u00e0 la quinte sur une caisse de r\u00e9sonance, un pour chaque mod\u00e8le r\u00e9uni. Appuyez sur un diapason, ou sur le maillet.")],
 "ht": [("cloches", "Lespri kristal", "Senk w\u00f2ch vyol\u00e8t, youn pou chak mod\u00e8l ou kenbe, chak anba pw\u00f2p kl\u00f2ch v\u00e8 pa l alantou yon kol\u00f2n ak zetwal Ingenium. Peze yon kl\u00f2ch pou leve l."),
        ("bookwheel", "Wou liv la", "Yon wou lekti ak senk pipit, yon liv louvri pou chak mod\u00e8l ou kenbe, toujou plat pandan wou a ap vire. Peze yon liv, oswa vire wou a."),
        ("valves", "Lanp yo", "Senk lanp v\u00e8, youn pou chak mod\u00e8l ou kenbe, ki klere lila sou yon chasi ajan. Peze yon lanp pou limen l."),
        ("alembic", "Alanbik la", "De flakon, youn pou chak mod\u00e8l ki mete ansanm, distile an youn devan yo. Peze yon flakon, oswa alanbik la."),
        ("harmonograph", "Am\u00f2nograf la", "De pandil, youn pou chak mod\u00e8l ki mete ansanm, ki desinen yon s\u00e8l figi ansanm sou yon kat koul\u00e8 p\u00e8l. Peze yon pwa pou f\u00e8 l balanse."),
        ("forks", "Dyapazon yo", "De dyapazon ajan a yon kent sou yon b\u00f2t rezonans, youn pou chak mod\u00e8l ki mete ansanm. Peze yon dyapazon, oswa may\u00e8t la.")],
 "es": [("cloches", "Mentes de cristal", "Cinco piedras violetas, una por cada modelo guardado, cada una bajo su campana de vidrio alrededor de una columna con la estrella de Ingenium. Pulsa una campana para alzarla."),
        ("bookwheel", "La rueda de libros", "Una rueda de lectura con cinco atriles, un libro abierto por cada modelo guardado, siempre horizontal al girar la rueda. Pulsa un libro, o gira la rueda."),
        ("valves", "Las v\u00e1lvulas", "Cinco v\u00e1lvulas de vidrio, una por cada modelo guardado, que brillan lila sobre un chasis de plata. Pulsa una v\u00e1lvula para encenderla."),
        ("alembic", "El alambique", "Dos matraces, uno por cada modelo unido, destilados en uno solo ante ellos. Pulsa un matraz, o el alambique."),
        ("harmonograph", "El armon\u00f3grafo", "Dos p\u00e9ndulos, uno por cada modelo unido, que dibujan juntos una sola figura sobre una tarjeta nacarada. Pulsa una pesa para hacerla oscilar."),
        ("forks", "Los diapasones", "Dos diapasones de plata a una quinta sobre una caja de resonancia, uno por cada modelo unido. Pulsa un diapas\u00f3n, o el mazo.")],
 "pt": [("cloches", "Mentes de cristal", "Cinco pedras violeta, uma para cada modelo guardado, cada uma sob sua campana de vidro em volta de uma coluna com a estrela do Ingenium. Toque numa campana para ergu\u00ea-la."),
        ("bookwheel", "A roda de livros", "Uma roda de leitura com cinco estantes, um livro aberto para cada modelo guardado, sempre na horizontal quando a roda gira. Toque num livro, ou gire a roda."),
        ("valves", "As v\u00e1lvulas", "Cinco v\u00e1lvulas de vidro, uma para cada modelo guardado, que brilham lil\u00e1s num chassi de prata. Toque numa v\u00e1lvula para acend\u00ea-la."),
        ("alembic", "O alambique", "Dois frascos, um para cada modelo unido, destilados em um s\u00f3 diante deles. Toque num frasco, ou no alambique."),
        ("harmonograph", "O harmon\u00f3grafo", "Dois p\u00eandulos, um para cada modelo unido, que desenham juntos uma s\u00f3 figura num cart\u00e3o perolado. Toque num peso para faz\u00ea-lo balan\u00e7ar."),
        ("forks", "Os diapas\u00f5es", "Dois diapas\u00f5es de prata a uma quinta numa caixa de resson\u00e2ncia, um para cada modelo unido. Toque num diapas\u00e3o, ou no martelo.")],
 "it": [("cloches", "Menti di cristallo", "Cinque pietre viola, una per ogni modello tenuto, ciascuna sotto la sua campana di vetro attorno a una colonna con la stella di Ingenium. Premi una campana per sollevarla."),
        ("bookwheel", "La ruota dei libri", "Una ruota da lettura con cinque leggii, un libro aperto per ogni modello tenuto, sempre in piano mentre la ruota gira. Premi un libro, o gira la ruota."),
        ("valves", "Le valvole", "Cinque valvole di vetro, una per ogni modello tenuto, che brillano lilla su un telaio d\u2019argento. Premi una valvola per accenderla."),
        ("alembic", "L\u2019alambicco", "Due fiasche, una per ogni modello unito, distillate in una sola davanti a loro. Premi una fiasca, o l\u2019alambicco."),
        ("harmonograph", "L\u2019armonografo", "Due pendoli, uno per ogni modello unito, che disegnano insieme una sola figura su un cartoncino perlato. Premi un peso per farlo oscillare."),
        ("forks", "I diapason", "Due diapason d\u2019argento a una quinta su una cassa armonica, uno per ogni modello unito. Premi un diapason, o il martelletto.")],
 "nl": [("cloches", "Kristallen geesten", "Vijf violette stenen, \u00e9\u00e9n voor elk bewaard model, elk onder een eigen glazen stolp rond een zuil met de ster van Ingenium. Druk op een stolp om hem op te tillen."),
        ("bookwheel", "Het boekenrad", "Een leesrad met vijf lessenaars, een open boek voor elk bewaard model, steeds vlak terwijl het rad draait. Druk op een boek, of draai het rad."),
        ("valves", "De buizen", "Vijf glazen buizen, \u00e9\u00e9n voor elk bewaard model, die lila gloeien op een zilveren chassis. Druk op een buis om haar te laten gloeien."),
        ("alembic", "De distilleerkolf", "Twee kolven, \u00e9\u00e9n voor elk samengevoegd model, tot \u00e9\u00e9n gedistilleerd voor hen. Druk op een kolf, of op de ketel."),
        ("harmonograph", "De harmonograaf", "Twee slingers, \u00e9\u00e9n voor elk samengevoegd model, die samen \u00e9\u00e9n figuur tekenen op een parelmoeren kaart. Druk op een gewicht om het te laten slingeren."),
        ("forks", "De stemvorken", "Twee zilveren stemvorken een kwint uit elkaar op een klankkast, \u00e9\u00e9n voor elk samengevoegd model. Druk op een stemvork, of op de hamer.")],
 "de": [("cloches", "Kristallgeister", "F\u00fcnf violette Steine, einer f\u00fcr jedes behaltene Modell, jeder unter seiner eigenen Glasglocke um eine S\u00e4ule mit dem Stern von Ingenium. Dr\u00fcck eine Glocke, um sie zu heben."),
        ("bookwheel", "Das B\u00fccherrad", "Ein Leserad mit f\u00fcnf Pulten, ein offenes Buch f\u00fcr jedes behaltene Modell, stets waagerecht, w\u00e4hrend das Rad sich dreht. Dr\u00fcck ein Buch, oder dreh das Rad."),
        ("valves", "Die R\u00f6hren", "F\u00fcnf Glasr\u00f6hren, eine f\u00fcr jedes behaltene Modell, die auf einem silbernen Chassis lila gl\u00fchen. Dr\u00fcck eine R\u00f6hre, um sie gl\u00fchen zu lassen."),
        ("alembic", "Der Destillierkolben", "Zwei Kolben, einer f\u00fcr jedes vereinte Modell, zu einem destilliert vor ihnen. Dr\u00fcck einen Kolben, oder den Brennhelm."),
        ("harmonograph", "Der Harmonograph", "Zwei Pendel, eines f\u00fcr jedes vereinte Modell, die zusammen eine einzige Figur auf eine perlmuttene Karte zeichnen. Dr\u00fcck ein Gewicht, um es schwingen zu lassen."),
        ("forks", "Die Stimmgabeln", "Zwei silberne Stimmgabeln eine Quinte auseinander auf einem Resonanzkasten, eine f\u00fcr jedes vereinte Modell. Dr\u00fcck eine Gabel, oder den Schl\u00e4gel.")],
}
# Adamas's holders (8.92; the owner's choices of 27 December 2026: "Armillary bowl (Recommended), The low coronet, The halo plinth"), her
# drum kept as the first choice: the holder stands beneath the page's own live diamond (modules/r292.js), laid exactly on its canvas
once('    settings: { head: ".ihx-plaque.ihx-settings", spot: ".skh-obj", list: ["watch", "dial", "gyro", "panel"], kind: "rooms", grow: 1.0 }',
     '    settings: { head: ".ihx-plaque.ihx-settings", spot: ".skh-obj", list: ["watch", "dial", "gyro", "panel"], kind: "rooms", grow: 1.0 },\n'
     '    build: { head: "section.skh", spot: ".skh-obj", list: ["drum", "hcradle", "hcrown", "hhalo"], kind: "holder", grow: 1.0 }')
once('H.base = function () { if (PAGES[pg].kind === "rooms")', 'H.base = function () { if (PAGES[pg].kind === "holder") return ""; if (PAGES[pg].kind === "rooms")')
once('  function seat(H) {\n', '''  function seatHold(H) {   /* (Adamas: the box laid exactly on the scene's canvas, beneath it) */
    var cv = H.head.querySelector(".bd-cv:not(.ov)"); if (!cv || !cv.parentNode) return;
    if (H.box.parentNode !== cv.parentNode || H.box.nextSibling !== cv) cv.parentNode.insertBefore(H.box, cv);
    var bs = H.box.style; bs.left = cv.offsetLeft + "px"; bs.top = cv.offsetTop + "px"; bs.width = cv.offsetWidth + "px"; bs.height = cv.offsetHeight + "px";
    if (!H.cvMo) { H.cvMo = new MutationObserver(function () { H.box.classList.toggle("down", cv.classList.contains("down")); }); H.cvMo.observe(cv, { attributes: true, attributeFilter: ["class"] }); }
    if (H.A && H.fitW && (Math.abs(H.fitW - cv.offsetWidth) > 2 || Math.abs(H.fitH - cv.offsetHeight) > 2)) { fit(H); if (H.ready) mount(H); } wake(H); }
  function seat(H) {
    if (PAGES[H.pg].kind === "holder") { seatHold(H); return; }
''')
once('  W.IngInst3D = { make: makeAll,', '''  /* Adamas: what the scene's canvas hands on of the pointer beneath its stone */
  var HOLDAPI = {
    move: function (e) { var H = HEADS.build; if (!H || !H.A || !H.ready) return null; var r = H.stage.getBoundingClientRect(); if (!r.width) return null;
      H.tilt.gx = ((e.clientX - r.left) / r.width - 0.5) * 2; H.tilt.gy = ((e.clientY - r.top) / r.height - 0.5) * 2; INTER = Date.now(); H.ptr = { clientX: e.clientX, clientY: e.clientY, dirty: true }; wake(H);
      var h = hitAt(H, e); return h ? h.part : null; },
    leave: function () { var H = HEADS.build; if (!H) return; H.tilt.gx = H.tilt.gy = 0; H.ptr = null; H.hov = null; wake(H); },
    press: function (e) { var H = HEADS.build; if (!H || !H.ready || !H.inst) return false; var h = hitAt(H, e), o = h ? h.part : null; if (!o) return false;
      pop(H, h); if (H.inst.press) H.inst.press(o, h); INTER = Date.now(); wake(H); return true; },
    on: function () { var H = HEADS.build; return !!(H && H.A && H.ready); } };
  W.IngInst3D = { hold: HOLDAPI, make: makeAll,''')
WORDS["en"] += [("drum", "The orrery drum", "The silver drum with the compass's orrery open in its seat and Ingenium's engine at its heart. Each part answers a press."),
  ("hcradle", "The armillary bowl", "A horizon ring in silver and violet enamel on four half meridians, over a round base with Ingenium's star engraved at its heart. The diamond floats above it."),
  ("hcrown", "The low coronet", "A band of eight faceted points and cut stones on a turned stem, Ingenium's star engraved in its floor. The diamond floats above it."),
  ("hhalo", "The halo plinth", "A plinth cut in eight facets as a stone is, its top a halo of violet stones round Ingenium's star. Press the halo to turn it.")]
WORDS["fr"] += [("drum", "Le tambour au planétaire", "Le tambour d\u2019argent, le planétaire de la boussole ouvert dans son siège et le moteur d\u2019Ingenium en son cœur. Chaque partie répond à une pression."),
  ("hcradle", "La coupe armillaire", "Un anneau d\u2019horizon en argent et émail violet sur quatre demi-méridiens, au-dessus d\u2019un socle rond où l\u2019étoile d\u2019Ingenium est gravée. Le diamant flotte au-dessus."),
  ("hcrown", "La couronne basse", "Un bandeau de huit pointes à facettes et de pierres taillées sur une tige tournée, l\u2019étoile d\u2019Ingenium gravée en son fond. Le diamant flotte au-dessus."),
  ("hhalo", "Le socle au halo", "Un socle taillé en huit facettes comme une pierre, son sommet un halo de pierres violettes autour de l\u2019étoile d\u2019Ingenium. Appuyez sur le halo pour le faire tourner.")]
WORDS["ht"] += [("drum", "Tanbou planetaryòm nan", "Tanbou ajan an, planetaryòm bousòl la louvri nan syèj li ak motè Ingenium nan kè l. Chak pati reponn yon peze."),
  ("hcradle", "Bòl amilè a", "Yon bag orizon an ajan ak emay vyolèt sou kat demi meridyen, anlè yon baz won ak zetwal Ingenium grave nan kè l. Dyaman an flote anlè l."),
  ("hcrown", "Ti kouwòn ba a", "Yon bann uit pwent ak fasèt ak wòch taye sou yon tij tounen, zetwal Ingenium grave nan fon l. Dyaman an flote anlè l."),
  ("hhalo", "Pyedestal limyè a", "Yon pyedestal taye an uit fasèt tankou yon wòch, tèt li yon wonn wòch vyolèt alantou zetwal Ingenium. Peze wonn nan pou vire l.")]
WORDS["es"] += [("drum", "El tambor del planetario", "El tambor de plata con el planetario de la brújula abierto en su asiento y el motor de Ingenium en su centro. Cada parte responde a una pulsación."),
  ("hcradle", "El cuenco armilar", "Un anillo de horizonte en plata y esmalte violeta sobre cuatro medios meridianos, sobre una base redonda con la estrella de Ingenium grabada en su centro. El diamante flota encima."),
  ("hcrown", "La corona baja", "Una banda de ocho puntas facetadas y piedras talladas sobre un tallo torneado, la estrella de Ingenium grabada en su fondo. El diamante flota encima."),
  ("hhalo", "El pedestal del halo", "Un pedestal tallado en ocho facetas como una piedra, su cima un halo de piedras violetas alrededor de la estrella de Ingenium. Pulsa el halo para girarlo.")]
WORDS["pt"] += [("drum", "O tambor do planetário", "O tambor de prata com o planetário da bússola aberto no seu assento e o motor do Ingenium no centro. Cada parte responde a um toque."),
  ("hcradle", "A taça armilar", "Um anel de horizonte em prata e esmalte violeta sobre quatro meios meridianos, sobre uma base redonda com a estrela do Ingenium gravada no centro. O diamante flutua acima."),
  ("hcrown", "A coroa baixa", "Uma faixa de oito pontas facetadas e pedras lapidadas sobre uma haste torneada, a estrela do Ingenium gravada no fundo. O diamante flutua acima."),
  ("hhalo", "O pedestal do halo", "Um pedestal lapidado em oito facetas como uma pedra, o topo um halo de pedras violeta em volta da estrela do Ingenium. Toque no halo para girá-lo.")]
WORDS["it"] += [("drum", "Il tamburo del planetario", "Il tamburo d\u2019argento con il planetario della bussola aperto nella sua sede e il motore di Ingenium al centro. Ogni parte risponde a una pressione."),
  ("hcradle", "La coppa armillare", "Un anello d\u2019orizzonte in argento e smalto viola su quattro mezzi meridiani, sopra una base rotonda con la stella di Ingenium incisa al centro. Il diamante fluttua sopra."),
  ("hcrown", "La corona bassa", "Una fascia di otto punte sfaccettate e pietre tagliate su uno stelo tornito, la stella di Ingenium incisa sul fondo. Il diamante fluttua sopra."),
  ("hhalo", "Il piedistallo con l\u2019alone", "Un piedistallo tagliato in otto facce come una pietra, la cima un alone di pietre viola attorno alla stella di Ingenium. Premi l\u2019alone per farlo girare.")]
WORDS["nl"] += [("drum", "De trommel met het planetarium", "De zilveren trommel met het planetarium van het kompas open in zijn zitting en de motor van Ingenium in het hart. Elk deel antwoordt op een druk."),
  ("hcradle", "De armillaire schaal", "Een horizonring in zilver en violet email op vier halve meridianen, boven een ronde voet met de ster van Ingenium in het hart gegraveerd. De diamant zweeft erboven."),
  ("hcrown", "De lage kroon", "Een band van acht gefacetteerde punten en geslepen stenen op een gedraaide steel, de ster van Ingenium in de bodem gegraveerd. De diamant zweeft erboven."),
  ("hhalo", "De sokkel met de halo", "Een sokkel in acht facetten geslepen zoals een steen, de top een halo van violette stenen rond de ster van Ingenium. Druk op de halo om hem te draaien.")]
WORDS["de"] += [("drum", "Die Trommel mit dem Planetarium", "Die silberne Trommel mit dem Planetarium des Kompasses offen in ihrem Sitz und dem Motor von Ingenium im Herzen. Jeder Teil antwortet auf einen Druck."),
  ("hcradle", "Die Armillarschale", "Ein Horizontring in Silber und violettem Email auf vier halben Meridianen, über einem runden Sockel mit dem Stern von Ingenium in der Mitte graviert. Der Diamant schwebt darüber."),
  ("hcrown", "Die niedrige Krone", "Ein Reif aus acht facettierten Spitzen und geschliffenen Steinen auf einem gedrechselten Stiel, der Stern von Ingenium in seinen Boden graviert. Der Diamant schwebt darüber."),
  ("hhalo", "Der Sockel mit dem Halo", "Ein Sockel, in acht Facetten geschliffen wie ein Stein, oben ein Halo aus violetten Steinen um den Stern von Ingenium. Drück den Halo, um ihn zu drehen.")]
# Adamas's list is headed with the holder, and its key names it (8.92)
HOLDW = {"en": ("The holder", "Choose the diamond's holder"), "fr": ("Le support", "Choisir le support du diamant"), "ht": ("Sip\\u00f2 a", "Chwazi sip\\u00f2 dyaman an"),
         "es": ("El soporte", "Elegir el soporte del diamante"), "pt": ("O suporte", "Escolher o suporte do diamante"), "it": ("Il sostegno", "Scegli il sostegno del diamante"),
         "nl": ("De houder", "Kies de houder van de diamant"), "de": ("Der Halter", "Den Halter des Diamanten w\\u00e4hlen")}
for c, (ti, ky) in HOLDW.items():
    i = s.index('    %s: { key:' % c); j = s.index('movement: [', i); k = s.index('\n', j)
    s = s[:k] + '\n          holdTitle: "%s", holdKey: "%s",' % (ti, ky) + s[k:]
once('H.panel.appendChild(mk("div", "ihx-ic-title", t("title")));', 'H.panel.appendChild(mk("div", "ihx-ic-title", t(PAGES[H.pg].kind === "holder" ? "holdTitle" : "title")));')
once('H.key.setAttribute("aria-label", t("key")); H.key.title = t("key");', 'var kw = PAGES[H.pg].kind === "holder" ? "holdKey" : "key"; H.key.setAttribute("aria-label", t(kw)); H.key.title = t(kw);')
once('H.panel.__k = key; H.panel.innerHTML = ""; H.panel.setAttribute("aria-label", t("key"));', 'H.panel.__k = key; H.panel.innerHTML = ""; H.panel.setAttribute("aria-label", t(kw));')
for c, items in WORDS.items():
    i = s.index('    %s: { key:' % c); j = s.index('movement: [', i); k = s.index('\n', j)
    s = s[:k] + ''.join('\n          %s: ["%s", "%s"],' % (iid, n, d) for iid, n, d in items) + s[k:]
assert "THREE." not in s.replace("var THREE = null;", ""), [l for l in s.split("\n") if "THREE." in l][:3]
open(p, "w", encoding="utf-8").write(s)
c = os.path.join(out, "ing_inst3d.css"); css = open(c, encoding="utf-8").read()
css += """
/* 27 December 2026: the approved pictures, in layers */
html body .ihx-i3-stage .iil-tilt{position:absolute;inset:0;transform-style:preserve-3d;transform-origin:50% 50%;will-change:transform}
html body .ihx-i3-stage .iil-full,html body .ihx-i3-stage .iil-l,html body .ihx-i3-stage .iil-fx{position:absolute;left:0;top:0;transform-origin:0 0;pointer-events:none;user-select:none;-webkit-user-select:none;-webkit-user-drag:none;max-width:none}
html body .ihx-i3-stage .iil-glow{position:absolute;left:0;top:0;border-radius:50%;pointer-events:none;transform-origin:0 0;mix-blend-mode:screen;background:radial-gradient(circle,rgba(214,196,255,.8),rgba(176,148,255,.3) 42%,rgba(150,120,255,0) 70%)}
html body .ihx-i3-stage .iil-mark{background:radial-gradient(circle,rgba(226,210,255,.75),rgba(180,150,255,.32) 40%,rgba(150,120,255,0) 72%)}
html body .ihx-i3-stage .iil-sheen{position:absolute;inset:0;pointer-events:none;background:linear-gradient(112deg,rgba(255,255,255,0) 38%,rgba(255,255,255,.22) 50%,rgba(255,255,255,0) 62%);background-size:260% 260%;mix-blend-mode:soft-light;opacity:.9}
html body[data-theme=night] .ihx-i3-stage .iil-sheen{mix-blend-mode:screen;opacity:.35}
html body .ihx-i3-stage .iil-planet{z-index:3}
/* Adamas's holders: laid on the scene's canvas, beneath it; the pointer is the canvas's, handed on (modules/r292.js) */
html body .ihx-i3.ihx-i3-build:not(#ihx-z){position:absolute;z-index:auto;pointer-events:none;background:none !important;box-shadow:none !important;border:0 !important;transition:transform .55s cubic-bezier(.25,.8,.3,1)}
html body .ihx-i3.ihx-i3-build:not(#ihx-z) .ihx-i3-stage{position:absolute;inset:0;pointer-events:none !important}
html body .ihx-i3.ihx-i3-build:not(#ihx-z) .ihx-i3-say{display:none !important}
html body .ihx-i3.ihx-i3-build.down:not(#ihx-z){transform:scale(.99)}
html body[data-motion="minimal"] .ihx-i3.ihx-i3-build:not(#ihx-z){transition:none}
/* the holder's round key beside the diamond's own colours key (modules/r314.js), not over it */
html body #page-build section.skh > .ihx-ic-corner:not(#ihx-z){right:62px;top:13px}
"""
open(c, "w", encoding="utf-8").write(css)
print("port_inst_img.py: %s %d bytes, %s %d bytes" % (os.path.basename(p), len(s), os.path.basename(c), len(css)))
