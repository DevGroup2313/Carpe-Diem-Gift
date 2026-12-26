/* PHAISTOS · THE HEADS' INSTRUMENTS, LIVE (3.87, in preparation)
   The owner's words (26 December 2026), of the twelve previews: "I want approve of the previews, I want you to build all of the options for
   every page into the app for me to choose from at my leisure inside of the app whenever it suits me. I want the panel list to be folded into a
   button on the top right corner of the 3D header card in Phaistos the same way that it is done for Adamas' diamon customisation panel in
   [the family's other app]." Before that, of copies first tried here: "you just took [the other app's] designs and added Phaistos' colours to
   them. That was not my requests." So each head carries three instruments of its own, made for Phaistos alone (none of the other app's, and no
   mark of it), drawn live with the page's own three.js:
     Mentes      the cylinder seal, the water clock, the armillary sphere
     Concordia   the Roman balance, the lyre, the bronze bells
     the Guide   the lantern of the Pharos, the library scroll, the Phaistos Disc
     Settings    the Tower of the Winds, the Greek sundial, the balance wheel in a temple case
   One round key, set in the well of the head's top right corner beside the city's own key, unfolds the list of the three; the one chosen is
   kept on this device. Each instrument follows Day and Night, answers a press (and a drag, where a thing is rolled or turned), rests when nothing
   moves, and draws nothing while its page is away. The Guide's and Settings's open their rooms where they stand (the page does not move). */
(function (W) {
  "use strict";
  var D = W.document;
  if (W.PhxInst3D) return;
  var THREE = null;

  /* ---------- words ---------- */
  var T = {
    en: { key: "Choose this header's instrument", title: "The instrument", hint: "Press one to set it here. It is kept on this device.", now: "shown now", close: "Close",
          seal: ["Cylinder seal", "Lapis carved round with figures, rolled out in clay. Drag to roll it; press a figure."],
          waterclock: ["Water clock", "Water runs into a glass and a float climbs its scale. Press it to let the water run."],
          armillary: ["Armillary sphere", "Gold rings round a lapis world, its pole set at Babylon's sky. Press a ring."],
          libra: ["Roman balance", "Each model asked lies in a pan; the beam swings and settles. Press a pan."],
          lyre: ["Lyre", "A string for each model; the chosen ones ring together. Press a string."],
          bells: ["Bronze bells", "A bell for each model; they chime together for the blend. Press a bell."],
          pharos: ["Pharos lantern", "The lighthouse's lens turns about its flame; each panel is a room. Press a panel."],
          scroll: ["Library scroll", "A papyrus written in a column for each room. Drag to roll it; press a column."],
          disc: ["Phaistos Disc", "Stamped in a spiral, with a gold stud for each room. Press a stud."],
          winds: ["Tower of the Winds", "Each face of Athens's tower is a room. Press a face to turn it to you."],
          sundial: ["Greek sundial", "The gnomon's shadow points at the room open. Drag the sun across."],
          balance: ["Balance wheel", "A gold wheel swings in a temple case; its index points at the room. Press a mark."],
          model: "Model", room: "Room", none: "No model chosen yet" },
    fr: { key: "Choisir l\u2019instrument de cet en-t\u00eate", title: "L\u2019instrument", hint: "Appuyez sur l\u2019un d\u2019eux pour le mettre ici. Il est gard\u00e9 sur cet appareil.", now: "affich\u00e9", close: "Fermer",
          seal: ["Sceau-cylindre", "Du lapis grav\u00e9 de figures, d\u00e9roul\u00e9 dans l\u2019argile. Faites-le rouler ; appuyez sur une figure."],
          waterclock: ["Horloge \u00e0 eau", "L\u2019eau coule dans un verre et un flotteur monte sa graduation. Appuyez pour faire couler l\u2019eau."],
          armillary: ["Sph\u00e8re armillaire", "Des anneaux d\u2019or autour d\u2019un monde de lapis, le p\u00f4le au ciel de Babylone. Appuyez sur un anneau."],
          libra: ["Balance romaine", "Chaque mod\u00e8le interrog\u00e9 est dans un plateau ; le fl\u00e9au oscille puis se pose. Appuyez sur un plateau."],
          lyre: ["Lyre", "Une corde par mod\u00e8le ; les choisies sonnent ensemble. Appuyez sur une corde."],
          bells: ["Cloches de bronze", "Une cloche par mod\u00e8le ; elles sonnent ensemble pour le m\u00e9lange. Appuyez sur une cloche."],
          pharos: ["Lanterne du Phare", "La lentille du phare tourne autour de sa flamme ; chaque panneau est une salle. Appuyez sur un panneau."],
          scroll: ["Rouleau de la Biblioth\u00e8que", "Un papyrus \u00e9crit d\u2019une colonne par salle. Faites-le d\u00e9rouler ; appuyez sur une colonne."],
          disc: ["Disque de Phaistos", "Estamp\u00e9 en spirale, avec un clou d\u2019or par salle. Appuyez sur un clou."],
          winds: ["Tour des Vents", "Chaque face de la tour d\u2019Ath\u00e8nes est une salle. Appuyez sur une face pour la tourner vers vous."],
          sundial: ["Cadran solaire grec", "L\u2019ombre du gnomon montre la salle ouverte. Faites glisser le soleil."],
          balance: ["Balancier", "Une roue d\u2019or oscille dans un petit temple ; son index montre la salle. Appuyez sur un rep\u00e8re."],
          model: "Mod\u00e8le", room: "Salle", none: "Aucun mod\u00e8le choisi" },
    ht: { key: "Chwazi enstriman tit sa a", title: "Enstriman an", hint: "Peze youn pou mete l isit la. Li rete sou aparèy sa a.", now: "kounye a", close: "F\u00e8men",
          seal: ["So silend", "Lapis grave ak figi, woule nan ajil. Rale l pou l woule; peze yon figi."],
          waterclock: ["Revèy dlo", "Dlo koule nan yon vè epi yon flot monte echèl li. Peze l pou dlo a koule."],
          armillary: ["Esf\u00e8 amil\u00e8", "Bag l\u00f2 otou yon mond lapis, pol li nan syèl Babil\u00f2n. Peze yon bag."],
          libra: ["Balans women", "Chak mod\u00e8l nan yon plato; travès la balanse epi l poze. Peze yon plato."],
          lyre: ["Lir", "Yon kòd pou chak mod\u00e8l; sa ki chwazi yo sonnen ansanm. Peze yon kòd."],
          bells: ["Klòch bwonz", "Yon klòch pou chak mod\u00e8l; yo sonnen ansanm pou melanj lan. Peze yon klòch."],
          pharos: ["Lantèn Fa a", "Lantiy fa a vire otou flanm li; chak pan se yon sal. Peze yon pan."],
          scroll: ["Woulo bibliyotèk la", "Yon papiris ekri ak yon kolòn pou chak sal. Rale l pou l woule; peze yon kolòn."],
          disc: ["Disk Phaistos", "Make an espiral, ak yon klou l\u00f2 pou chak sal. Peze yon klou."],
          winds: ["Tou Van yo", "Chak f\u00e8s tou Atèn nan se yon sal. Peze yon f\u00e8s pou l vire vin jwenn ou."],
          sundial: ["Kadran solè grèk", "Lonbraj gnomon an montre sal ki louvri a. Rale solèy la."],
          balance: ["Balansye", "Yon wou l\u00f2 balanse nan yon ti tanp; endèks li montre sal la. Peze yon mak."],
          model: "Mod\u00e8l", room: "Sal", none: "Pa gen mod\u00e8l chwazi ank\u00f2" },
    es: { key: "Elegir el instrumento de esta cabecera", title: "El instrumento", hint: "Pulsa uno para ponerlo aqu\u00ed. Se guarda en este dispositivo.", now: "ahora", close: "Cerrar",
          seal: ["Sello cil\u00edndrico", "Lapisl\u00e1zuli tallado con figuras, rodado en arcilla. Arr\u00e1stralo para rodarlo; pulsa una figura."],
          waterclock: ["Reloj de agua", "El agua cae en un vaso y un flotador sube por su escala. P\u00falsalo para que corra el agua."],
          armillary: ["Esfera armilar", "Anillos de oro en torno a un mundo de lapisl\u00e1zuli, con el polo en el cielo de Babilonia. Pulsa un anillo."],
          libra: ["Balanza romana", "Cada modelo consultado est\u00e1 en un platillo; el astil oscila y se asienta. Pulsa un platillo."],
          lyre: ["Lira", "Una cuerda por modelo; las elegidas suenan juntas. Pulsa una cuerda."],
          bells: ["Campanas de bronce", "Una campana por modelo; suenan juntas para la mezcla. Pulsa una campana."],
          pharos: ["Linterna del Faro", "La lente del faro gira en torno a su llama; cada panel es una sala. Pulsa un panel."],
          scroll: ["Rollo de la Biblioteca", "Un papiro escrito con una columna por sala. Arr\u00e1stralo para enrollarlo; pulsa una columna."],
          disc: ["Disco de Festos", "Estampado en espiral, con un clavo de oro por sala. Pulsa un clavo."],
          winds: ["Torre de los Vientos", "Cada cara de la torre de Atenas es una sala. Pulsa una cara para girarla hacia ti."],
          sundial: ["Reloj de sol griego", "La sombra del gnomon se\u00f1ala la sala abierta. Arrastra el sol."],
          balance: ["Volante", "Una rueda de oro oscila en un templete; su \u00edndice se\u00f1ala la sala. Pulsa una marca."],
          model: "Modelo", room: "Sala", none: "A\u00fan no hay modelo elegido" },
    pt: { key: "Escolher o instrumento deste cabe\u00e7alho", title: "O instrumento", hint: "Toque em um para o p\u00f4r aqui. Fica guardado neste dispositivo.", now: "agora", close: "Fechar",
          seal: ["Selo cil\u00edndrico", "L\u00e1pis-laz\u00fali gravado com figuras, rolado em barro. Arraste para rol\u00e1-lo; toque em uma figura."],
          waterclock: ["Rel\u00f3gio de \u00e1gua", "A \u00e1gua corre para um vidro e uma boia sobe a sua escala. Toque para a \u00e1gua correr."],
          armillary: ["Esfera armilar", "An\u00e9is de ouro em torno de um mundo de l\u00e1pis-laz\u00fali, com o polo no c\u00e9u da Babil\u00f4nia. Toque em um anel."],
          libra: ["Balan\u00e7a romana", "Cada modelo consultado est\u00e1 num prato; o travess\u00e3o oscila e assenta. Toque em um prato."],
          lyre: ["Lira", "Uma corda por modelo; as escolhidas soam juntas. Toque em uma corda."],
          bells: ["Sinos de bronze", "Um sino por modelo; tocam juntos para a mistura. Toque em um sino."],
          pharos: ["Lanterna do Farol", "A lente do farol gira em volta da sua chama; cada painel \u00e9 uma sala. Toque em um painel."],
          scroll: ["Rolo da Biblioteca", "Um papiro escrito com uma coluna por sala. Arraste para enrol\u00e1-lo; toque em uma coluna."],
          disc: ["Disco de Festo", "Estampado em espiral, com um cravo de ouro por sala. Toque em um cravo."],
          winds: ["Torre dos Ventos", "Cada face da torre de Atenas \u00e9 uma sala. Toque em uma face para vir\u00e1-la para voc\u00ea."],
          sundial: ["Rel\u00f3gio de sol grego", "A sombra do gn\u00f4mon aponta a sala aberta. Arraste o sol."],
          balance: ["Balan\u00e7o", "Uma roda de ouro oscila num templo; o seu \u00edndice aponta a sala. Toque em uma marca."],
          model: "Modelo", room: "Sala", none: "Ainda nenhum modelo escolhido" },
    it: { key: "Scegli lo strumento di questa intestazione", title: "Lo strumento", hint: "Premi uno per metterlo qui. Resta su questo dispositivo.", now: "ora", close: "Chiudi",
          seal: ["Sigillo cilindrico", "Lapislazzuli inciso di figure, srotolato nell\u2019argilla. Trascinalo per farlo rotolare; premi una figura."],
          waterclock: ["Orologio ad acqua", "L\u2019acqua scende in un vetro e un galleggiante sale la sua scala. Premilo per far scorrere l\u2019acqua."],
          armillary: ["Sfera armillare", "Anelli d\u2019oro attorno a un mondo di lapislazzuli, il polo al cielo di Babilonia. Premi un anello."],
          libra: ["Bilancia romana", "Ogni modello interpellato \u00e8 in un piatto; il giogo oscilla e si posa. Premi un piatto."],
          lyre: ["Lira", "Una corda per modello; quelle scelte suonano insieme. Premi una corda."],
          bells: ["Campane di bronzo", "Una campana per modello; suonano insieme per la fusione. Premi una campana."],
          pharos: ["Lanterna del Faro", "La lente del faro gira attorno alla sua fiamma; ogni pannello \u00e8 una sala. Premi un pannello."],
          scroll: ["Rotolo della Biblioteca", "Un papiro scritto con una colonna per sala. Trascinalo per arrotolarlo; premi una colonna."],
          disc: ["Disco di Festo", "Stampato a spirale, con un chiodo d\u2019oro per sala. Premi un chiodo."],
          winds: ["Torre dei Venti", "Ogni faccia della torre di Atene \u00e8 una sala. Premi una faccia per girarla verso di te."],
          sundial: ["Meridiana greca", "L\u2019ombra dello gnomone indica la sala aperta. Trascina il sole."],
          balance: ["Bilanciere", "Una ruota d\u2019oro oscilla in un tempietto; il suo indice indica la sala. Premi un segno."],
          model: "Modello", room: "Sala", none: "Nessun modello ancora scelto" },
    nl: { key: "Het instrument van deze kop kiezen", title: "Het instrument", hint: "Druk op een ervan om het hier te zetten. Het blijft op dit apparaat.", now: "nu", close: "Sluiten",
          seal: ["Cilinderzegel", "Lapis met figuren, uitgerold in klei. Sleep om te rollen; druk op een figuur."],
          waterclock: ["Waterklok", "Water loopt in een glas en een vlotter klimt langs de schaal. Druk om het water te laten lopen."],
          armillary: ["Armillairsfeer", "Gouden ringen om een wereld van lapis, de pool op de hemel van Babylon. Druk op een ring."],
          libra: ["Romeinse balans", "Elk gevraagd model ligt in een schaal; de juk slingert en komt tot rust. Druk op een schaal."],
          lyre: ["Lier", "Een snaar per model; de gekozen klinken samen. Druk op een snaar."],
          bells: ["Bronzen klokken", "Een klok per model; ze luiden samen voor de mengeling. Druk op een klok."],
          pharos: ["Lantaarn van de Pharos", "De lens van de vuurtoren draait om haar vlam; elk paneel is een zaal. Druk op een paneel."],
          scroll: ["Boekrol van de Bibliotheek", "Een papyrus met een kolom per zaal. Sleep om te rollen; druk op een kolom."],
          disc: ["Schijf van Phaistos", "In een spiraal gestempeld, met een gouden nagel per zaal. Druk op een nagel."],
          winds: ["Toren van de Winden", "Elke zijde van de toren van Athene is een zaal. Druk op een zijde om haar naar je toe te draaien."],
          sundial: ["Griekse zonnewijzer", "De schaduw van de gnomon wijst de open zaal aan. Sleep de zon."],
          balance: ["Onrust", "Een gouden rad slingert in een tempeltje; de wijzer wijst de zaal aan. Druk op een merkteken."],
          model: "Model", room: "Zaal", none: "Nog geen model gekozen" },
    de: { key: "Das Instrument dieses Kopfes w\u00e4hlen", title: "Das Instrument", hint: "Dr\u00fcck eines, um es hier zu zeigen. Es bleibt auf diesem Ger\u00e4t.", now: "jetzt", close: "Schlie\u00dfen",
          seal: ["Rollsiegel", "Lapislazuli mit Figuren, in Ton abgerollt. Zieh es zum Rollen; dr\u00fcck eine Figur."],
          waterclock: ["Wasseruhr", "Wasser l\u00e4uft in ein Glas, und ein Schwimmer steigt an seiner Skala. Dr\u00fcck, damit das Wasser l\u00e4uft."],
          armillary: ["Armillarsph\u00e4re", "Goldene Ringe um eine Welt aus Lapislazuli, der Pol am Himmel Babylons. Dr\u00fcck einen Ring."],
          libra: ["R\u00f6mische Waage", "Jedes befragte Modell liegt in einer Schale; der Balken schwingt und kommt zur Ruhe. Dr\u00fcck eine Schale."],
          lyre: ["Leier", "Eine Saite je Modell; die gew\u00e4hlten klingen zusammen. Dr\u00fcck eine Saite."],
          bells: ["Bronzeglocken", "Eine Glocke je Modell; sie l\u00e4uten zusammen f\u00fcr die Mischung. Dr\u00fcck eine Glocke."],
          pharos: ["Laterne des Pharos", "Die Linse des Leuchtturms dreht sich um ihre Flamme; jedes Feld ist ein Raum. Dr\u00fcck ein Feld."],
          scroll: ["Schriftrolle der Bibliothek", "Ein Papyrus mit einer Spalte je Raum. Zieh zum Rollen; dr\u00fcck eine Spalte."],
          disc: ["Diskos von Phaistos", "Spiralf\u00f6rmig gestempelt, mit einem goldenen Nagel je Raum. Dr\u00fcck einen Nagel."],
          winds: ["Turm der Winde", "Jede Seite des Turms von Athen ist ein Raum. Dr\u00fcck eine Seite, um sie zu dir zu drehen."],
          sundial: ["Griechische Sonnenuhr", "Der Schatten des Gnomons zeigt den offenen Raum. Zieh die Sonne."],
          balance: ["Unruh", "Ein goldenes Rad schwingt in einem Tempelchen; sein Zeiger zeigt den Raum. Dr\u00fcck eine Marke."],
          model: "Modell", room: "Raum", none: "Noch kein Modell gew\u00e4hlt" }
  };
  function lang() { try { return (W.IngLang && W.IngLang.lang && W.IngLang.lang()) || "en"; } catch (e) { return "en"; } }
  function t(k) { var w = T[lang()] || T.en; return w[k] != null ? w[k] : T.en[k]; }
  function mk(tag, c, txt) { var e = D.createElement(tag); if (c) e.className = c; if (txt != null) e.textContent = txt; return e; }
  function night() { return D.body.getAttribute("data-theme") === "night"; }
  function still() { try { if (D.body.getAttribute("data-motion") === "minimal") return true; return !!(W.matchMedia && W.matchMedia("(prefers-reduced-motion: reduce)").matches); } catch (e) { return false; } }
  function resting() { try { return !!(W.IngStill && W.IngStill.on()); } catch (e) { return false; } }
  function snd(role) { try { if (W.IngSound && W.IngSound.play) W.IngSound.play(role || "keys"); } catch (e) {} }

  var PAGES = {
    models: { head: ".tr-head", spot: ".phx-pl-art", list: ["seal", "waterclock", "armillary"], kind: "models", grow: 1.12 },
    blend: { head: ".bx-head", spot: ".phx-pl-art", list: ["libra", "lyre", "bells"], kind: "blend", grow: 1.1 },
    guide: { head: ".phx-plaque", spot: ".phx-pl-art", list: ["pharos", "scroll", "disc"], kind: "rooms", grow: 1.42 },
    settings: { head: ".phx-plaque", spot: ".phx-pl-art", list: ["winds", "sundial", "balance"], kind: "rooms", grow: 1.42 }
  };
  var KEEP = "phx-instruments";
  function chosen(pg) { var c = {}; try { c = JSON.parse(localStorage.getItem(KEEP) || "{}") || {}; } catch (e) {} try { if (W.state && W.state.phxInst) c = Object.assign({}, c, W.state.phxInst); } catch (e) {}
    return PAGES[pg].list.indexOf(c[pg]) >= 0 ? c[pg] : PAGES[pg].list[0]; }
  function choose(pg, id) { var c = {}; try { c = JSON.parse(localStorage.getItem(KEEP) || "{}") || {}; } catch (e) {} c[pg] = id;
    try { localStorage.setItem(KEEP, JSON.stringify(c)); } catch (e) {} try { if (W.state) { W.state.phxInst = Object.assign({}, W.state.phxInst || {}, c); if (typeof W.saveState === "function") W.saveState(); } } catch (e) {} }

  /* ---------- what each instrument shows of the page: the models kept and chosen, the rooms ---------- */
  function models() { var a = null; try { a = W.IngModelsTurret && typeof W.IngModelsTurret.chosen === "function" ? W.IngModelsTurret.chosen() : null; } catch (e) {} return (a || []).map(function (m) { return String(m.name || "Model"); }); }
  function blendParts() { var a = []; try { a = W.IngBlend && typeof W.IngBlend.parts === "function" ? W.IngBlend.parts() : []; } catch (e) {} return (a || []).filter(function (p) { return p && p.ok !== false; }).map(function (p) { return String(p.name || "Model"); }); }
  function tabs(pg) { var bar = D.getElementById("rmBar-" + pg); return bar ? [].slice.call(bar.querySelectorAll(".rm-tabs button")) : []; }
  function roomNames(pg) { return tabs(pg).map(function (b) { return (b.textContent || "").replace(/\s+/g, " ").trim(); }); }
  function roomOpen(pg) { var K = tabs(pg), i; for (i = 0; i < K.length; i++) { var b = K[i]; if (b.getAttribute("aria-selected") === "true" || b.getAttribute("aria-pressed") === "true" || /(^|\s)(on|is-on|active|is-active|sel|is-sel)(\s|$)/.test(b.className)) return i; }
    var P = [].slice.call(D.querySelectorAll("#page-" + pg + " > .rm-panel")); for (i = 0; i < P.length; i++) if (!P[i].hidden && getComputedStyle(P[i]).display !== "none") return i; return 0; }
  function openRoom(pg, i) { var K = tabs(pg); if (!K[i]) return; var y = W.scrollY; K[i].click(); if (W.scrollY !== y) W.scrollTo(W.scrollX, y); }

  /* ---------- the light, by Day and by Night: a room of sky to be mirrored, a sun or the town's lamps and the moon ---------- */
  var R = null, PM = null, ENV = {};
  function renderer() {
    if (R) return R;
    R = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: "low-power", preserveDrawingBuffer: false });
    R.setPixelRatio(Math.min(2, W.devicePixelRatio || 1)); R.outputEncoding = THREE.sRGBEncoding; R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = 1.0;
    R.setClearColor(0x000000, 0); R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap;
    R.domElement.className = "phx-i3-cv"; R.domElement.setAttribute("aria-hidden", "true");
    PM = new THREE.PMREMGenerator(R); return R;
  }
  function envMap(nt) {
    var k = nt ? "n" : "d"; if (ENV[k]) return ENV[k]; renderer();
    var c = D.createElement("canvas"); c.width = 512; c.height = 256; var g = c.getContext("2d"), gr = g.createLinearGradient(0, 0, 0, 256);
    if (nt) { gr.addColorStop(0, "#03070f"); gr.addColorStop(0.42, "#0b1a36"); gr.addColorStop(0.5, "#1a2c4e"); gr.addColorStop(0.56, "#0a1428"); gr.addColorStop(1, "#05080f"); }
    else { gr.addColorStop(0, "#4f86c4"); gr.addColorStop(0.36, "#9cc2e6"); gr.addColorStop(0.5, "#eef3f6"); gr.addColorStop(0.56, "#b9ab90"); gr.addColorStop(1, "#6d6250"); }
    g.fillStyle = gr; g.fillRect(0, 0, 512, 256);
    if (nt) {   /* the town's lamps along the horizon, warm; the moon high, pale */
      for (var i = 0; i < 40; i++) { var x = (i * 97) % 512, y = 124 + (i * 13) % 10, r = 3 + (i % 4); var lg = g.createRadialGradient(x, y, 0, x, y, r * 3); lg.addColorStop(0, "rgba(255,196,120,.95)"); lg.addColorStop(1, "rgba(255,160,80,0)"); g.fillStyle = lg; g.fillRect(x - r * 3, y - r * 3, r * 6, r * 6); }
      var mg = g.createRadialGradient(360, 52, 0, 360, 52, 26); mg.addColorStop(0, "rgba(235,242,255,1)"); mg.addColorStop(1, "rgba(200,215,255,0)"); g.fillStyle = mg; g.fillRect(320, 12, 80, 80);
      var kg = g.createRadialGradient(96, 150, 0, 96, 150, 70); kg.addColorStop(0, "rgba(255,190,110,.9)"); kg.addColorStop(1, "rgba(255,150,70,0)"); g.fillStyle = kg; g.fillRect(20, 80, 160, 140);
    } else {    /* the sun, and a bright window of sky for the metal to mirror */
      var sg = g.createRadialGradient(150, 60, 0, 150, 60, 40); sg.addColorStop(0, "rgba(255,252,240,1)"); sg.addColorStop(1, "rgba(255,245,220,0)"); g.fillStyle = sg; g.fillRect(100, 10, 100, 100);
      g.fillStyle = "rgba(255,255,255,.55)"; g.fillRect(300, 70, 110, 40);
    }
    var tex = new THREE.CanvasTexture(c); tex.mapping = THREE.EquirectangularReflectionMapping; tex.encoding = THREE.sRGBEncoding;
    ENV[k] = PM.fromEquirectangular(tex).texture; tex.dispose(); return ENV[k];
  }
  function lights(scene, nt) {
    var L = new THREE.Group(); L.name = "lights";
    if (nt) {
      var lamp = new THREE.PointLight(0xffb36b, 2.4, 0, 2); lamp.position.set(-3.2, 0.6, 3.6); L.add(lamp);
      var moon = new THREE.DirectionalLight(0xb8cbff, 0.9); moon.position.set(3.4, 4.2, 1.6); L.add(moon);
      L.add(new THREE.HemisphereLight(0x22355c, 0x0a0f1a, 0.35));
    } else {
      var sun = new THREE.DirectionalLight(0xfff4e2, 2.1); sun.position.set(-2.6, 4.0, 3.2); sun.castShadow = true; sun.shadow.mapSize.set(1024, 1024); sun.shadow.radius = 3;
      var sc = sun.shadow.camera; sc.left = sc.bottom = -2.2; sc.right = sc.top = 2.2; sc.near = 0.5; sc.far = 12; L.add(sun); L.userData.sun = sun;
      L.add(new THREE.HemisphereLight(0xdfeaf7, 0x9c8d70, 0.75));
    }
    scene.add(L); return L;
  }

  /* ---------- materials ---------- */
  var TEXC = {};
  function canvasTex(key, w, h, draw, colour) {
    if (TEXC[key]) return TEXC[key];
    var c = D.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h);
    var tx = new THREE.CanvasTexture(c); if (colour) tx.encoding = THREE.sRGBEncoding; tx.anisotropy = 4; tx.wrapS = tx.wrapT = THREE.RepeatWrapping; TEXC[key] = tx; return tx;
  }
  function rnd(seed) { var s = seed || 1; return function () { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; }; }
  function noiseFill(g, w, h, a, b, n, seed, size) { var r = rnd(seed); g.fillStyle = a; g.fillRect(0, 0, w, h); for (var i = 0; i < n; i++) { var x = r() * w, y = r() * h, s = (size || 18) * (0.4 + r()); g.globalAlpha = 0.05 + r() * 0.12; g.fillStyle = r() < 0.5 ? b : a; g.beginPath(); g.ellipse(x, y, s, s * (0.5 + r()), r() * 3, 0, 7); g.fill(); } g.globalAlpha = 1; }
  var M = {
    gold: function (r) { return new THREE.MeshPhysicalMaterial({ color: 0xffb54a, metalness: 1, roughness: r == null ? 0.22 : r, clearcoat: 0.25, clearcoatRoughness: 0.2 }); },
    pale: function () { return new THREE.MeshPhysicalMaterial({ color: 0xf5cf86, metalness: 1, roughness: 0.28 }); },
    bronze: function () { return new THREE.MeshPhysicalMaterial({ color: 0xc8793a, metalness: 1, roughness: 0.34 }); },
    navy: function () { return new THREE.MeshPhysicalMaterial({ color: 0x07163f, metalness: 0.1, roughness: 0.18, clearcoat: 1, clearcoatRoughness: 0.08 }); },
    ivory: function () { return new THREE.MeshPhysicalMaterial({ color: 0xeee2c8, metalness: 0, roughness: 0.38, clearcoat: 0.3 }); },
    glass: function () { return new THREE.MeshPhysicalMaterial({ color: 0xf6f9ff, metalness: 0, roughness: 0.02, transparent: true, opacity: 0.17, envMapIntensity: 1.5, depthWrite: false, side: THREE.DoubleSide, clearcoat: 1, clearcoatRoughness: 0.02 }); },
    water: function () { return new THREE.MeshPhysicalMaterial({ color: 0x4a8ad6, metalness: 0, roughness: 0.03, transparent: true, opacity: 0.46, envMapIntensity: 0.9, depthWrite: false, clearcoat: 1, clearcoatRoughness: 0.03 }); },
    lapis: function () { return new THREE.MeshPhysicalMaterial({ map: canvasTex("lapis", 512, 256, function (g, w, h) { noiseFill(g, w, h, "#0a1f63", "#2a4fa8", 900, 7, 22); var r = rnd(3);
        for (var i = 0; i < 260; i++) { g.fillStyle = "rgba(255,206,110," + (0.5 + r() * 0.5) + ")"; g.fillRect(r() * w, r() * h, 1 + r() * 2, 1 + r() * 2); }
        g.strokeStyle = "rgba(190,200,215,.22)"; g.lineWidth = 1.2; for (i = 0; i < 6; i++) { g.beginPath(); var x = r() * w, y = r() * h; g.moveTo(x, y); for (var j = 0; j < 8; j++) { x += (r() - 0.5) * 40; y += (r() - 0.3) * 18; g.lineTo(x, y); } g.stroke(); } }, true),
        metalness: 0.05, roughness: 0.32, clearcoat: 0.35, clearcoatRoughness: 0.25 }); },
    marble: function () { return new THREE.MeshPhysicalMaterial({ map: canvasTex("marble", 512, 512, function (g, w, h) { noiseFill(g, w, h, "#f2efe8", "#d9d3c7", 600, 11, 30); var r = rnd(5);
        g.strokeStyle = "rgba(150,140,128,.25)"; for (var i = 0; i < 9; i++) { g.lineWidth = 0.6 + r() * 1.4; g.beginPath(); var x = r() * w, y = 0; g.moveTo(x, y); while (y < h) { x += (r() - 0.5) * 30; y += 12 + r() * 20; g.lineTo(x, y); } g.stroke(); } }, true),
        metalness: 0, roughness: 0.34, clearcoat: 0.25, clearcoatRoughness: 0.3 }); },
    clay: function () { return new THREE.MeshPhysicalMaterial({ map: canvasTex("clay", 512, 512, function (g, w, h) { noiseFill(g, w, h, "#7a4024", "#9a5a35", 1400, 13, 14); }, true), metalness: 0, roughness: 0.9 }); },
    wood: function () { return new THREE.MeshPhysicalMaterial({ color: 0x2a140a, metalness: 0, roughness: 0.45, clearcoat: 0.5 }); },
    shell: function () { return new THREE.MeshPhysicalMaterial({ map: canvasTex("shell", 512, 512, function (g, w, h) { noiseFill(g, w, h, "#2a1206", "#8a5418", 700, 17, 34); }, true), metalness: 0, roughness: 0.2, clearcoat: 1, clearcoatRoughness: 0.06 }); },
    hide: function () { return new THREE.MeshPhysicalMaterial({ map: canvasTex("hide", 256, 256, function (g, w, h) { noiseFill(g, w, h, "#b3895a", "#c9a173", 500, 19, 12); }, true), metalness: 0, roughness: 0.62 }); },
    dark: function () { return new THREE.MeshStandardMaterial({ color: 0x080503, roughness: 0.8 }); },
    flame: function (k) { return new THREE.MeshBasicMaterial({ color: new THREE.Color(1.0 * k, 0.72 * k, 0.36 * k) }); }
  };

  /* ---------- shapes (y is up) ---------- */
  function V2(a) { return a.map(function (p) { return new THREE.Vector2(p[0], p[1]); }); }
  function mesh(geo, mat, parent) { var m = new THREE.Mesh(geo, mat); m.castShadow = m.receiveShadow = true; if (parent) parent.add(m); return m; }
  function lathe(prof, segs, mat, parent) { return mesh(new THREE.LatheGeometry(V2(prof), segs || 64), mat, parent); }
  function band(r, w, t, mat, parent) { var e = Math.min(w, t) * 0.22;
    return lathe([[r - w / 2 + e, -t / 2], [r + w / 2 - e, -t / 2], [r + w / 2, -t / 2 + e], [r + w / 2, t / 2 - e], [r + w / 2 - e, t / 2], [r - w / 2 + e, t / 2], [r - w / 2, t / 2 - e], [r - w / 2, -t / 2 + e], [r - w / 2 + e, -t / 2]], 128, mat, parent); }
  function torus(R0, r, mat, parent, seg) { return mesh(new THREE.TorusGeometry(R0, r, 14, seg || 96), mat, parent); }
  function cyl(r, h, mat, parent, seg, r2) { return mesh(new THREE.CylinderGeometry(r2 == null ? r : r2, r, h, seg || 48), mat, parent); }
  function box(w, h, d, mat, parent) { return mesh(new THREE.BoxGeometry(w, h, d), mat, parent); }
  function ball(r, mat, parent, seg) { return mesh(new THREE.SphereGeometry(r, seg || 24, (seg || 24) >> 1), mat, parent); }
  function tube(pts, r, mat, parent, seg) { var c = new THREE.CatmullRomCurve3(pts.map(function (p) { return new THREE.Vector3(p[0], p[1], p[2]); })); return mesh(new THREE.TubeGeometry(c, seg || 48, r, 10, false), mat, parent); }
  function at(o, x, y, z) { o.position.set(x, y, z); return o; }
  function axisTo(o, v) { o.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), v.clone().normalize()); return o; }
  function spring(s, goal, dt, k, c) { s.v += (k * (goal - s.x) - c * s.v) * dt; s.x += s.v * dt; return s.x; }

  /* ================= the instruments ================= */
  var MAKE = {};

  /* Mentes, 3: the armillary sphere */
  MAKE.armillary = function (ctx) {
    var root = new THREE.Group(), g = M.gold(0.2), gp = M.pale(), lp = M.lapis(), LAT = 32.5 * Math.PI / 180;
    var p = new THREE.Vector3(Math.cos(LAT), Math.sin(LAT), 0);
    var mer = band(1.0, 0.085, 0.036, g, root); axisTo(mer, new THREE.Vector3(0, 0, 1));
    var hz = band(1.12, 0.15, 0.03, g, root);
    var inner = new THREE.Group(); root.add(inner); var rings = [];
    function ringOn(r, w, t, ax, off, mat) { var o = band(r, w, t, mat || g, inner); axisTo(o, ax); if (off) o.position.copy(ax.clone().normalize().multiplyScalar(off)); rings.push(o); return o; }
    var eqx = new THREE.Vector3(0, 0, 1), ecl = p.clone().applyAxisAngle(eqx, 23.44 * Math.PI / 180);
    ringOn(0.90, 0.07, 0.028, p); ringOn(0.90, 0.15, 0.024, ecl, 0, gp);
    ringOn(0.84, 0.055, 0.026, eqx); ringOn(0.84, 0.055, 0.026, p.clone().cross(eqx));
    var e = 23.44 * Math.PI / 180;
    ringOn(0.90 * Math.cos(e), 0.04, 0.022, p, 0.90 * Math.sin(e)); ringOn(0.90 * Math.cos(e), 0.04, 0.022, p, -0.90 * Math.sin(e));
    ringOn(0.90 * Math.sin(e), 0.035, 0.02, p, 0.90 * Math.cos(e));
    var globe = ball(0.27, lp, root, 48);
    var ax = cyl(0.013, 2.16, g, root, 12); axisTo(ax, p);
    [1, -1].forEach(function (s) { at(ball(0.034, g, root), p.x * 1.09 * s, p.y * 1.09 * s, 0); });
    [1, -1].forEach(function (s) { tube([[0.10 * s, -1.16, 0], [0.52 * s, -1.10, 0], [0.98 * s, -0.62, 0], [1.13 * s, -0.18, 0], [1.12 * s, -0.02, 0]], 0.03, g, root); });
    lathe([[0, -1.58], [0.08, -1.58], [0.09, -1.50], [0.055, -1.42], [0.11, -1.34], [0.05, -1.26], [0.06, -1.18], [0.12, -1.14], [0, -1.12]], 48, g, root);
    lathe([[0, -1.86], [0.66, -1.86], [0.68, -1.82], [0.62, -1.76], [0.56, -1.70], [0.50, -1.62], [0.20, -1.58], [0, -1.58]], 64, lp, root);
    var spin = { x: 0, v: 0 }, goal = 0, pick = -1;
    var ringSp = rings.map(function () { return { x: 0, v: 0 }; }), gsp = { x: 0, v: 0.6 }, wob = { x: 0, v: 0 };
    rings.forEach(function (o) { o.userData.base = o.quaternion.clone(); });
    return { root: root, size: 3.0,
      tick: function (tt, dt, calm) { if (!calm) goal += dt * 0.12; spring(spin, goal, dt, 8, 5); inner.quaternion.setFromAxisAngle(p, spin.x); var on = Math.abs(spin.v) > 0.002 || !calm;
        rings.forEach(function (o, i) { var s = ringSp[i]; if (Math.abs(s.v) > 1.2) { s.v *= Math.exp(-dt * 0.7); s.x += s.v * dt; } else spring(s, Math.round(s.x / Math.PI) * Math.PI, dt, 10, 2.2);
          var d = new THREE.Vector3(1, 0, 0).applyQuaternion(o.userData.base); o.quaternion.copy(new THREE.Quaternion().setFromAxisAngle(d, s.x).multiply(o.userData.base)); if (Math.abs(s.v) > 0.01) on = true; });
        gsp.v += ((calm ? 0 : 0.6) - gsp.v) * Math.min(1, dt * 0.5); gsp.x += gsp.v * dt; globe.rotation.y = gsp.x; if (Math.abs(gsp.v) > 0.7) on = true;
        spring(wob, 0, dt, 30, 3); root.position.y = wob.x * 0.04; return on || Math.abs(wob.v) > 0.01; },
      parts: function () { return rings.concat([globe, mer, hz]); },
      drag: function (dx) { goal += dx * Math.PI * 1.5; spin.v += dx * 10; },
      hover: function (o) { var i = rings.indexOf(o); if (i >= 0) ringSp[i].v += 0.4; },
      press: function (o) { var i = rings.indexOf(o); snd();
        if (i >= 0) { ringSp[i].v += 9 * (Math.random() < 0.5 ? -1 : 1); var ms = models(); ctx.say(ms.length ? t("model") + ": " + ms[i % ms.length] : t("none")); return; }
        if (o === globe) { gsp.v += 7; return; } wob.v += 4; goal += Math.PI / 3; } };
  };

  /* Mentes, 1: the cylinder seal */
  function frieze(g, w, h, inv) {
    g.fillStyle = inv ? "#fff" : "#000"; g.fillRect(0, 0, w, h); var hi = inv ? "#000" : "#fff";
    g.fillStyle = hi; g.strokeStyle = hi; g.lineCap = "round";
    var S = w / 2048;
    function P(x, y) { return [x * S, y * (h / 768)]; }
    g.globalAlpha = 0.6; g.fillRect(0, 0, w, 46 * h / 768); g.fillRect(0, h - 46 * h / 768, w, 46 * h / 768); g.globalAlpha = 1;
    function ell(x, y, rx, ry) { var a = P(x, y); g.beginPath(); g.ellipse(a[0], a[1], rx * S, ry * h / 768, 0, 0, 7); g.fill(); }
    function poly(pts) { g.beginPath(); pts.forEach(function (q, i) { var a = P(q[0], q[1]); if (i) g.lineTo(a[0], a[1]); else g.moveTo(a[0], a[1]); }); g.closePath(); g.fill(); }
    function line(pts, wd) { g.lineWidth = wd * S; g.beginPath(); pts.forEach(function (q, i) { var a = P(q[0], q[1]); if (i) g.lineTo(a[0], a[1]); else g.moveTo(a[0], a[1]); }); g.stroke(); }
    // a striding lion
    ell(285, 325, 165, 75); ell(350 + 120, 255, 70, 75); for (var k = 0; k < 9; k++) { var a = -1.2 + k * 0.33; ell(450 + 95 * Math.cos(a), 255 + 95 * Math.sin(a), 30, 30); }
    poly([[520, 260], [590, 280], [520, 310]]); [[150, 0], [215, 20], [360, 0], [420, 20]].forEach(function (q) { poly([[q[0], 360], [q[0] + 46, 360], [q[0] + 40 + q[1], 580], [q[0] + 8 + q[1], 580]]); }); line([[120, 310], [50, 210], [25, 230]], 22);
    // a palm
    poly([[802, 680], [838, 680], [830, 260], [810, 260]]); for (k = 0; k < 7; k++) { var b = Math.PI * (0.1 + k * 0.133), ex = 820 + 210 * Math.cos(b + Math.PI), ey = 260 - 150 * Math.sin(b); line([[820, 260], [(820 + ex) / 2, (260 + ey) / 2 - 40], [ex, ey]], 26); }
    // the star and the crescent, a figure with a staff
    for (k = 0; k < 8; k++) { var c = k * Math.PI / 4; poly([[1180, 170], [1180 + 95 * Math.cos(c - 0.12), 170 + 95 * Math.sin(c - 0.12)], [1180 + 125 * Math.cos(c), 170 + 125 * Math.sin(c)], [1180 + 95 * Math.cos(c + 0.12), 170 + 95 * Math.sin(c + 0.12)]]); }
    ell(1180, 170, 38, 38); ell(1400, 160, 70, 70); g.fillStyle = inv ? "#fff" : "#000"; ell(1425, 145, 65, 65); g.fillStyle = hi;
    ell(1300, 345, 45, 45); poly([[1230, 395], [1370, 395], [1420, 690], [1180, 690]]); line([[1395, 330], [1450, 690]], 20);
    // a band of wedge marks (marks only, no writing)
    var r = rnd(7); for (var row = 0; row < 5; row++) { var x = 1560; while (x < 1990) { var wd = [26, 34, 42][Math.floor(r() * 3)], y = 120 + row * 110; poly([[x, y], [x + wd, y + 14], [x, y + 28]]); if (r() < 0.5) line([[x + wd * 0.5, y + 14], [x + wd * 0.5, y + 70]], 9); x += wd + [10, 16, 22][Math.floor(r() * 3)]; } }
    g.globalAlpha = 0.5; [520, 1010, 1540].forEach(function (q) { line([[q, 60], [q, 708]], 6); }); g.globalAlpha = 1;
  }
  MAKE.seal = function (ctx) {
    var root = new THREE.Group(), g = M.gold(0.18);
    var lap = M.lapis(); lap.bumpMap = canvasTex("frieze", 1024, 384, function (c, w, h) { frieze(c, w, h, false); }); lap.bumpScale = 0.03;
    var rollG = new THREE.Group(); root.add(rollG);
    var sealM = mesh(new THREE.CylinderGeometry(0.34, 0.34, 1.12, 160, 1, true), lap, rollG); sealM.rotation.z = Math.PI / 2;
    [1, -1].forEach(function (s) { var cap = lathe([[0, 0], [0.352, 0], [0.362, 0.014], [0.356, 0.038], [0.30, 0.052], [0.11, 0.064], [0, 0.066]], 64, g, rollG); cap.rotation.z = -Math.PI / 2 * s; cap.position.x = 0.558 * s;
      var bg = new THREE.SphereGeometry(0.011, 8, 6), bi = new THREE.InstancedMesh(bg, g, 44), m4 = new THREE.Matrix4();
      for (var k = 0; k < 44; k++) { var a = 2 * Math.PI * k / 44; m4.makeTranslation(0.566 * s, 0.357 * Math.cos(a), 0.357 * Math.sin(a)); bi.setMatrixAt(k, m4); } rollG.add(bi); });
    var pin = cyl(0.028, 1.56, g, root, 16); pin.rotation.z = Math.PI / 2;
    [1, -1].forEach(function (s) { var X = 0.74 * s; tube([[X, -0.36, 0.16], [X, -0.12, 0.12], [X, -0.02, 0.05], [X, 0.05, 0]], 0.022, g, root); tube([[X, -0.36, -0.16], [X, -0.12, -0.12], [X, -0.02, -0.05], [X, 0.05, 0]], 0.022, g, root);
      at(lathe([[0, -0.40], [0.13, -0.40], [0.12, -0.37], [0.06, -0.35], [0, -0.345]], 32, g, root), X, 0, 0); at(ball(0.045, g, root), 0.80 * s, 0, 0); });
    var cl = M.clay(), imp = canvasTex("frieze-in", 1024, 384, function (c, w, h) { frieze(c, w, h, true); }).clone(); imp.needsUpdate = true; imp.wrapS = THREE.RepeatWrapping; imp.repeat.set(1.3, 0.95); imp.offset.set(0, 0.03);
    cl.bumpMap = imp; cl.bumpScale = 0.035;
    var slab = box(2.9, 0.14, 1.1, cl, root); slab.position.set(-0.62, -0.475, 0);
    var roll = { x: 0, v: 0 }, drag = null, figures = 5;
    var caps = rollG.children.filter(function (c) { return c.geometry && c.geometry.type === "LatheGeometry"; }), hop = { x: 0, v: 0 };
    return { root: root, size: 3.0, look: [0.3, 0.55],
      tick: function (tt, dt, calm) { roll.v += ((calm ? 0 : 0.3) - roll.v) * Math.min(1, dt * 0.6); roll.x += roll.v * dt; rollG.rotation.x = roll.x; imp.offset.x = -roll.x * 0.152;
        spring(hop, 0, dt, 60, 7); rollG.position.y = Math.max(0, hop.x) * 0.06; pin.position.y = rollG.position.y; return Math.abs(roll.v) > 0.01 || Math.abs(hop.v) > 0.01 || !calm; },
      parts: function () { return [sealM, slab].concat(caps); },
      drag: function (dx) { roll.v = dx * 60; },
      hover: function (o) { if (o === sealM) roll.v += 0.5; },
      press: function (o, hit) { snd(); if (o === slab) { hop.v += 3; return; } if (caps.indexOf(o) >= 0) { roll.v += 10; return; }
        if (o === sealM && hit && hit.uv) { var u = ((hit.uv.x + roll.x / (2 * Math.PI)) % 1 + 1) % 1, i = Math.min(figures - 1, Math.floor(u * figures)); roll.v += 7; hop.v += 1.2; var ms = models(); ctx.say(ms.length ? t("model") + ": " + ms[i % ms.length] : t("none")); } } };
  };

  /* Mentes, 2: the water clock */
  MAKE.waterclock = function (ctx) {
    var root = new THREE.Group(), g = M.gold(0.2), gp = M.pale(), lp = M.lapis(), gl = M.glass(), wa = M.water();
    var out = [[0.30, 0.0], [0.34, 0.25], [0.42, 0.70], [0.50, 1.15], [0.55, 1.42]];
    lathe([[0, 0]].concat(out).concat(out.slice().reverse().map(function (q) { return [q[0] - 0.022, q[1]]; })).concat([[0.278, 0.022], [0, 0.022]]), 72, gl, root);
    var water = new THREE.Group(); root.add(water);
    var wm = lathe([[0, 0.024], [0.276, 0.024], [0.316, 0.25], [0.396, 0.70], [0.474, 1.15], [0.52, 1.40], [0, 1.40]], 72, wa, water);
    torus(0.552, 0.026, g, root).rotation.x = Math.PI / 2; root.children[root.children.length - 1].position.y = 1.425;
    var bg = new THREE.SphereGeometry(0.012, 8, 6), bi = new THREE.InstancedMesh(bg, g, 48), m4 = new THREE.Matrix4();
    for (var k = 0; k < 48; k++) { var a = 2 * Math.PI * k / 48; m4.makeTranslation(0.575 * Math.cos(a), 1.425, 0.575 * Math.sin(a)); bi.setMatrixAt(k, m4); } root.add(bi);
    for (k = 0; k < 4; k++) { var b = Math.PI / 4 + k * Math.PI / 2, x = 0.66 * Math.cos(b), z = 0.66 * Math.sin(b); at(cyl(0.024, 1.62, g, root, 16), x, 0.71, z); at(ball(0.04, g, root), x, 1.54, z); }
    var cr = torus(0.66, 0.02, g, root); cr.rotation.x = Math.PI / 2; cr.position.y = 1.52;
    at(box(0.05, 1.2, 0.016, gp, root), 0, 0.78, 0.70);
    for (k = 0; k < 13; k++) at(box(k % 6 === 0 ? 0.11 : 0.07, 0.011, 0.016, g, root), 0, 0.22 + k * 1.1 / 12, 0.712);
    var flo = new THREE.Group(); root.add(flo); cyl(0.12, 0.05, g, flo, 32); tube([[0, 0.02, 0.08], [0, 0.03, 0.40], [0, 0.01, 0.69]], 0.009, g, flo); at(lathe([[0, 0], [0.022, 0], [0, 0.05]], 16, g, flo), 0, 0.0, 0.70);
    at(lathe([[0, 1.90], [0.06, 1.90], [0.20, 1.96], [0.26, 2.06], [0.25, 2.07], [0.19, 1.98], [0, 1.93]], 32, g, root), 0.32, 0, 0);
    tube([[0.62, 1.52, 0], [0.62, 1.80, 0], [0.55, 1.92, 0], [0.50, 1.95, 0]], 0.02, g, root);
    var stream = cyl(0.008, 1, wa, root, 8); stream.position.set(0.335, 1.4, 0);
    lathe([[0, -0.26], [0.82, -0.26], [0.84, -0.22], [0.80, -0.12], [0.72, -0.04], [0.70, 0], [0, 0]], 64, lp, root);
    lathe([[0, -0.42], [0.96, -0.42], [0.98, -0.38], [0.90, -0.30], [0.84, -0.26], [0, -0.26]], 64, g, root);
    var lvl = { x: 0.6, v: 0 }, goal = 0.6, run = 0;
    function level() { var n = models().length; return 0.35 + 0.12 * Math.min(5, n); }
    var vessel = root.children[0], cup = root.children.filter(function (c) { return c.position && Math.abs(c.position.x - 0.32) < 1e-6; })[0], slosh = { x: 0, v: 0 }, bob = { x: 0, v: 0 }, floatMesh = flo.children[0];
    return { root: root, size: 3.0,
      tick: function (tt, dt, calm) { goal = run > 0 ? Math.min(0.96, goal + dt * 0.08) : level(); run = Math.max(0, run - dt); spring(lvl, goal, dt, 6, 4); spring(slosh, 0, dt, 26, 2.2); spring(bob, 0, dt, 40, 3.5);
        var y = 0.024 + lvl.x * 1.36; water.scale.y = Math.max(0.02, (y - 0.024) / 1.376); water.rotation.z = slosh.x * 0.05; water.rotation.x = slosh.x * 0.03;
        flo.position.y = y + 0.01 + bob.x * 0.05 + (calm ? 0 : 0.006 * Math.sin(tt * 2.1)); flo.rotation.z = slosh.x * 0.08;
        var top = 1.89, h = top - y; stream.scale.y = Math.max(0.01, h); stream.position.y = y + h / 2; stream.visible = !calm || run > 0; stream.scale.x = stream.scale.z = run > 0 ? 1.8 : 1;
        return run > 0 || Math.abs(lvl.v) > 0.001 || Math.abs(slosh.v) > 0.01 || Math.abs(bob.v) > 0.01 || !calm; },
      parts: function () { return [vessel, wm, floatMesh, cup].filter(Boolean); },
      hover: function (o) { if (o === wm || o === vessel) slosh.v += 0.3; if (o === floatMesh) bob.v += 0.3; },
      press: function (o) { snd(); if (o === floatMesh) { bob.v += 2.5; return; } if (o === cup) { run = 3.5; return; } slosh.v += (Math.random() < 0.5 ? -1 : 1) * 4; run = Math.max(run, 1.5); var ms = models(); ctx.say(ms.length ? t("model") + ": " + ms[0] : t("none")); } };
  };

  /* Concordia, 1: the Roman balance */
  MAKE.libra = function (ctx) {
    var root = new THREE.Group(), g = M.gold(0.18), gp = M.pale(), mb = M.marble(), ne = M.navy();
    lathe([[0, -1.60], [0.62, -1.60], [0.62, -1.52], [0.52, -1.50], [0.52, -1.42], [0.40, -1.40], [0.36, -1.32], [0, -1.32]], 64, mb, root);
    at(cyl(0.20, 1.92, mb, root, 40), 0, -0.36, 0);
    var groove = new THREE.MeshStandardMaterial({ color: 0x8c8679, roughness: 0.6 }), gg = new THREE.CylinderGeometry(0.022, 0.022, 1.8, 8), gi = new THREE.InstancedMesh(gg, groove, 20), m4 = new THREE.Matrix4();
    for (var k = 0; k < 20; k++) { var a = 2 * Math.PI * k / 20; m4.makeTranslation(0.196 * Math.cos(a), -0.36, 0.196 * Math.sin(a)); gi.setMatrixAt(k, m4); } root.add(gi);
    lathe([[0, 0.58], [0.22, 0.58], [0.30, 0.64], [0.34, 0.70], [0.30, 0.74], [0.24, 0.76], [0, 0.76]], 48, g, root);
    lathe([[0, 0.76], [0.07, 0.76], [0.05, 0.84], [0.05, 0.96], [0.08, 1.0], [0, 1.0]], 32, g, root);
    var piv = new THREE.Group(); piv.position.y = 1.02; root.add(piv);
    var beam = lathe([[0, -1.30], [0.035, -1.30], [0.05, -1.24], [0.04, -1.0], [0.05, -0.20], [0.07, 0], [0.05, 0.20], [0.04, 1.0], [0.05, 1.24], [0.035, 1.30], [0, 1.30]], 32, g, piv); beam.rotation.z = Math.PI / 2;
    [1, -1].forEach(function (s) { at(ball(0.07, g, piv), 1.30 * s, 0, 0); }); ball(0.09, g, piv);
    lathe([[0, 0], [0.03, 0], [0.012, 0.42], [0, 0.46]], 16, g, piv);
    var arc = []; for (k = 62; k <= 118; k += 4) arc.push([0.44 * Math.cos(k * Math.PI / 180), 1.02 + 0.44 * Math.sin(k * Math.PI / 180), 0.012]); tube(arc, 0.011, gp, root);
    for (k = -4; k <= 4; k++) { var q = (90 + k * 6.5) * Math.PI / 180, tk = box(0.008, k ? 0.06 : 0.10, 0.012, g, root); tk.position.set(0.47 * Math.cos(q), 1.02 + 0.47 * Math.sin(q), 0.012); tk.rotation.z = q - Math.PI / 2; }
    var pans = [];
    [1, -1].forEach(function (s) { var hang = new THREE.Group(); hang.position.set(1.24 * s, 0, 0); piv.add(hang);
      for (var j = 0; j < 3; j++) { var b = Math.PI / 2 + j * 2 * Math.PI / 3; tube([[0, 0, 0], [0.40 * Math.cos(b) * 0.5, -0.5, 0.40 * Math.sin(b) * 0.5], [0.40 * Math.cos(b), -0.97, 0.40 * Math.sin(b)]], 0.006, g, hang, 16); }
      var pan = lathe([[0, -0.06], [0.20, -0.055], [0.34, -0.02], [0.42, 0.04], [0.43, 0.05], [0.415, 0.05], [0.33, -0.005], [0.19, -0.04], [0, -0.045]], 48, g, hang); pan.position.y = -1.02; pans.push({ g: hang, pan: pan, toks: [] }); });
    var tilt = { x: 0, v: 0 }, sig = "";
    function tokens() { var ps = blendParts(), n = Math.max(0, ps.length), s = n + ""; if (s === sig) return; sig = s;
      pans.forEach(function (P, side) { P.toks.forEach(function (o) { P.g.remove(o); }); P.toks = []; var m = side === 0 ? Math.ceil(n / 2) : Math.floor(n / 2);
        for (var j = 0; j < m; j++) { var b = 2 * Math.PI * j / Math.max(1, m) + 0.4, tg = new THREE.Group(); cyl(0.09, 0.035, ne, tg, 32); torus(0.09, 0.007, g, tg).rotation.x = Math.PI / 2; tg.position.set(0.13 * Math.cos(b) * (m > 1 ? 1 : 0), -1.0 + 0.012 * j, 0.13 * Math.sin(b) * (m > 1 ? 1 : 0)); P.g.add(tg); P.toks.push(tg); } });
      tilt.v += 0.8; }
    var tongue = piv.children.filter(function (c) { return c.geometry && c.geometry.type === "LatheGeometry" && c !== beam; })[0], column = root.children.filter(function (c) { return c.geometry && c.geometry.type === "CylinderGeometry" && Math.abs(c.position.y + 0.36) < 1e-6; })[0], hop = { x: 0, v: 0 };
    function panOf(o) { return pans.map(function (P) { return P.pan; }).indexOf(o); }
    return { root: root, size: 3.2,
      tick: function (tt, dt, calm) { tokens(); var ps = blendParts().length, goal = (Math.floor(ps / 2) - Math.ceil(ps / 2)) * 0.05 + (calm ? 0 : 0.025 * Math.sin(tt * 0.7)); spring(tilt, goal, dt, 9, 1.6); piv.rotation.z = tilt.x;
        pans.forEach(function (P) { P.g.rotation.z = -tilt.x + (calm ? 0 : 0.012 * Math.sin(tt * 1.3 + P.g.position.x)); }); spring(hop, 0, dt, 50, 6); root.position.y = Math.max(0, hop.x) * 0.05;
        return Math.abs(tilt.v) > 0.002 || Math.abs(hop.v) > 0.01 || !calm; },
      parts: function () { return pans.map(function (P) { return P.pan; }).concat([beam, tongue, column].filter(Boolean)); },
      hover: function (o) { var i = panOf(o); if (i >= 0) tilt.v += i === 0 ? -0.15 : 0.15; },
      press: function (o) { snd(); var i = panOf(o); if (i >= 0) { tilt.v += i === 0 ? -1.6 : 1.6; var ps = blendParts(); ctx.say(ps.length ? ps.join(" \u00b7 ") : t("none")); return; }
        if (o === beam || o === tongue) { tilt.v += (Math.random() < 0.5 ? -1 : 1) * 2.2; return; } hop.v += 3; tilt.v += 0.6; } };
  };

  /* Concordia, 2: the lyre */
  MAKE.lyre = function (ctx) {
    var root = new THREE.Group(), g = M.gold(0.18), gp = M.pale(), iv = M.ivory();
    var bx = ball(0.62, M.shell(), root, 48); bx.scale.set(1.0, 0.78, 0.42); bx.position.set(0, -0.62, -0.08);
    var face = cyl(0.60, 0.03, M.hide(), root, 64); face.rotation.x = Math.PI / 2; face.scale.set(1, 1, 0.78); face.position.set(0, -0.62, 0.095);
    var rim = torus(0.60, 0.026, g, root); rim.scale.set(1, 0.78, 1); rim.position.set(0, -0.62, 0.10);
    at(torus(0.13, 0.016, g, root), 0, -0.50, 0.112); var hole = cyl(0.12, 0.01, M.dark(), root, 32); hole.rotation.x = Math.PI / 2; hole.position.set(0, -0.50, 0.106);
    [1, -1].forEach(function (s) { tube([[0.40 * s, -0.24, 0.06], [0.62 * s, 0.10, 0.06], [0.70 * s, 0.55, 0.06], [0.58 * s, 0.92, 0.06], [0.62 * s, 1.10, 0.06], [0.78 * s, 1.18, 0.06]], 0.045, g, root); at(ball(0.06, g, root), 0.80 * s, 1.19, 0.06); });
    var yoke = cyl(0.05, 1.30, iv, root, 24); yoke.rotation.z = Math.PI / 2; yoke.position.set(0, 0.98, 0.06);
    [1, -1].forEach(function (s) { var c = cyl(0.058, 0.06, g, root, 24); c.rotation.z = Math.PI / 2; c.position.set(0.66 * s, 0.98, 0.06); });
    var xs = [], strings = []; for (var k = 0; k < 7; k++) xs.push(-0.36 + 0.12 * k);
    xs.forEach(function (x) { var pg = cyl(0.016, 0.16, g, root, 12); pg.rotation.x = Math.PI / 2; pg.position.set(x, 1.02, 0.13); at(ball(0.026, g, root, 12), x, 1.02, 0.21); });
    at(box(0.86, 0.05, 0.04, iv, root), 0, -0.86, 0.13); at(box(0.70, 0.08, 0.05, g, root), 0, -1.12, 0.12);
    xs.forEach(function (x, i) { var a = new THREE.Vector3(x * 1.12, -0.86, 0.15), b = new THREE.Vector3(x, 0.94, 0.105), d = b.clone().sub(a), s = cyl(i % 2 ? 0.0055 : 0.0065, d.length(), gp, root, 8);
      s.position.copy(a.clone().add(b).multiplyScalar(0.5)); axisTo(s, d); s.userData = { a: 0, i: i, base: s.quaternion.clone() }; strings.push(s); });
    var ring = [];
    var swing = { x: 0, v: 0 }, lastHover = -1; strings.forEach(function (s) { s.userData.noPop = true; });
    return { root: root, size: 3.0,
      tick: function (tt, dt, calm) { var on = false, n = blendParts().length;
        strings.forEach(function (s, i) { var u = s.userData; u.a *= Math.exp(-dt * 2.2); var w = u.a * Math.sin(tt * 90 + i * 1.7);
          s.scale.x = s.scale.z = 1 + Math.abs(w) * 2.4; s.position.z = 0.125 + w * 0.014; s.material.color.set(i < n ? 0xf5cf86 : 0xffb54a); if (u.a > 0.01) on = true; });
        spring(swing, calm ? 0 : 0.03 * Math.sin(tt * 0.5), dt, 14, 1.6); root.rotation.z = swing.x * 0.06; return on || Math.abs(swing.v) > 0.01 || !calm; },
      parts: function () { return strings.concat([bx, face]); },
      hover: function (o) { var i = strings.indexOf(o); if (i >= 0 && i !== lastHover) { o.userData.a = Math.max(o.userData.a, 0.6); } lastHover = i; },
      press: function (o) { var i = strings.indexOf(o); snd(); if (i >= 0) { o.userData.a = 1; var ps = blendParts(); ctx.say(ps[i] ? t("model") + ": " + ps[i] : (ps.length ? ps.join(" \u00b7 ") : t("none"))); return; }
        strings.forEach(function (s, k) { setTimeout(function () { s.userData.a = 0.9; }, k * 70); }); swing.v += 1.2; } };
  };

  /* Concordia, 3: the bronze bells */
  MAKE.bells = function (ctx) {
    var root = new THREE.Group(), g = M.gold(0.18), mb = M.marble(), br = M.bronze(), bells = [];
    [1, -1].forEach(function (s) { at(lathe([[0, -1.30], [0.22, -1.30], [0.22, -1.24], [0.17, -1.22], [0, -1.22]], 32, mb, root), 1.30 * s, 0, 0); at(cyl(0.09, 2.10, mb, root, 32), 1.30 * s, -0.17, 0);
      at(lathe([[0, 0.88], [0.10, 0.88], [0.15, 0.94], [0.17, 1.0], [0, 1.0]], 32, g, root), 1.30 * s, 0, 0); });
    at(box(2.86, 0.12, 0.16, g, root), 0, 1.06, 0); at(box(2.70, 0.04, 0.12, g, root), 0, 1.14, 0); at(box(3.0, 0.06, 0.5, mb, root), 0, -1.33, 0);
    var P = [[0, 1], [0.18, 1], [0.30, 0.97], [0.36, 0.90], [0.38, 0.75], [0.40, 0.55], [0.45, 0.35], [0.53, 0.18], [0.60, 0.05], [0.62, 0], [0.58, 0], [0.52, 0.10], [0.44, 0.30], [0.38, 0.52], [0.35, 0.74], [0.33, 0.88], [0.27, 0.94], [0, 0.95]];
    [[-0.92, 0.42], [-0.48, 0.50], [0, 0.60], [0.50, 0.50], [0.93, 0.42]].forEach(function (q, i) { var h = q[1], piv = new THREE.Group(); piv.position.set(q[0], 0.88, 0); root.add(piv);
      at(cyl(0.012, 0.16, g, root, 8), q[0], 0.95, 0);
      var bell = lathe(P.map(function (p) { return [p[0] * h, p[1] * h - h]; }), 64, br, piv); bell.material = br; bell.material.side = THREE.DoubleSide;
      var cl = new THREE.Group(); piv.add(cl); at(cyl(0.012 * h, 0.7 * h, br, cl, 8), 0, -0.42 * h, 0); at(ball(0.09 * h, br, cl, 16), 0, -0.80 * h, 0);
      bells.push({ p: piv, m: bell, c: cl, s: { x: 0, v: 0 }, k: { x: 0, v: 0 } }); });
    var beamM = root.children.filter(function (c) { return c.geometry && c.geometry.type === "BoxGeometry" && Math.abs(c.position.y - 1.06) < 1e-6; })[0];
    return { root: root, size: 3.2,
      tick: function (tt, dt, calm) { var on = false;
        bells.forEach(function (b, i) { spring(b.s, calm ? 0 : 0.012 * Math.sin(tt * (0.9 + i * 0.13) + i), dt, 18 - i * 1.2, 0.9); spring(b.k, 0, dt, 30, 2.2); b.p.rotation.z = b.s.x; b.c.rotation.z = b.k.x - b.s.x * 0.5; if (Math.abs(b.s.v) > 0.002) on = true; });
        return on || !calm; },
      parts: function () { return bells.map(function (b) { return b.m; }).concat(beamM ? [beamM] : []); },
      hover: function (o) { bells.forEach(function (b) { if (b.m === o) b.s.v += 0.12; }); },
      press: function (o) { snd(); if (o === beamM) { bells.forEach(function (b, i) { setTimeout(function () { b.s.v += 1.2; b.k.v -= 2.5; }, i * 160); }); return; }
        for (var i = 0; i < bells.length; i++) if (bells[i].m === o) { bells[i].s.v += 1.8; bells[i].k.v -= 3; var ps = blendParts(); ctx.say(ps[i] ? t("model") + ": " + ps[i] : (ps.length ? ps.join(" \u00b7 ") : t("none"))); } } };
  };

  /* the Guide, 1: the lantern of the Pharos */
  MAKE.pharos = function (ctx) {
    var root = new THREE.Group(), g = M.gold(0.2), gp = M.pale(), mb = M.marble(), gl = M.glass();
    lathe([[0, -1.30], [0.86, -1.30], [0.86, -1.18], [0.78, -1.16], [0.78, -1.02], [0.70, -1.0], [0.70, -0.70], [0.76, -0.68], [0.76, -0.60], [0, -0.60]], 64, mb, root);
    var t1 = torus(0.765, 0.022, g, root); t1.rotation.x = Math.PI / 2; t1.position.y = -0.64;
    var rl = torus(0.74, 0.016, g, root); rl.rotation.x = Math.PI / 2; rl.position.y = -0.38;
    var bg = new THREE.CylinderGeometry(0.012, 0.012, 0.22, 8), bi = new THREE.InstancedMesh(bg, g, 24), m4 = new THREE.Matrix4();
    for (var k = 0; k < 24; k++) { var a = 2 * Math.PI * k / 24; m4.makeTranslation(0.74 * Math.cos(a), -0.49, 0.74 * Math.sin(a)); bi.setMatrixAt(k, m4); } root.add(bi);
    lathe([[0, -0.60], [0.62, -0.60], [0.62, -0.56], [0, -0.56]], 48, g, root);
    for (k = 0; k < 8; k++) { var b = 2 * Math.PI * (k + 0.5) / 8; at(cyl(0.03, 1.20, g, root, 16), 0.58 * Math.cos(b), 0.04, 0.58 * Math.sin(b)); }
    [-0.56, 0.66].forEach(function (y) { var r0 = torus(0.58, 0.03, g, root); r0.rotation.x = Math.PI / 2; r0.position.y = y; });
    var lens = new THREE.Group(); root.add(lens); var panels = [];
    for (k = -5; k <= 5; k++) { var y = k * 0.085, r = 0.36 + 0.012 * (5 - Math.abs(k)); lathe([[r - 0.05, y - 0.034], [r + 0.006, y - 0.03], [r + 0.012, y], [r + 0.006, y + 0.03], [r - 0.05, y + 0.034]], 72, gl, lens); }
    for (k = 0; k < 6; k++) { var c = 2 * Math.PI * k / 6, mu = box(0.018, 0.98, 0.018, g, lens); mu.position.set(0.40 * Math.cos(c), 0, 0.40 * Math.sin(c));
      var hit = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 0.96, 12, 1, true, -c - Math.PI / 6 + Math.PI / 2, Math.PI / 3), new THREE.MeshBasicMaterial({ visible: false })); hit.userData.i = k; lens.add(hit); panels.push(hit); }
    [0.49, -0.49].forEach(function (y) { var r1 = torus(0.39, 0.02, g, lens); r1.rotation.x = Math.PI / 2; r1.position.y = y; });
    var fl = ball(0.10, M.flame(1.6), root, 24); fl.scale.set(0.8, 1.3, 0.8);
    var lamp = new THREE.PointLight(0xffb060, 0, 3, 2); root.add(lamp);
    var beamM = new THREE.MeshBasicMaterial({ color: 0xffd9a0, transparent: true, opacity: 0.0, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide });
    var beam = new THREE.Mesh(new THREE.ConeGeometry(0.42, 2.6, 32, 1, true), beamM); beam.rotation.z = Math.PI / 2; beam.position.x = 1.35; var beamG = new THREE.Group(); beamG.add(beam); root.add(beamG);
    lathe([[0, 0.66], [0.66, 0.66], [0.66, 0.70], [0.56, 0.74], [0.46, 0.86], [0.30, 0.98], [0.14, 1.04], [0, 1.06]], 64, g, root);
    lathe([[0, 1.04], [0.09, 1.04], [0.09, 1.14], [0, 1.14]], 24, gp, root); lathe([[0, 1.14], [0.07, 1.14], [0.06, 1.24], [0.05, 1.36], [0.045, 1.40], [0, 1.41]], 24, g, root);
    at(ball(0.035, g, root), 0, 1.45, 0); tube([[0.03, 1.36, 0], [0.07, 1.44, 0], [0.08, 1.52, 0]], 0.012, g, root); at(ball(0.022, M.flame(1.4), root, 12), 0.08, 1.55, 0);
    var turn = { x: 0, v: 0 }, goal = 0, cur = -1;
    function aimAt(i) { var g0 = -(2 * Math.PI * i / 6) - Math.PI / 2; while (g0 - goal > Math.PI) g0 -= 2 * Math.PI; while (g0 - goal < -Math.PI) g0 += 2 * Math.PI; goal = g0; }
    var flare = { x: 0, v: 0 }, spinV = 0;
    return { root: root, size: 3.0,
      tick: function (tt, dt, calm) { var i = roomOpen(ctx.pg); if (i !== cur) { cur = i; aimAt(i); } if (!calm && Math.abs(spinV) < 0.01) goal += dt * 0.15; goal += spinV * dt; spinV *= Math.exp(-dt * 1.5); if (Math.abs(spinV) < 0.01) spinV = 0;
        spring(turn, goal, dt, 7, 4.5); lens.rotation.y = turn.x; beamG.rotation.y = turn.x + Math.PI / 2; spring(flare, 0, dt, 12, 3);
        var nt = ctx.night, f = 1 + Math.max(0, flare.x); beamM.opacity = (nt ? 0.07 : 0.03) * f; beam.visible = nt || flare.x > 0.05; lamp.intensity = (nt ? 2.2 : 0.4) * f; fl.scale.set(0.8 * f, 1.3 * f, 0.8 * f);
        fl.material.color.setRGB((nt ? 1.9 : 1.3) * f, (nt ? 1.3 : 0.95) * f, nt ? 0.6 : 0.5);
        return !calm || Math.abs(turn.v) > 0.002 || Math.abs(goal - turn.x) > 0.002 || Math.abs(flare.v) > 0.01 || spinV !== 0; },
      parts: function () { return panels.concat([fl]); },
      drag: function (dx) { spinV = dx * 40; },
      hover: function (o) { if (o === fl) flare.v += 0.4; else if (o.userData.i != null) flare.v += 0.15; },
      press: function (o) { snd(); if (o === fl) { flare.v += 6; return; } if (o.userData.i == null) return; openRoom(ctx.pg, o.userData.i); aimAt(o.userData.i); flare.v += 2; ctx.say(t("room") + " " + (o.userData.i + 1) + " \u00b7 " + (roomNames(ctx.pg)[o.userData.i] || "")); } };
  };

  /* the Guide, 2: the library scroll */
  MAKE.scroll = function (ctx) {
    var root = new THREE.Group(), g = M.gold(0.2), wood = M.wood();
    var names = [], cur = -1, tex = null, pap = new THREE.MeshPhysicalMaterial({ roughness: 0.75, metalness: 0, side: THREE.DoubleSide });
    function paint() { var nm = roomNames(ctx.pg), k = nm.join("|") + "|" + cur; if (tex && tex.__k === k) return; names = nm;
      var c = D.createElement("canvas"); c.width = 2048; c.height = 640; var x = c.getContext("2d"), r = rnd(3); x.fillStyle = "#d6ba84"; x.fillRect(0, 0, 2048, 640);
      for (var y = 0; y < 640; y += 3) { var d = Math.floor(r() * 24) - 14; x.fillStyle = "rgb(" + (214 + d) + "," + (186 + d) + "," + (132 + (d >> 1)) + ")"; x.fillRect(0, y, 2048, 2); }
      for (var q = 0; q < 2048; q += 5) if (r() < 0.35) { x.fillStyle = "rgba(150,110,60,.08)"; x.fillRect(q, 0, 1, 640); }
      var n = Math.max(1, nm.length), cw = 2048 / n;
      for (var i = 0; i < n; i++) { var x0 = i * cw + 34; x.fillStyle = i === cur ? "#8a1e12" : "#6e2a18"; x.font = (i === cur ? "italic 600 " : "italic ") + Math.round(Math.min(46, cw / 9)) + "px Georgia, 'Times New Roman', serif"; x.fillText(nm[i] || "", x0, 74);
        if (i === cur) { x.fillStyle = "rgba(160,30,20,.85)"; x.fillRect(x0, 88, Math.min(cw - 68, 180), 4); }
        for (var row = 0; row < 11; row++) { var yy = 130 + row * 44, xx = x0; while (xx < x0 + cw - 70) { var w = [10, 14, 18, 22, 26][Math.floor(r() * 5)], h = [14, 18, 22][Math.floor(r() * 3)], kd = r(); x.strokeStyle = "rgba(52,34,22,.9)"; x.lineWidth = 3.4; x.beginPath();
            if (kd < 0.5) { x.moveTo(xx, yy + 22); x.lineTo(xx + w * 0.4, yy + 22 - h); x.lineTo(xx + w, yy + 22); } else if (kd < 0.8) { x.ellipse(xx + w / 2, yy + 22 - h / 2, w / 2, h / 2, 0, 0, 7); } else { x.moveTo(xx + w / 2, yy + 22 - h); x.lineTo(xx + w / 2, yy + 22); }
            x.stroke(); xx += w + [4, 6, 8][Math.floor(r() * 3)] + (r() < 0.15 ? 14 : 0); } } }
      if (tex) tex.dispose(); tex = new THREE.CanvasTexture(c); tex.encoding = THREE.sRGBEncoding; tex.anisotropy = 4; tex.__k = k; pap.map = tex; pap.needsUpdate = true; }
    var NX = 120, NY = 20, L = 2.6, H = 0.86, geo = new THREE.PlaneGeometry(L, H, NX, NY), pos = geo.attributes.position;
    for (var i = 0; i < pos.count; i++) { var x = pos.getX(i); pos.setZ(i, -0.10 * Math.pow(Math.cos(x / L * Math.PI), 2)); } geo.computeVertexNormals();
    var sheet = mesh(geo, pap, root);
    var rolls = [];
    [1, -1].forEach(function (s) { var X = 1.38 * s, rg = new THREE.Group(); rg.position.set(X, 0, -0.02); root.add(rg); var wnd = M.clay(); wnd = new THREE.MeshPhysicalMaterial({ color: 0xa8875a, roughness: 0.8 });
      cyl(0.13 + (s > 0 ? 0.05 : 0), 0.88, wnd, rg, 48); cyl(0.035, 1.16, wood, rg, 16);
      [1, -1].forEach(function (q) { var kn = lathe([[0, 0], [0.06, 0], [0.075, 0.03], [0.05, 0.07], [0.06, 0.10], [0, 0.12]], 24, g, rg); kn.position.y = 0.58 * q; if (q < 0) kn.rotation.z = Math.PI; }); rolls.push(rg); });
    tube([[1.38, 0.40, 0.06], [1.46, 0.20, 0.16], [1.50, 0.02, 0.18]], 0.006, new THREE.MeshStandardMaterial({ color: 0x7a5a30 }), root);
    at(box(0.16, 0.26, 0.01, new THREE.MeshPhysicalMaterial({ color: 0x6b0d08, roughness: 0.55 }), root), 1.52, -0.12, 0.19);
    var off = { x: 0, v: 0 };
    var tag = root.children.filter(function (c) { return c.geometry && c.geometry.type === "BoxGeometry"; }).pop(), tagS = { x: 0, v: 0 };
    return { root: root, size: 3.1, look: [0.12, 0.25],
      tick: function (tt, dt, calm) { var i = roomOpen(ctx.pg); if (i !== cur) { cur = i; } paint(); off.v *= Math.exp(-dt * 2.4); off.x += off.v * dt; if (tex) tex.offset.x = off.x; rolls.forEach(function (r) { r.rotation.y = -off.x * 12; });
        spring(tagS, calm ? 0 : 0.08 * Math.sin(tt * 1.1), dt, 10, 1.2); if (tag) tag.rotation.z = tagS.x; return Math.abs(off.v) > 0.001 || Math.abs(tagS.v) > 0.005 || !calm; },
      parts: function () { return [sheet].concat(rolls.map(function (r) { return r.children[0]; })).concat(tag ? [tag] : []); },
      drag: function (dx) { off.v = -dx * 0.6; },
      hover: function (o) { if (o === tag) tagS.v += 0.6; else if (o !== sheet) off.v += 0.01; },
      press: function (o, hit) { snd(); if (o === tag) { tagS.v += 4; return; } if (o !== sheet) { off.v += (rolls[0].children[0] === o ? -0.25 : 0.25); return; }
        if (!hit || !hit.uv) return; var n = Math.max(1, names.length), u = ((hit.uv.x + off.x) % 1 + 1) % 1, i = Math.min(n - 1, Math.floor(u * n)); openRoom(ctx.pg, i); ctx.say(t("room") + " " + (i + 1) + " \u00b7 " + (names[i] || "")); } };
  };

  /* the Guide, 3: the Phaistos Disc */
  function discFace(c, N) {
    var x = c, r = rnd(11), cx = N / 2, R0 = N * 0.46, R1 = N * 0.09, turns = 4.2, band = (R0 - R1) / turns;
    x.fillStyle = "#fff"; x.fillRect(0, 0, N, N); x.strokeStyle = "#000"; x.fillStyle = "#000"; x.lineCap = "round";
    function aT(tq) { return [R0 + (R1 - R0) * tq, -Math.PI / 2 + tq * turns * 2 * Math.PI]; }
    x.lineWidth = 6; x.beginPath(); for (var i = 0; i <= 1200; i++) { var q = aT(i / 1200), rr = q[0] + band / 2; if (i) x.lineTo(cx + rr * Math.cos(q[1]), cx + rr * Math.sin(q[1])); else x.moveTo(cx + rr * Math.cos(q[1]), cx + rr * Math.sin(q[1])); } x.stroke();
    function sign(kind, px, py, s, a) { x.save(); x.translate(px, py); x.rotate(a); x.scale(s, s); x.lineWidth = 0.07; x.beginPath();
      if (kind === 0) { x.arc(0, 0, 0.24, 0, 7); x.fill(); for (var k = 0; k < 5; k++) { x.moveTo(-0.2 + k * 0.1, -0.22); x.lineTo(-0.24 + k * 0.12, -0.48); } x.stroke(); }
      else if (kind === 1) { x.moveTo(0, -0.45); x.lineTo(0.08, -0.32); x.lineTo(0, -0.2); x.lineTo(-0.08, -0.32); x.fill(); x.beginPath(); x.lineWidth = 0.09; x.moveTo(0, -0.2); x.lineTo(0, 0.12); x.lineTo(-0.16, 0.45); x.moveTo(0, 0.12); x.lineTo(0.18, 0.43); x.moveTo(-0.2, -0.05); x.lineTo(0.2, -0.12); x.stroke(); }
      else if (kind === 2) { x.moveTo(-0.4, 0); x.lineTo(-0.1, -0.18); x.lineTo(0.25, -0.08); x.lineTo(0.42, -0.2); x.lineTo(0.38, 0); x.lineTo(0.42, 0.2); x.lineTo(0.25, 0.08); x.lineTo(-0.1, 0.18); x.fill(); }
      else if (kind === 3) { x.moveTo(-0.4, -0.05); x.lineTo(-0.1, -0.2); x.lineTo(0.2, -0.1); x.lineTo(0.42, -0.32); x.lineTo(0.32, 0); x.lineTo(0.1, 0.12); x.lineTo(-0.2, 0.1); x.fill(); }
      else if (kind === 4) { for (var j = 0; j < 8; j++) { var tq = j * Math.PI / 4; x.moveTo(0, 0); x.lineTo(0.42 * Math.cos(tq - 0.25), 0.42 * Math.sin(tq - 0.25)); x.lineTo(0.42 * Math.cos(tq + 0.25), 0.42 * Math.sin(tq + 0.25)); } x.fill(); }
      else if (kind === 5) { x.moveTo(-0.42, 0.1); x.lineTo(0.42, 0.1); x.lineTo(0.3, 0.3); x.lineTo(-0.34, 0.3); x.fill(); x.beginPath(); x.lineWidth = 0.06; x.moveTo(-0.05, 0.1); x.lineTo(-0.05, -0.42); x.stroke(); x.beginPath(); x.moveTo(-0.02, -0.38); x.lineTo(0.32, -0.02); x.lineTo(-0.02, -0.02); x.fill(); }
      else if (kind === 6) { x.arc(0, 0, 0.36, 0, 7); x.fill(); x.fillStyle = "#666"; for (var m = 0; m < 7; m++) { var tm = m * 2 * Math.PI / 7; x.beginPath(); x.arc(0.2 * Math.cos(tm), 0.2 * Math.sin(tm), 0.05, 0, 7); x.fill(); } x.fillStyle = "#000"; }
      else { x.moveTo(0, 0.45); x.lineTo(0, -0.45); for (var v = 0; v < 4; v++) { var yy = -0.3 + v * 0.2; x.moveTo(0, yy); x.lineTo(-0.25, yy - 0.15); x.moveTo(0, yy); x.lineTo(0.25, yy - 0.15); } x.stroke(); }
      x.restore(); }
    var tq = 0;
    while (tq < 0.985) { var q2 = aT(tq), field = (2.2 + r() * 1.5) * band * 0.55 / Math.max(q2[0], 1), n = 2 + Math.floor(r() * 3);
      for (var j = 0; j < n; j++) { var tj = tq + (j + 0.5) / n * field / (turns * 2 * Math.PI), qj = aT(tj); sign(Math.floor(r() * 8), cx + qj[0] * Math.cos(qj[1]), cx + qj[0] * Math.sin(qj[1]), band * 0.62, qj[1] + Math.PI / 2); }
      var t2 = tq + field / (turns * 2 * Math.PI), q3 = aT(t2); x.lineWidth = 6; x.beginPath(); x.moveTo(cx + (q3[0] - band * 0.46) * Math.cos(q3[1]), cx + (q3[0] - band * 0.46) * Math.sin(q3[1])); x.lineTo(cx + (q3[0] + band * 0.46) * Math.cos(q3[1]), cx + (q3[0] + band * 0.46) * Math.sin(q3[1])); x.stroke(); tq = t2; }
    x.lineWidth = 6; x.beginPath(); x.arc(cx, cx, R1 * 0.7, 0, 7); x.stroke(); sign(4, cx, cx, R1 * 0.9, 0);
  }
  MAKE.disc = function (ctx) {
    var root = new THREE.Group(), g = M.gold(0.2), face = canvasTex("disc", 1024, 1024, function (c, w) { discFace(c, w); });
    var col = canvasTex("disc-col", 1024, 1024, function (c, w, h) { noiseFill(c, w, h, "#7b4424", "#9b6038", 1600, 21, 16); var im = face.image; c.globalCompositeOperation = "multiply"; c.globalAlpha = 0.55; c.drawImage(im, 0, 0, w, h); c.globalAlpha = 1; c.globalCompositeOperation = "source-over"; }, true);
    var cl = new THREE.MeshPhysicalMaterial({ map: col, bumpMap: face, bumpScale: 0.035, roughness: 0.86, metalness: 0 });
    var dg = new THREE.Group(); root.add(dg);
    var disc = mesh(new THREE.CylinderGeometry(1.0, 1.0, 0.14, 160), [new THREE.MeshPhysicalMaterial({ color: 0x8a4c2a, roughness: 0.9 }), cl, cl], dg); disc.rotation.x = Math.PI / 2;
    torus(1.005, 0.035, g, dg, 160);
    var studs = [], R0 = 0.92, R1 = 0.18, turns = 4.2;
    for (var k = 0; k < 6; k++) { var tq = 0.04 + k * 0.17, r = R0 + (R1 - R0) * tq, a = -Math.PI / 2 + tq * turns * 2 * Math.PI, s = ball(0.035, g, dg, 16); s.position.set(r * Math.cos(a), -r * Math.sin(a), 0.075); s.userData.i = k; studs.push(s); }
    tube([[-0.62, -0.80, -0.30], [-0.35, -1.02, -0.05], [0, -1.06, 0], [0.35, -1.02, -0.05], [0.62, -0.80, -0.30]], 0.03, g, root); at(cyl(0.03, 0.22, g, root, 12), 0, -1.16, -0.05);
    lathe([[0, -1.36], [0.42, -1.36], [0.44, -1.33], [0.36, -1.29], [0.10, -1.27], [0, -1.27]], 48, g, root);
    var turn = { x: 0, v: 0 }, goal = 0, cur = -1, sway = { x: 0, v: 0 };
    function aimAt(i) { var s0 = studs[i]; if (!s0) return; var a = Math.atan2(s0.position.y, s0.position.x), g0 = Math.PI / 2 - a; while (g0 - goal > Math.PI) g0 -= 2 * Math.PI; while (g0 - goal < -Math.PI) g0 += 2 * Math.PI; goal = g0; }
    var spinV = 0; studs.forEach(function (s) { s.userData.noPop = true; });
    return { root: root, size: 2.9,
      tick: function (tt, dt, calm) { var i = roomOpen(ctx.pg); if (i !== cur) { cur = i; aimAt(i); } goal += spinV * dt; spinV *= Math.exp(-dt * 1.2); if (spinV !== 0 && Math.abs(spinV) < 0.05) { spinV = 0; aimAt(cur); }
        spring(turn, goal, dt, 6, 4.2); spring(sway, calm ? 0 : 0.04 * Math.sin(tt * 0.6), dt, 12, 1.4); dg.rotation.z = turn.x; dg.rotation.y = sway.x;
        studs.forEach(function (s, j) { s.scale.setScalar(j === cur ? 1.5 : 1); }); return Math.abs(turn.v) > 0.002 || Math.abs(goal - turn.x) > 0.002 || Math.abs(sway.v) > 0.002 || spinV !== 0 || !calm; },
      parts: function () { return studs.concat([disc]); },
      drag: function (dx) { spinV = -dx * 30; },
      hover: function (o) { if (o === disc) sway.v += 0.05; },
      press: function (o) { snd(); if (o.userData.i == null) { spinV += (Math.random() < 0.5 ? -1 : 1) * 6; sway.v += 0.6; return; } openRoom(ctx.pg, o.userData.i); aimAt(o.userData.i); ctx.say(t("room") + " " + (o.userData.i + 1) + " \u00b7 " + (roomNames(ctx.pg)[o.userData.i] || "")); } };
  };

  /* Settings, 1: the Tower of the Winds */
  function towerFaces(x, W0, H0) {
    var fw = W0 / 8; x.fillStyle = "#f1ede4"; x.fillRect(0, 0, W0, H0);
    for (var k = 0; k < 8; k++) { var x0 = k * fw;
      x.fillStyle = "#07163f"; x.fillRect(x0, 0, fw, H0 * 0.21); x.strokeStyle = "#e2b55a"; x.lineWidth = 6;
      for (var j = 0; j < 6; j++) { x.beginPath(); for (var i = 0; i <= 40; i++) { var xx = x0 + 18 + i * (fw - 36) / 40, yy = 26 + j * 30 + 12 * Math.sin(i * 0.45 + k + j * 0.7); if (i) x.lineTo(xx, yy); else x.moveTo(xx, yy); } x.stroke(); }
      x.fillStyle = "#e2b55a"; x.fillRect(x0, H0 * 0.21, fw, 8);
      var cx = x0 + fw / 2, cy = H0 * 0.30; x.strokeStyle = "rgba(200,150,60,.95)"; x.lineWidth = 4;
      for (var h = -5; h <= 5; h++) { var a = (90 + h * 14) * Math.PI / 180; x.beginPath(); x.moveTo(cx, cy); x.lineTo(cx + 330 * Math.cos(a), cy + 330 * Math.sin(a)); x.stroke(); }
      [160, 270].forEach(function (rr) { x.beginPath(); x.arc(cx, cy, rr, 20 * Math.PI / 180, 160 * Math.PI / 180); x.stroke(); });
      if (k === 0) { x.fillStyle = "#2a2118"; x.fillRect(x0 + fw * 0.3, H0 * 0.66, fw * 0.4, H0 * 0.34); x.strokeStyle = "#c99a48"; x.lineWidth = 6; x.strokeRect(x0 + fw * 0.3, H0 * 0.66, fw * 0.4, H0 * 0.34); }
      x.fillStyle = "rgba(120,110,95,.35)"; x.fillRect(x0, 0, 3, H0); }
  }
  MAKE.winds = function (ctx) {
    var root = new THREE.Group(), g = M.gold(0.2), mb = M.marble();
    [[0.86, -1.26], [0.76, -1.14], [0.66, -1.02]].forEach(function (q) { var st = cyl(q[0], 0.12, mb, root, 8); st.position.y = q[1]; st.rotation.y = Math.PI / 8; });
    var tw = new THREE.Group(); root.add(tw);
    var ft = canvasTex("tower", 2048, 512, function (c, w, h) { towerFaces(c, w, h); }, true);
    var bodyG = new THREE.CylinderGeometry(0.58, 0.58, 1.70, 8, 1, true), uv = bodyG.attributes.uv; for (var i = 0; i < uv.count; i++) uv.setX(i, 1 - uv.getX(i));
    var body = mesh(bodyG, new THREE.MeshPhysicalMaterial({ map: ft, roughness: 0.32, metalness: 0.08, clearcoat: 0.2, flatShading: true }), tw); body.position.y = -0.11; body.rotation.y = Math.PI / 8;
    var cor = cyl(0.64, 0.08, mb, tw, 8); cor.position.y = 0.78; cor.rotation.y = Math.PI / 8;
    var gb = cyl(0.605, 0.025, g, tw, 8); gb.position.y = 0.72; gb.rotation.y = Math.PI / 8; var gf = cyl(0.605, 0.025, g, tw, 8); gf.position.y = -0.95; gf.rotation.y = Math.PI / 8;
    var roof = lathe([[0, 0.82], [0.66, 0.82], [0.50, 0.96], [0.30, 1.08], [0.10, 1.16], [0, 1.18]], 8, mb, tw); roof.rotation.y = Math.PI / 8; roof.material = mb;
    for (var k = 0; k < 8; k++) { var a = 2 * Math.PI * k / 8 + Math.PI / 8; tube([[0.66 * Math.cos(a), 0.825, 0.66 * Math.sin(a)], [0.50 * Math.cos(a), 0.965, 0.50 * Math.sin(a)], [0.30 * Math.cos(a), 1.085, 0.30 * Math.sin(a)], [0.10 * Math.cos(a), 1.165, 0.10 * Math.sin(a)]], 0.012, g, tw, 16); }
    lathe([[0, 1.16], [0.08, 1.16], [0.10, 1.22], [0.05, 1.26], [0, 1.27]], 24, g, root);
    at(cyl(0.012, 0.42, g, root, 8), 0, 1.47, 0); var vane = new THREE.Group(); vane.position.y = 1.56; root.add(vane);
    at(box(0.56, 0.03, 0.012, g, vane), 0.08, 0, 0); var hd = mesh(new THREE.ConeGeometry(0.05, 0.12, 4), g, vane); hd.rotation.z = -Math.PI / 2; hd.position.x = 0.40;
    var cr = torus(0.07, 0.012, g, root); cr.position.y = 1.70; at(ball(0.03, g, root), 0, 1.30, 0);
    var turn = { x: 0, v: 0 }, goal = 0, cur = -1, vs = { x: 0, v: 0 };
    function aimAt(i) { var g0 = -(i + 1) * Math.PI / 4; while (g0 - goal > Math.PI) g0 -= 2 * Math.PI; while (g0 - goal < -Math.PI) g0 += 2 * Math.PI; goal = g0; }
    var spinV = 0, vaneSpin = 0, vaneR = 0;
    return { root: root, size: 3.1,
      tick: function (tt, dt, calm) { var i = roomOpen(ctx.pg); if (i !== cur) { cur = i; aimAt(i); vs.v += 2; } goal += spinV * dt; spinV *= Math.exp(-dt * 1.4); if (spinV !== 0 && Math.abs(spinV) < 0.05) { spinV = 0; aimAt(cur); }
        spring(turn, goal, dt, 6, 4.4); tw.rotation.y = turn.x; vaneSpin *= Math.exp(-dt * 0.8); vaneR += vaneSpin * dt;
        spring(vs, calm ? -0.6 : -0.6 + 0.5 * Math.sin(tt * 0.4), dt, 3, 0.9); vane.rotation.y = vs.x + vaneR;
        return Math.abs(turn.v) > 0.002 || Math.abs(goal - turn.x) > 0.002 || Math.abs(vs.v) > 0.002 || Math.abs(vaneSpin) > 0.01 || spinV !== 0 || !calm; },
      parts: function () { return [body, roof].concat(vane.children); },
      drag: function (dx) { spinV = dx * 25; },
      hover: function (o) { if (vane.children.indexOf(o) >= 0) vaneSpin += 0.8; },
      press: function (o, hit) { snd(); if (vane.children.indexOf(o) >= 0 || o === roof) { vaneSpin += 14; return; } if (!hit || !hit.point) return; var p = tw.worldToLocal(hit.point.clone()), a = Math.atan2(p.z, p.x), f = Math.round((-a - Math.PI / 8) / (Math.PI / 4)); f = ((f % 8) + 8) % 8;
        var room = f === 0 ? -1 : f - 1; if (room < 0) { vaneSpin += 6; return; } openRoom(ctx.pg, room); aimAt(room); ctx.say(t("room") + " " + (room + 1) + " \u00b7 " + (roomNames(ctx.pg)[room] || "")); } };
  };

  /* Settings, 2: the Greek sundial: a marble block hollowed into a bowl open to the front and the sky, its hour lines inlaid in gold */
  MAKE.sundial = function (ctx) {
    var root = new THREE.Group(), g = M.gold(0.2), mb = M.marble(), Rb = 0.62, cY = 0.48, cZ = 0.50;
    function slab(shape, depth) { return new THREE.ExtrudeGeometry(shape, { depth: depth, bevelEnabled: false, curveSegments: 48 }); }
    var front = new THREE.Shape(); front.moveTo(-0.78, -0.48); front.lineTo(0.78, -0.48); front.lineTo(0.78, 0.48); front.lineTo(Rb, 0.48); front.absarc(0, 0.48, Rb, 0, Math.PI, true); front.lineTo(-0.78, 0.48); front.lineTo(-0.78, -0.48);
    var fm = mesh(slab(front, 0.03), mb, root); fm.position.z = cZ - 0.03;
    var top = new THREE.Shape(); top.moveTo(-0.78, -0.50); top.lineTo(-0.78, 0.50); top.lineTo(0.78, 0.50); top.lineTo(0.78, -0.50); top.lineTo(Rb, -0.50); top.absarc(0, -0.50, Rb, 0, Math.PI, false); top.lineTo(-0.78, -0.50);
    var tm = mesh(slab(top, 0.03), mb, root); tm.rotation.x = -Math.PI / 2; tm.position.y = cY - 0.03;
    var zb = cZ - Rb, yb = cY - Rb;   /* the block about the bowl: behind it, under it, and its two sides */
    at(box(1.56, 0.96, zb + 0.50, mb, root), 0, 0, (-0.50 + zb) / 2);
    at(box(1.56, yb + 0.48, cZ - zb, mb, root), 0, (-0.48 + yb) / 2, (zb + cZ) / 2);
    [1, -1].forEach(function (s) { at(box(0.78 - Rb, cY - yb, cZ - zb, mb, root), s * (Rb + 0.78) / 2, (yb + cY) / 2, (zb + cZ) / 2); });
    var bowl = mesh(new THREE.SphereGeometry(Rb, 72, 36, Math.PI, Math.PI, Math.PI / 2, Math.PI / 2), new THREE.MeshPhysicalMaterial({ map: mb.map, roughness: 0.42, side: THREE.BackSide }), root); bowl.position.set(0, cY, cZ);
    var lines = [];
    for (var h = 0; h < 11; h++) { var a = (-75 + h * 15) * Math.PI / 180, pts = []; for (var j = 1; j < 16; j++) { var e = (5 + j * 5.2) * Math.PI / 180, r = Rb - 0.004; pts.push([r * Math.sin(a) * Math.sin(e), cY - r * Math.cos(a) * Math.sin(e), cZ - r * Math.cos(e)]); } lines.push(tube(pts, 0.0045, g, root, 24)); }
    [24, 47, 70].forEach(function (e0) { var pts = []; for (var hh = -75; hh <= 75; hh += 5) { var a2 = hh * Math.PI / 180, e = e0 * Math.PI / 180, r = Rb - 0.004; pts.push([r * Math.sin(a2) * Math.sin(e), cY - r * Math.cos(a2) * Math.sin(e), cZ - r * Math.cos(e)]); } tube(pts, 0.0045, g, root, 48); });
    var gn = tube([[0, cY, cZ - 0.62], [0, cY + 0.02, cZ - 0.40], [0, cY + 0.04, cZ - 0.14]], 0.012, g, root); gn.castShadow = true; at(ball(0.02, g, root), 0, cY + 0.04, cZ - 0.13);
    at(box(1.58, 0.02, 0.03, g, root), 0, cY + 0.01, cZ);
    at(box(1.66, 0.06, 1.10, mb, root), 0, -0.51, 0); at(cyl(0.36, 0.80, mb, root, 48), 0, -0.94, 0); at(box(1.0, 0.10, 0.9, mb, root), 0, -1.38, 0); at(box(1.02, 0.02, 0.92, g, root), 0, -1.325, 0);
    var sun = new THREE.DirectionalLight(0xfff2dc, 1.6); sun.castShadow = true; sun.shadow.mapSize.set(1024, 1024); var sc = sun.shadow.camera; sc.left = sc.bottom = -1.2; sc.right = sc.top = 1.2; sc.near = 0.5; sc.far = 10; root.add(sun); root.add(sun.target); sun.target.position.set(0, cY, cZ);
    var ang = { x: 0, v: 0 }, goal = 0, cur = -1;
    function aimAt(i, n) { goal = ((i + 0.5) / Math.max(1, n) - 0.5) * 2.0; }
    var twang = { x: 0, v: 0 }, sweep = 0, block = root.children.filter(function (c) { return c.isMesh && c.material === mb; });
    return { root: root, size: 3.0, look: [0.42, 0.3], shadows: true,
      tick: function (tt, dt, calm) { var nm = roomNames(ctx.pg), i = roomOpen(ctx.pg); if (i !== cur) { cur = i; aimAt(i, nm.length); }
        if (sweep > 0) { sweep -= dt; goal = Math.sin((1 - Math.max(0, sweep) / 3) * Math.PI * 2) * 1.0; if (sweep <= 0) aimAt(cur, nm.length); }
        spring(ang, goal + (calm ? 0 : 0.03 * Math.sin(tt * 0.3)), dt, 5, 4); var a = ang.x;
        sun.position.set(Math.sin(a) * 3.2, cY + 2.4, cZ - 1.6 * Math.cos(a) - 0.4); sun.intensity = (ctx.night ? 0.9 : 1.6) * (1 + Math.max(0, twang.x) * 0.02); sun.color.set(ctx.night ? 0xbfd0ff : 0xfff2dc);
        spring(twang, 0, dt, 400, 6); root.position.x = twang.x * 0.003; return Math.abs(ang.v) > 0.001 || Math.abs(twang.v) > 0.01 || sweep > 0 || !calm; },
      parts: function () { return [bowl, gn].concat(lines).concat(block); },
      drag: function (dx) { goal = Math.max(-1.1, Math.min(1.1, goal + dx * 3)); var nm = roomNames(ctx.pg), n = Math.max(1, nm.length), i = Math.max(0, Math.min(n - 1, Math.floor((goal / 2.0 + 0.5) * n))); if (i !== cur) { cur = i; openRoom(ctx.pg, i); ctx.say(t("room") + " " + (i + 1) + " \u00b7 " + (nm[i] || "")); } },
      hover: function (o) { if (o === gn) twang.v += 4; },
      press: function (o, hit) { snd(); if (o === gn) { twang.v += 30; return; } if (block.indexOf(o) >= 0) { sweep = 3; return; }
        var k = lines.indexOf(o), nm = roomNames(ctx.pg), n = Math.max(1, nm.length); if (k < 0 && hit && hit.point) { var p = root.worldToLocal(hit.point.clone()); k = Math.round((Math.atan2(p.x, -(p.y - cY)) * 180 / Math.PI + 75) / 15); }
        var i = Math.max(0, Math.min(n - 1, Math.floor((k + 0.5) / 11 * n))); openRoom(ctx.pg, i); aimAt(i, n); ctx.say(t("room") + " " + (i + 1) + " \u00b7 " + (nm[i] || "")); } };
  };

  /* Settings, 3: the balance wheel in a temple case */
  MAKE.balance = function (ctx) {
    var root = new THREE.Group(), g = M.gold(0.2), gp = M.pale(), ne = M.navy(), steel = new THREE.MeshPhysicalMaterial({ color: 0x24479e, metalness: 1, roughness: 0.24 });
    at(box(1.90, 0.10, 0.62, g, root), 0, -1.10, 0); at(box(1.76, 0.08, 0.54, g, root), 0, -1.01, 0);
    [-0.78, -0.48, 0.48, 0.78].forEach(function (x) { at(cyl(0.055, 1.50, g, root, 24), x, -0.22, 0.18); at(lathe([[0, 0], [0.07, 0], [0.09, 0.04], [0, 0.05]], 24, g, root), x, 0.53, 0.18); });
    at(box(1.84, 0.10, 0.56, g, root), 0, 0.62, 0);
    function tri(w, h, d, mat, z) { var s = new THREE.Shape(); s.moveTo(-w, 0); s.lineTo(w, 0); s.lineTo(0, h); s.lineTo(-w, 0); var m = mesh(new THREE.ExtrudeGeometry(s, { depth: d, bevelEnabled: false }), mat, root); m.position.set(0, 0.67, z); return m; }
    tri(0.98, 0.34, 0.56, g, -0.28); tri(0.80, 0.24, 0.02, ne, 0.282).position.y = 0.71;
    var dial = cyl(0.40, 0.04, ne, root, 64); dial.rotation.x = Math.PI / 2; dial.position.set(0, -0.18, 0.05);
    var bz = torus(0.41, 0.022, g, root); bz.position.set(0, -0.18, 0.08);
    var marks = []; for (var k = 0; k < 7; k++) { var a = (150 - k * 20) * Math.PI / 180, m = ball(0.022, g, root, 16); m.position.set(0.33 * Math.cos(a), -0.18 + 0.33 * Math.sin(a), 0.075); m.userData.i = k; marks.push(m); }
    var idx = new THREE.Group(); idx.position.set(0, -0.18, 0.09); root.add(idx); tube([[0, 0, 0], [0.14, 0, 0], [0.29, 0, 0]], 0.006, gp, idx, 8);
    var wheel = new THREE.Group(); wheel.position.set(0, -0.24, 0.08); root.add(wheel); torus(0.20, 0.012, g, wheel, 64);
    for (k = 0; k < 3; k++) { var b = (90 + k * 120) * Math.PI / 180, arm = box(0.20, 0.012, 0.008, g, wheel); arm.position.set(0.10 * Math.cos(b), 0.10 * Math.sin(b), 0); arm.rotation.z = b; }
    var sg = new THREE.SphereGeometry(0.012, 8, 6), si = new THREE.InstancedMesh(sg, g, 12), m4 = new THREE.Matrix4(); for (k = 0; k < 12; k++) { var c = 2 * Math.PI * k / 12; m4.makeTranslation(0.215 * Math.cos(c), 0.215 * Math.sin(c), 0.002); si.setMatrixAt(k, m4); } wheel.add(si);
    var hs = new THREE.Group(); hs.position.copy(wheel.position); root.add(hs); var pts = []; for (k = 0; k <= 300; k++) { var f = k / 300, ag = f * 9 * 2 * Math.PI, rr = 0.02 + 0.10 * f; pts.push([rr * Math.cos(ag), rr * Math.sin(ag), -0.005]); } tube(pts, 0.0022, steel, hs, 600);
    tube([[-0.30, -0.44, 0.095], [-0.12, -0.30, 0.095], [0, -0.24, 0.095]], 0.02, g, root); at(ball(0.016, new THREE.MeshPhysicalMaterial({ color: 0x0c2a8a, roughness: 0.05, clearcoat: 1 }), root), 0, -0.24, 0.11);
    var swing = 0, amp = { x: 1.6, v: 0 }, ix = { x: 0, v: 0 }, goal = 0, cur = -1;
    function aimAt(i) { goal = (150 - i * 20) * Math.PI / 180; }
    var jewel = root.children[root.children.length - 1], flash = { x: 0, v: 0 }, rim = wheel.children.filter(function (c) { return c.isMesh && !c.isInstancedMesh; });
    return { root: root, size: 3.0,
      tick: function (tt, dt, calm) { var i = roomOpen(ctx.pg); if (i !== cur) { cur = i; aimAt(i); } spring(ix, goal, dt, 9, 5); idx.rotation.z = ix.x;
        var lively = !calm || amp.x > 1.75; if (lively) { swing += dt * 2 * Math.PI / 2.4 * (1 + Math.max(0, amp.x - 1.6) * 0.3); spring(amp, 1.6, dt, 0.8, 0.6); }
        var w = lively ? amp.x * Math.sin(swing) : 0; wheel.rotation.z = w; hs.rotation.z = w * 0.4; hs.scale.setScalar(1 + 0.03 * Math.sin(swing));
        spring(flash, 0, dt, 20, 4); var fx = Math.max(0, flash.x); if (jewel && jewel.material && jewel.material.emissive) jewel.material.emissive.setRGB(0.2 * fx, 0.35 * fx, 1.0 * fx);
        return lively || Math.abs(ix.v) > 0.001 || Math.abs(goal - ix.x) > 0.001 || Math.abs(flash.v) > 0.01; },
      parts: function () { return marks.concat([dial, jewel].filter(Boolean)).concat(rim); },
      hover: function (o) { if (rim.indexOf(o) >= 0) amp.v += 0.2; if (o === jewel) flash.v += 1; },
      press: function (o) { snd(); if (o === jewel) { flash.v += 8; return; } if (rim.indexOf(o) >= 0 || o === dial) { amp.v += 2.4; return; } if (o.userData.i == null) return; openRoom(ctx.pg, o.userData.i); aimAt(o.userData.i); ctx.say(t("room") + " " + (o.userData.i + 1) + " \u00b7 " + (roomNames(ctx.pg)[o.userData.i] || "")); } };
  };

  /* ================= a head's instrument: its place, its camera, its picker ================= */
  var HEADS = {}, ACTIVE = null, RAF = 0, LAST = 0, INTER = 0;
  function frame(box, inst) { var cam = new THREE.PerspectiveCamera(22, 1, 0.1, 50); var s = inst.size || 3, lk = inst.look || [0.18, 0.35];
    var d = s / (2 * Math.tan(11 * Math.PI / 180)) * 1.02; cam.position.set(Math.sin(lk[1]) * d, Math.sin(lk[0]) * d, Math.cos(lk[1]) * Math.cos(lk[0]) * d); cam.lookAt(0, 0, 0); return cam; }
  function build(H) {
    var id = chosen(H.pg); if (H.inst && H.id === id && H.nt === night()) return;
    if (H.scene) { H.scene.traverse(function (o) { if (o.geometry) o.geometry.dispose(); }); }
    H.id = id; H.nt = night(); H.scene = new THREE.Scene(); H.scene.environment = envMap(H.nt);
    H.lights = lights(H.scene, H.nt);
    var ctx = { pg: H.pg, night: H.nt, say: function (s) { H.say.textContent = s || ""; H.box.classList.add("is-saying"); clearTimeout(H.sayT); H.sayT = setTimeout(function () { H.box.classList.remove("is-saying"); }, 4200); } };
    H.inst = MAKE[id](ctx); H.ctx = ctx; H.scene.add(H.inst.root);
    (H.inst.parts ? H.inst.parts() : []).forEach(function (o) { if (o && o.isMesh && !o.isInstancedMesh && o.material && !Array.isArray(o.material) && !o.userData.own && o.material.visible !== false) {
      o.material = o.material.clone(); o.userData.own = true; } if (o) { o.userData.glow = { x: 0, v: 0 }; o.userData.pop = { x: 0, v: 0 }; o.userData.scale0 = o.scale.clone(); } });
    H.wob = { x: 0, v: 0 }; H.hov = null;
    if (!H.nt && H.inst.shadows === undefined) { H.lights.userData.sun && (H.lights.userData.sun.castShadow = false); }
    H.cam = frame(H.box, H.inst); H.box.setAttribute("data-instrument", id); H.say.textContent = H.base(); H.dirty = 2; H.tilt = { x: 0, y: 0, vx: 0, vy: 0, gx: 0, gy: 0 };
    paintPicker(H);
  }
  function size(H) { var r = H.box.getBoundingClientRect(); var w = Math.max(1, Math.round(r.width)), h = Math.max(1, Math.round(r.height)); if (H.w !== w || H.h !== h) { H.w = w; H.h = h; H.dirty = 2; } }
  function draw(H, t0, dt) {
    if (!H.inst) return false; var calm = still() || resting();
    var moving = H.inst.tick(t0, dt, calm) || false;
    var T0 = H.tilt; T0.vx += (40 * (T0.gx - T0.x) - 9 * T0.vx) * dt; T0.x += T0.vx * dt; T0.vy += (40 * (T0.gy - T0.y) - 9 * T0.vy) * dt; T0.y += T0.vy * dt;
    H.inst.root.rotation.x = T0.y * 0.12; H.inst.root.rotation.y = T0.x * 0.22 + (calm ? 0 : 0.05 * Math.sin(t0 * 0.35));
    spring(H.wob, 0, dt, 32, 3.2); H.inst.root.rotation.z = (H.inst.root.userData.rz || 0) + H.wob.x * 0.06;
    /* what the pointer rests on glows a little, and what was pressed gives (each part its own spring) */
    if (H.ptr && H.ptr.dirty) { H.ptr.dirty = false; var hh = hitAt(H, H.ptr), o = hh ? partOf(H, hh.object) : null; if (o !== H.hov) { H.hov = o; H.stage.style.cursor = o ? "pointer" : "grab"; if (o && H.inst.hover) H.inst.hover(o, hh); } }
    var fidget = Math.abs(H.wob.v) > 0.01;
    (H.inst.parts ? H.inst.parts() : []).forEach(function (o) { var u = o && o.userData; if (!u || !u.glow) return; spring(u.glow, o === H.hov ? 1 : 0, dt, 60, 12); spring(u.pop, 0, dt, 90, 9);
      var gl = Math.max(0, u.glow.x); if (o.material && o.material.emissive && u.own) o.material.emissive.setRGB(0.26 * gl, 0.17 * gl, 0.06 * gl);
      if (!u.noPop && u.scale0) o.scale.copy(u.scale0).multiplyScalar(1 + 0.06 * u.pop.x); if (Math.abs(u.glow.v) > 0.01 || Math.abs(u.pop.v) > 0.01) fidget = true; });
    var tilting = Math.abs(T0.vx) + Math.abs(T0.vy) > 0.001 || Math.abs(T0.gx - T0.x) + Math.abs(T0.gy - T0.y) > 0.001;
    var r = renderer(); if (r.domElement.parentNode !== H.stage) H.stage.appendChild(r.domElement);
    if (r.__w !== H.w || r.__h !== H.h) { r.setSize(H.w, H.h, false); r.domElement.style.width = H.w + "px"; r.domElement.style.height = H.h + "px"; r.__w = H.w; r.__h = H.h; }
    H.cam.aspect = H.w / H.h; H.cam.updateProjectionMatrix(); r.shadowMap.enabled = !!H.inst.shadows || !H.nt; r.render(H.scene, H.cam);
    return moving || tilting || fidget || !calm;
  }
  function partOf(H, o) { var ps = H.inst && H.inst.parts ? H.inst.parts() : []; while (o) { if (ps.indexOf(o) >= 0) return o; o = o.parent; } return null; }
  function loop(ts) {
    RAF = 0; var H = ACTIVE; if (!H || !H.seen || D.hidden) return;
    if (Date.now() - INTER > 2000 && !(H.dirty > 0) && LAST && ts - LAST < 30) { RAF = requestAnimationFrame(loop); return; }
    var dt = LAST ? Math.min(0.05, (ts - LAST) / 1000) : 0.016; LAST = ts;
    if (H.dirty > 0 || Date.now() - INTER < 1500 || H.live) { H.dirty = Math.max(0, H.dirty - 1); H.live = draw(H, ts / 1000, dt); }
    if (H.live || H.dirty > 0 || Date.now() - INTER < 1500) RAF = requestAnimationFrame(loop); else LAST = 0;
  }
  function wake(H) { if (H) { H.live = true; H.dirty = Math.max(H.dirty || 0, 1); } if (!RAF) RAF = requestAnimationFrame(loop); }
  function seat(H) {
    var spot = H.head.querySelector(PAGES[H.pg].spot), P = H.head.getBoundingClientRect(); if (!P.width) return;
    var S = spot ? spot.getBoundingClientRect() : null, side, cx, cy, strip = H.head.classList.contains("phx-cv-phone") ? H.head.querySelector(".phx-cv-spacer.phx-cv-strip") : null;
    /* 3.87: on a phone the instrument stands large in the city's own strip beneath the words, before the city, not small beside the title
       (the owner's words: "Why is the 3D instument so small on the screen? The entire display looks off on that screen size") */
    var Sr = strip ? strip.getBoundingClientRect() : null;
    if (Sr && Sr.height > 60) { side = Math.min(Sr.height * 0.92, P.width * 0.66); cx = P.width / 2; cy = Sr.top - P.top + Sr.height * 0.52; }
    else if (S && S.width) { side = Math.max(S.width, S.height) * PAGES[H.pg].grow; cx = S.left - P.left + S.width / 2; cy = S.top - P.top + S.height / 2; }
    else {  /* where no medallion stands (Mentes and Concordia keep none in their heads), the head's right side, clear of its words */
      var wd = H.head.querySelector(".tr-words,.bx-words,.phx-pl-words"), Wr = wd ? wd.getBoundingClientRect() : null, free0 = Wr ? Wr.right - P.left + 24 : P.width * 0.55;
      side = Math.min(P.height * 0.92, Math.max(220, (P.width - free0) * 0.9)); cx = Math.max(free0 + side / 2, P.width - side / 2 - 44); cy = P.height / 2 + 6; }
    side = Math.min(side, P.height * 0.96); cy = Math.min(Math.max(cy, side / 2 + 2), P.height - side / 2 - 2); H.head.classList.toggle("phx-i3-strip", !!(Sr && Sr.height > 60));
    H.box.style.left = Math.round(cx - side / 2) + "px"; H.box.style.top = Math.round(cy - side / 2) + "px"; H.box.style.width = H.box.style.height = Math.round(side) + "px"; size(H); wake(H);
  }
  function hitAt(H, e) { var r = H.stage.getBoundingClientRect(); var v = new THREE.Vector2(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
    var rc = new THREE.Raycaster(); rc.setFromCamera(v, H.cam); var parts = H.inst.parts ? H.inst.parts() : []; var hs = rc.intersectObjects(parts, true); return hs[0] || null; }
  function wire(H) {
    var st = H.stage, down = null;
    st.addEventListener("pointermove", function (e) { var r = st.getBoundingClientRect(); H.tilt.gx = ((e.clientX - r.left) / r.width - 0.5) * 2; H.tilt.gy = ((e.clientY - r.top) / r.height - 0.5) * 2; INTER = Date.now();
      H.ptr = { clientX: e.clientX, clientY: e.clientY, dirty: true };
      if (down && H.inst && H.inst.drag) { var dx = (e.clientX - down.x) / r.width; if (Math.abs(dx) > 0.004) { down.moved = true; H.inst.drag(dx); down.x = e.clientX; } } wake(H); });
    st.addEventListener("pointerleave", function () { H.tilt.gx = H.tilt.gy = 0; down = null; H.ptr = null; H.hov = null; st.style.cursor = "grab"; wake(H); });
    st.addEventListener("pointerdown", function (e) { if (e.button) return; down = { x: e.clientX, y: e.clientY, moved: false }; try { st.setPointerCapture(e.pointerId); } catch (x) {} INTER = Date.now(); wake(H); });
    st.addEventListener("pointerup", function (e) { var d = down; down = null; if (!d || d.moved || !H.inst) return; var h = hitAt(H, e), o = h ? partOf(H, h.object) : null;
      if (o && H.inst.press) { if (o.userData.pop) o.userData.pop.v += 7; H.inst.press(o, h); } else { H.wob.v += (e.clientX < st.getBoundingClientRect().left + st.clientWidth / 2 ? 3 : -3); snd(); } INTER = Date.now(); wake(H); });
    st.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); var ps = H.inst && H.inst.parts ? H.inst.parts() : []; if (ps[0] && H.inst.press) H.inst.press(ps[0], null); wake(H); } });
    try { new IntersectionObserver(function (es) { H.seen = es[es.length - 1].isIntersecting; if (H.seen) { ACTIVE = H; wake(H); } }).observe(H.box); } catch (e) { H.seen = true; }
    try { new ResizeObserver(function () { seat(H); }).observe(H.head); } catch (e) { W.addEventListener("resize", function () { seat(H); }); }
    var mo = new MutationObserver(function () { if (H.nt !== night()) { build(H); } paintPicker(H); wake(H); });
    mo.observe(D.body, { attributes: true, attributeFilter: ["data-theme", "data-motion"] });
    D.addEventListener("visibilitychange", function () { if (!D.hidden) wake(H); });
  }

  /* ---------- the picker: one round key in the corner's well, its panel down the head's right side ---------- */
  var GLYPH = '<svg viewBox="0 0 24 24" width="15" height="15" aria-hidden="true"><circle cx="12" cy="12" r="7.2" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M12 4.8v14.4M4.8 12h14.4" stroke="currentColor" stroke-width="1.1"/><ellipse cx="12" cy="12" rx="7.2" ry="3" fill="none" stroke="currentColor" stroke-width="1.1"/><circle cx="12" cy="12" r="1.6" fill="currentColor"/></svg>';
  function picker(H) {
    var corner = H.head.querySelector(".phx-cv-corner"), well = corner && corner.querySelector(".phx-cv-well");
    var key = mk("button", "phx-ic-ck"); key.type = "button"; key.innerHTML = GLYPH; key.setAttribute("aria-expanded", "false"); key.setAttribute("aria-haspopup", "true");
    var panel = mk("div", "phx-ic-panel"); panel.hidden = true; panel.setAttribute("role", "dialog");
    if (well) well.insertBefore(key, well.firstChild); else { corner = mk("div", "phx-ic-corner"); well = mk("div", "phx-ic-well"); well.appendChild(key); corner.appendChild(well); H.head.appendChild(corner); }
    H.head.appendChild(panel); H.key = key; H.panel = panel;
    /* 3.87: the key joins the city's own in the corner's well whenever that well comes after it (the city is drawn once its pictures are in) */
    function adopt() { var w = H.head.querySelector(".phx-cv-corner .phx-cv-well"); if (w && key.parentNode !== w) { var oc = key.closest(".phx-ic-corner"); w.insertBefore(key, w.firstChild); if (oc) oc.remove(); } }
    try { new MutationObserver(adopt).observe(H.head, { childList: true }); } catch (e) {} adopt();
    key.addEventListener("click", function (e) { e.preventDefault(); e.stopPropagation(); open(H, panel.hidden); });
    D.addEventListener("keydown", function (e) { if (e.key === "Escape" && !panel.hidden) { open(H, false); key.focus(); } });
    D.addEventListener("pointerdown", function (e) { if (!panel.hidden && !panel.contains(e.target) && e.target !== key && !key.contains(e.target)) open(H, false); }, true);
  }
  function open(H, v) {
    H.panel.hidden = !v; H.key.setAttribute("aria-expanded", v ? "true" : "false"); H.key.classList.toggle("is-on", !!v);
    if (v) { var cvp = H.head.querySelector(".phx-cv-panel"); if (cvp && !cvp.hidden) { var ck = H.head.querySelector(".phx-cv-ck"); if (ck) ck.click(); }
      var c = H.key.getBoundingClientRect(), P = H.head.getBoundingClientRect(); H.panel.style.top = Math.round(c.bottom - P.top + 8) + "px"; paintPicker(H);
      H.panel.classList.remove("phx-ic-unfold"); void H.panel.offsetWidth; H.panel.classList.add("phx-ic-unfold"); var f = H.panel.querySelector("button.is-now") || H.panel.querySelector("button"); if (f) setTimeout(function () { f.focus(); }, 30); }
  }
  function paintPicker(H) {
    if (!H.panel) return; var key = lang() + "|" + chosen(H.pg); H.key.setAttribute("aria-label", t("key")); H.key.title = t("key");
    if (H.panel.__k === key) return; H.panel.__k = key; H.panel.innerHTML = ""; H.panel.setAttribute("aria-label", t("key"));
    H.panel.appendChild(mk("div", "phx-ic-title", t("title"))); H.panel.appendChild(mk("div", "phx-ic-hint", t("hint")));
    var list = mk("div", "phx-ic-list"); H.panel.appendChild(list);
    PAGES[H.pg].list.forEach(function (id) { var w = t(id), b = mk("button", "phx-ic-opt" + (id === chosen(H.pg) ? " is-now" : "")); b.type = "button";
      b.appendChild(mk("b", null, w[0])); b.appendChild(mk("span", null, w[1])); if (id === chosen(H.pg)) { b.setAttribute("aria-current", "true"); b.appendChild(mk("em", null, t("now"))); }
      b.addEventListener("click", function () { choose(H.pg, id); build(H); H.panel.__k = ""; paintPicker(H); wake(H); snd(); }); list.appendChild(b); });
  }

  /* ---------- making a head's instrument, when its page is first shown ---------- */
  function make(pg) {
    var page = D.getElementById("page-" + pg); if (!page) return null; var head = page.querySelector(PAGES[pg].head); if (!head) return null;
    if (HEADS[pg] && HEADS[pg].head === head) return HEADS[pg];
    var box = mk("div", "phx-i3 phx-i3-" + pg), stage = mk("div", "phx-i3-stage"), say = mk("div", "phx-i3-say"); stage.tabIndex = 0; stage.setAttribute("role", "img");
    box.appendChild(stage); box.appendChild(say); say.setAttribute("aria-live", "polite"); head.appendChild(box); head.classList.add("phx-has-i3");
    var H = { pg: pg, head: head, box: box, stage: stage, say: say, dirty: 2, seen: false };
    H.base = function () { if (PAGES[pg].kind === "rooms") { var i = roomOpen(pg), n = roomNames(pg); return n[i] ? t("room") + " " + (i + 1) + " \u00b7 " + n[i] : ""; } if (pg === "models") { var ms = models(); return ms.length ? t("model") + ": " + ms[0] : t("none"); } var ps = blendParts(); return ps.length ? ps.join(" \u00b7 ") : t("none"); };
    HEADS[pg] = H; build(H); wire(H); picker(H); seat(H);
    if (PAGES[pg].kind === "rooms") { var bar = D.getElementById("rmBar-" + pg); if (bar) new MutationObserver(function () { H.say.textContent = H.base(); wake(H); }).observe(bar, { attributes: true, subtree: true, attributeFilter: ["class", "aria-selected", "aria-pressed"] }); }
    return H;
  }
  function makeAll() { if (!W.THREE) return false; THREE = W.THREE; Object.keys(PAGES).forEach(function (pg) { try { var H = make(pg); if (H) { seat(H); if (H.seen) { ACTIVE = H; wake(H); } } } catch (e) { try { console.warn("Phaistos: the instrument of " + pg, e && e.message || e); } catch (x) {} } }); return true; }
  var og = W.go;
  if (typeof og === "function" && !og.__phxI3) { var g2 = function () { var r = og.apply(this, arguments); setTimeout(makeAll, 80); return r; }; g2.__phxI3 = 1; W.go = g2; try { go = g2; } catch (e) {} }
  (function wait(n) { if (makeAll()) return; if (n < 120) setTimeout(function () { wait(n + 1); }, 500); })(0);
  W.PhxInst3D = { make: makeAll, heads: function () { return HEADS; }, chosen: chosen, choose: function (pg, id) { choose(pg, id); if (HEADS[pg]) { build(HEADS[pg]); wake(HEADS[pg]); } }, list: function (pg) { return PAGES[pg].list.slice(); } };
})(window);
