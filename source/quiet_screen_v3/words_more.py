"""The Quiet Screen's words in Spanish, Portuguese (as in Brazil), Italian, Dutch and German (Ingenium 8.90, 25 December 2026).

The owner's words (25 December 2026): "The Quiet Screen pages and panels are also not translated." Until 8.89 the screen spoke only
English, French and Haitian Creole (places.py), and read in English in the five other languages of the app.

places.py joins these to its own: every key it has in English is here in each of the five, and its build stops when one is missing.
The reader is spoken to as in the rest of the app (lang/<code>.json): tú, você, tu, je, du. La Citadelle keeps its French name, as the
owner asked for in English.
"""

MORE = ("es", "pt", "it", "nl", "de")

# each city: its name, the line said about it (before the breathing words), and its own line by day where the night's would be wrong
PLACES = {
    "alexandria": dict(
        es=("Alejandría", "Al otro lado del puerto, el faro de Alejandría vela."),
        pt=("Alexandria", "Do outro lado do porto, o farol de Alexandria vela."),
        it=("Alessandria", "Dall’altra parte del porto, il faro di Alessandria veglia."),
        nl=("Alexandrië", "Aan de overkant van de haven waakt de vuurtoren van Alexandrië."),
        de=("Alexandria", "Jenseits des Hafens wacht der Leuchtturm von Alexandria.")),
    "thebes": dict(
        es=("Tebas", "Al otro lado del Nilo, Tebas duerme al pie de sus acantilados.", "Al otro lado del Nilo, Tebas reposa al pie de sus acantilados."),
        pt=("Tebas", "Do outro lado do Nilo, Tebas dorme ao pé de suas falésias.", "Do outro lado do Nilo, Tebas repousa ao pé de suas falésias."),
        it=("Tebe", "Dall’altra parte del Nilo, Tebe dorme ai piedi delle sue rupi.", "Dall’altra parte del Nilo, Tebe riposa ai piedi delle sue rupi."),
        nl=("Thebe", "Aan de overkant van de Nijl slaapt Thebe aan de voet van zijn rotswanden.", "Aan de overkant van de Nijl rust Thebe aan de voet van zijn rotswanden."),
        de=("Theben", "Jenseits des Nils schläft Theben am Fuß seiner Felsen.", "Jenseits des Nils ruht Theben am Fuß seiner Felsen.")),
    "babylon": dict(
        es=("Babilonia", "Al otro lado del río, la gran torre de Babilonia se alza sobre sus jardines."),
        pt=("Babilônia", "Do outro lado do rio, a grande torre da Babilônia se ergue sobre seus jardins."),
        it=("Babilonia", "Dall’altra parte del fiume, la grande torre di Babilonia si leva sui suoi giardini."),
        nl=("Babylon", "Aan de overkant van de rivier verheft de grote toren van Babylon zich boven haar tuinen."),
        de=("Babylon", "Jenseits des Flusses erhebt sich der große Turm von Babylon über seine Gärten.")),
    "tenochtitlan": dict(
        es=("Tenochtitlan", "Al otro lado del lago, Tenochtitlan reposa entre sus volcanes."),
        pt=("Tenochtitlan", "Do outro lado do lago, Tenochtitlan repousa entre seus vulcões."),
        it=("Tenochtitlan", "Dall’altra parte del lago, Tenochtitlan riposa tra i suoi vulcani."),
        nl=("Tenochtitlan", "Aan de overkant van het meer rust Tenochtitlan tussen zijn vulkanen."),
        de=("Tenochtitlan", "Jenseits des Sees ruht Tenochtitlan zwischen seinen Vulkanen.")),
    "minoan": dict(
        es=("Una ciudad minoica", "Al otro lado de la bahía, una ciudad minoica duerme al pie de la montaña.", "Al otro lado de la bahía, una ciudad minoica reposa al pie de la montaña."),
        pt=("Uma cidade minoica", "Do outro lado da baía, uma cidade minoica dorme ao pé da montanha.", "Do outro lado da baía, uma cidade minoica repousa ao pé da montanha."),
        it=("Una città minoica", "Dall’altra parte della baia, una città minoica dorme ai piedi della montagna.", "Dall’altra parte della baia, una città minoica riposa ai piedi della montagna."),
        nl=("Een Minoïsche stad", "Aan de overkant van de baai slaapt een Minoïsche stad aan de voet van de berg.", "Aan de overkant van de baai rust een Minoïsche stad aan de voet van de berg."),
        de=("Eine minoische Stadt", "Jenseits der Bucht schläft eine minoische Stadt am Fuß des Berges.", "Jenseits der Bucht ruht eine minoische Stadt am Fuß des Berges.")),
    "angkor": dict(
        es=("Angkor", "Al otro lado del foso, las torres de Angkor se alzan en la noche.", "Al otro lado del foso, las torres de Angkor se alzan al sol."),
        pt=("Angkor", "Do outro lado do fosso, as torres de Angkor se erguem na noite.", "Do outro lado do fosso, as torres de Angkor se erguem ao sol."),
        it=("Angkor", "Oltre il fossato, le torri di Angkor si levano nella notte.", "Oltre il fossato, le torri di Angkor si levano nel sole."),
        nl=("Angkor", "Aan de overkant van de gracht staan de torens van Angkor in de nacht.", "Aan de overkant van de gracht staan de torens van Angkor in de zon."),
        de=("Angkor", "Jenseits des Wassergrabens stehen die Türme von Angkor in der Nacht.", "Jenseits des Wassergrabens stehen die Türme von Angkor in der Sonne.")),
    "citadelle": dict(
        es=("La Citadelle", "Al otro lado del agua, La Citadelle vela desde su montaña."),
        pt=("La Citadelle", "Do outro lado da água, La Citadelle vela do alto de sua montanha."),
        it=("La Citadelle", "Oltre l’acqua, La Citadelle veglia dalla sua montagna."),
        nl=("La Citadelle", "Aan de overkant van het water waakt La Citadelle vanaf haar berg."),
        de=("La Citadelle", "Jenseits des Wassers wacht La Citadelle von ihrem Berg aus.")),
    "vale": dict(
        es=("El valle de los elfos", "Al otro lado del lago, las moradas de los elfos brillan entre las cascadas.", "Al otro lado del lago, las moradas de los elfos se alzan entre las cascadas."),
        pt=("O vale dos elfos", "Do outro lado do lago, as moradas dos elfos brilham entre as cascatas.", "Do outro lado do lago, as moradas dos elfos se erguem entre as cascatas."),
        it=("La valle degli elfi", "Dall’altra parte del lago, le dimore degli elfi splendono tra le cascate.", "Dall’altra parte del lago, le dimore degli elfi si levano tra le cascate."),
        nl=("De elfenvallei", "Aan de overkant van het meer gloeien de zalen van de elfen tussen de watervallen.", "Aan de overkant van het meer staan de zalen van de elfen tussen de watervallen."),
        de=("Das Elfental", "Jenseits des Sees leuchten die Hallen der Elfen zwischen den Wasserfällen.", "Jenseits des Sees stehen die Hallen der Elfen zwischen den Wasserfällen.")),
    "isle": dict(
        es=("Númenor", "Al otro lado del puerto, la torre blanca de Númenor guarda su luz de plata.", "Al otro lado del puerto, Númenor brilla al sol."),
        pt=("Númenor", "Do outro lado do porto, a torre branca de Númenor guarda sua luz de prata.", "Do outro lado do porto, Númenor brilha ao sol."),
        it=("Númenor", "Dall’altra parte del porto, la torre bianca di Númenor custodisce la sua luce d’argento.", "Dall’altra parte del porto, Númenor splende al sole."),
        nl=("Númenor", "Aan de overkant van de haven bewaart de witte toren van Númenor zijn zilveren licht.", "Aan de overkant van de haven schittert Númenor in de zon."),
        de=("Númenor", "Jenseits des Hafens hütet der weiße Turm von Númenor sein silbernes Licht.", "Jenseits des Hafens glänzt Númenor in der Sonne.")),
    "shire": dict(
        es=("La Comarca", "Al otro lado del estanque, las ventanas redondas de la Comarca brillan en la colina.", "Al otro lado del estanque, la Comarca reposa al sol entre sus jardines."),
        pt=("O Condado", "Do outro lado do lago, as janelas redondas do Condado brilham na colina.", "Do outro lado do lago, o Condado repousa ao sol entre seus jardins."),
        it=("La Contea", "Dall’altra parte dello stagno, le finestre rotonde della Contea brillano sulla collina.", "Dall’altra parte dello stagno, la Contea riposa al sole tra i suoi giardini."),
        nl=("De Gouw", "Aan de overkant van de vijver gloeien de ronde ramen van de Gouw op de heuvel.", "Aan de overkant van de vijver rust de Gouw in de zon tussen haar tuinen."),
        de=("Das Auenland", "Jenseits des Teichs leuchten die runden Fenster des Auenlands auf dem Hügel.", "Jenseits des Teichs ruht das Auenland in der Sonne zwischen seinen Gärten.")),
    "city": dict(
        es=("Velaris", "Al otro lado del agua, Velaris, la ciudad de la luz de las estrellas, mantiene sus lámparas encendidas.", "Al otro lado del agua, Velaris reposa al sol."),
        pt=("Velaris", "Do outro lado da água, Velaris, a cidade da luz das estrelas, mantém suas lâmpadas acesas.", "Do outro lado da água, Velaris repousa ao sol."),
        it=("Velaris", "Oltre l’acqua, Velaris, la città della luce delle stelle, tiene accese le sue lampade.", "Oltre l’acqua, Velaris riposa al sole."),
        nl=("Velaris", "Aan de overkant van het water houdt Velaris, de stad van het sterrenlicht, haar lampen brandend.", "Aan de overkant van het water rust Velaris in de zon."),
        de=("Velaris", "Jenseits des Wassers lässt Velaris, die Stadt des Sternenlichts, ihre Lampen brennen.", "Jenseits des Wassers ruht Velaris in der Sonne.")),
}

# the breathing words with the lantern, then without it (a ring on the water), and each app's last words
IN = dict(es="Inspira cuando el farol se ilumina y espira cuando se atenúa.",
          pt="Inspire quando a lanterna clareia e expire quando ela escurece.",
          it="Inspira quando la lanterna si illumina ed espira quando si affievolisce.",
          nl="Adem in als de lantaarn oplicht en uit als hij dimt.",
          de="Atme ein, wenn die Laterne heller wird, und aus, wenn sie dunkler wird.")
NONE = dict(es="Espira cuando un anillo se extiende sobre el agua e inspira cuando el agua se calma.",
            pt="Expire quando um anel se espalha sobre a água e inspire quando a água se acalma.",
            it="Espira quando un anello si allarga sull’acqua e inspira quando l’acqua si calma.",
            nl="Adem uit als een kring zich over het water verspreidt en in als het water tot rust komt.",
            de="Atme aus, wenn sich ein Ring über das Wasser ausbreitet, und ein, wenn das Wasser ruhig wird.")
_STAY = dict(es="Quédate el tiempo que quieras.", pt="Fique o tempo que quiser.", it="Resta quanto vuoi.", nl="Blijf zo lang je wilt.",
             de="Bleib, so lange du willst.")
LAST = dict(
    carpe=dict(es="El día te esperará.", pt="O dia vai esperar por você.", it="La giornata ti aspetterà.", nl="De dag wacht op je.",
               de="Der Tag wartet auf dich."),
    forge=dict(es="El fuego queda bajo la ceniza, y tu trabajo te espera.", pt="O fogo fica sob as cinzas, e seu trabalho espera por você.",
               it="Il fuoco cova sotto la cenere, e il tuo lavoro ti aspetta.", nl="Het vuur smeult onder de as, en je werk wacht op je.",
               de="Das Feuer ruht unter der Asche, und deine Arbeit wartet auf dich."),
    phaistos=_STAY, ingenium=_STAY, clavis=_STAY)

# the first and the second sentence of every hint
_LOOK = dict(es="Arrastra para mirar alrededor. Desplázate o pellizca para acercarte.",
             pt="Arraste para olhar em volta. Role ou pince para chegar mais perto.",
             it="Trascina per guardarti intorno. Scorri o pizzica per avvicinarti.",
             nl="Sleep om rond te kijken. Scrol of knijp om dichterbij te komen.",
             de="Ziehe, um dich umzusehen. Scrolle oder ziehe zwei Finger auseinander, um näher zu kommen.")
# what can be pressed: the lantern, what floats there, nothing, the water lily, the glass float, the paper boat
_PRESS = dict(
    es=("Pulsa la tierra, el agua, el cielo o el farol.", "Pulsa la tierra, el agua, el cielo o lo que flota.", "Pulsa la tierra, el agua o el cielo.",
        "Pulsa la tierra, el agua, el cielo o el nenúfar.", "Pulsa la tierra, el agua, el cielo o el flotador de vidrio.",
        "Pulsa la tierra, el agua, el cielo o el barco de papel."),
    pt=("Toque na terra, na água, no céu ou na lanterna.", "Toque na terra, na água, no céu ou no que flutua.", "Toque na terra, na água ou no céu.",
        "Toque na terra, na água, no céu ou no nenúfar.", "Toque na terra, na água, no céu ou na boia de vidro.",
        "Toque na terra, na água, no céu ou no barco de papel."),
    it=("Premi la terra, l’acqua, il cielo o la lanterna.", "Premi la terra, l’acqua, il cielo o ciò che galleggia.", "Premi la terra, l’acqua o il cielo.",
        "Premi la terra, l’acqua, il cielo o la ninfea.", "Premi la terra, l’acqua, il cielo o il galleggiante di vetro.",
        "Premi la terra, l’acqua, il cielo o la barchetta di carta."),
    nl=("Druk op het land, het water, de lucht of de lantaarn.", "Druk op het land, het water, de lucht of wat er drijft.", "Druk op het land, het water of de lucht.",
        "Druk op het land, het water, de lucht of de waterlelie.", "Druk op het land, het water, de lucht of de glazen drijver.",
        "Druk op het land, het water, de lucht of het papieren bootje."),
    de=("Drücke auf das Land, das Wasser, den Himmel oder die Laterne.", "Drücke auf das Land, das Wasser, den Himmel oder auf das, was schwimmt.",
        "Drücke auf das Land, das Wasser oder den Himmel.", "Drücke auf das Land, das Wasser, den Himmel oder die Seerose.",
        "Drücke auf das Land, das Wasser, den Himmel oder den Glasschwimmer.", "Drücke auf das Land, das Wasser, den Himmel oder das Papierboot."))


def _hints(c):
    p = _PRESS[c]
    return dict(hint=_LOOK[c] + " " + p[0], hintThing=_LOOK[c] + " " + p[1], hintNone=_LOOK[c] + " " + p[2], hintLily=_LOOK[c] + " " + p[3],
                hintFloat=_LOOK[c] + " " + p[4], hintBoat=_LOOK[c] + " " + p[5], visHint=_LOOK[c])


# every other word of the screen, by its key in places.py
WORDS = dict(
    es=dict(place="La ciudad de la otra orilla", places="Elige la ciudad de la otra orilla",
            imagined="Cada ciudad es una vista imaginada, no una reproducción exacta.",
            ctl="La vista y su luz", whole="Volver a la vista completa", explore="Explorar", close="Cerrar", lightDay="Luz del día",
            lightNight="Luz de la noche", lHour="Según la hora", lDawn="Alba", lMorning="Mañana", lNoon="Mediodía", lAfternoon="Tarde",
            lGolden="Hora dorada", lDusk="Crepúsculo", lMoonrise="Salida de la luna", lMoonlight="Luz de luna", lDeep="Noche profunda",
            byHourNow="según la hora", view="Vista", zoom="Cercanía", closer="Más cerca", further="Más lejos", lookLeft="Mirar a la izquierda",
            lookRight="Mirar a la derecha", lookUp="Mirar arriba", lookDown="Mirar abajo", wholeL="Vista completa", cityL="Ciudad", sky="Cielo",
            clouds="Nubes", calm="Calma", breezy="Brisa", windy="Viento", birds="Aves de paso", stars="Estrellas fugaces", screenL="Pantalla",
            wordsL="Palabras en la pantalla", motion="Movimiento", motionApp="Como la app", motionOn="Siempre en movimiento",
            soundL="Sonido suave", volume="Volumen",
            waterL="Agua", thLotus="Loto rosa", thWlBlue="Nenúfar azul", thWlWhite="Nenúfar blanco", thHibiscus="Hibisco rojo",
            thDahlia="Dalia roja", thMlily="Azucena", thMship="Barco minoico", thMoonflower="Flor de luna", thCereus="Reina de la noche",
            thPomegranate="Flor de granado", thReedboat="Barca de juncos", thWhiteship="Velero blanco", middle="En el centro",
            lantern="Farol", nothing="Nada", lily="Nenúfar", float="Flotador de vidrio", boat="Barco de papel", placeOwn="Lo propio del lugar",
            weatherL="Tiempo", fair="Despejado", showers="Chubascos", rain="Lluvia",
            visBack="Volver a la pantalla tranquila", visWait="Abriendo {name}…", visFail="{name} no se pudo abrir aquí: ",
            name="Pantalla tranquila", big="Ahora mismo no hay nada que hacer.", back="Ya puedo volver", thought="💭 Me ha llegado una idea",
            sound="♪ Sonido suave"),
    pt=dict(place="A cidade na outra margem", places="Escolha a cidade na outra margem",
            imagined="Cada cidade é uma vista imaginada, não uma reprodução exata.",
            ctl="A vista e sua luz", whole="Voltar à vista inteira", explore="Explorar", close="Fechar", lightDay="Luz do dia",
            lightNight="Luz da noite", lHour="Conforme a hora", lDawn="Amanhecer", lMorning="Manhã", lNoon="Meio-dia", lAfternoon="Tarde",
            lGolden="Hora dourada", lDusk="Crepúsculo", lMoonrise="Nascer da lua", lMoonlight="Luar", lDeep="Noite profunda",
            byHourNow="conforme a hora", view="Vista", zoom="Proximidade", closer="Mais perto", further="Mais longe",
            lookLeft="Olhar para a esquerda", lookRight="Olhar para a direita", lookUp="Olhar para cima", lookDown="Olhar para baixo",
            wholeL="Vista inteira", cityL="Cidade", sky="Céu", clouds="Nuvens", calm="Calmo", breezy="Brisa", windy="Vento",
            birds="Pássaros de passagem", stars="Estrelas cadentes", screenL="Tela", wordsL="Palavras na tela", motion="Movimento",
            motionApp="Como o app", motionOn="Sempre em movimento", soundL="Som suave", volume="Volume",
            waterL="Água", thLotus="Lótus rosa", thWlBlue="Nenúfar azul", thWlWhite="Nenúfar branco", thHibiscus="Hibisco vermelho",
            thDahlia="Dália vermelha", thMlily="Açucena", thMship="Navio minoico", thMoonflower="Flor-da-lua", thCereus="Rainha-da-noite",
            thPomegranate="Flor de romãzeira", thReedboat="Barco de junco", thWhiteship="Veleiro branco", middle="No meio",
            lantern="Lanterna", nothing="Nada", lily="Nenúfar", float="Boia de vidro", boat="Barco de papel", placeOwn="O próprio do lugar",
            weatherL="Tempo", fair="Bom tempo", showers="Pancadas de chuva", rain="Chuva",
            visBack="Voltar à tela calma", visWait="Abrindo {name}…", visFail="{name} não pôde abrir aqui: ",
            name="Tela calma", big="Nada precisa ser feito agora.", back="Já posso voltar", thought="💭 Me veio uma ideia", sound="♪ Som suave"),
    it=dict(place="La città sull’altra riva", places="Scegli la città sull’altra riva",
            imagined="Ogni città è una veduta immaginata, non una riproduzione esatta.",
            ctl="La veduta e la sua luce", whole="Torna alla veduta intera", explore="Esplora", close="Chiudi", lightDay="Luce del giorno",
            lightNight="Luce della notte", lHour="Secondo l’ora", lDawn="Alba", lMorning="Mattina", lNoon="Mezzogiorno", lAfternoon="Pomeriggio",
            lGolden="Ora dorata", lDusk="Crepuscolo", lMoonrise="Sorgere della luna", lMoonlight="Chiaro di luna", lDeep="Notte fonda",
            byHourNow="secondo l’ora", view="Veduta", zoom="Vicinanza", closer="Più vicino", further="Più lontano", lookLeft="Guarda a sinistra",
            lookRight="Guarda a destra", lookUp="Guarda in alto", lookDown="Guarda in basso", wholeL="Veduta intera", cityL="Città", sky="Cielo",
            clouds="Nuvole", calm="Calma", breezy="Brezza", windy="Vento", birds="Uccelli di passaggio", stars="Stelle cadenti",
            screenL="Schermo", wordsL="Parole sullo schermo", motion="Movimento", motionApp="Come l’app", motionOn="Sempre in movimento",
            soundL="Suono delicato", volume="Volume",
            waterL="Acqua", thLotus="Loto rosa", thWlBlue="Ninfea blu", thWlWhite="Ninfea bianca", thHibiscus="Ibisco rosso",
            thDahlia="Dalia rossa", thMlily="Giglio della Madonna", thMship="Nave minoica", thMoonflower="Fiore di luna",
            thCereus="Regina della notte", thPomegranate="Fiore di melograno", thReedboat="Barca di giunchi", thWhiteship="Veliero bianco",
            middle="Al centro", lantern="Lanterna", nothing="Niente", lily="Ninfea", float="Galleggiante di vetro", boat="Barchetta di carta",
            placeOwn="Quello del luogo",
            weatherL="Tempo", fair="Sereno", showers="Rovesci", rain="Pioggia",
            visBack="Torna allo schermo calmo", visWait="Apertura di {name}…", visFail="Non è stato possibile aprire qui {name}: ",
            name="Schermo calmo", big="Al momento non c’è niente da fare.", back="Ora posso tornare", thought="💭 Mi è venuto un pensiero",
            sound="♪ Suono delicato"),
    nl=dict(place="De stad op de andere oever", places="Kies de stad op de andere oever",
            imagined="Elke stad is een verbeeld uitzicht, geen exacte gelijkenis.",
            ctl="Het uitzicht en zijn licht", whole="Terug naar het hele uitzicht", explore="Verkennen", close="Sluiten", lightDay="Licht van de dag",
            lightNight="Licht van de nacht", lHour="Volgens het uur", lDawn="Dageraad", lMorning="Ochtend", lNoon="Middaguur", lAfternoon="Middag",
            lGolden="Gouden uur", lDusk="Schemering", lMoonrise="Maansopkomst", lMoonlight="Maanlicht", lDeep="Diepe nacht",
            byHourNow="volgens het uur", view="Uitzicht", zoom="Nabijheid", closer="Dichterbij", further="Verder weg", lookLeft="Naar links kijken",
            lookRight="Naar rechts kijken", lookUp="Omhoog kijken", lookDown="Omlaag kijken", wholeL="Hele uitzicht", cityL="Stad", sky="Lucht",
            clouds="Wolken", calm="Kalm", breezy="Briesje", windy="Wind", birds="Overvliegende vogels", stars="Vallende sterren",
            screenL="Scherm", wordsL="Woorden op het scherm", motion="Beweging", motionApp="Zoals de app", motionOn="Altijd in beweging",
            soundL="Zacht geluid", volume="Volume",
            waterL="Water", thLotus="Roze lotus", thWlBlue="Blauwe waterlelie", thWlWhite="Witte waterlelie", thHibiscus="Rode hibiscus",
            thDahlia="Rode dahlia", thMlily="Madonnalelie", thMship="Minoïsch schip", thMoonflower="Maanbloem", thCereus="Koningin van de nacht",
            thPomegranate="Granaatappelbloesem", thReedboat="Rietboot", thWhiteship="Wit zeilschip", middle="In het midden",
            lantern="Lantaarn", nothing="Niets", lily="Waterlelie", float="Glazen drijver", boat="Papieren bootje", placeOwn="Wat bij de plek hoort",
            weatherL="Weer", fair="Mooi weer", showers="Buien", rain="Regen",
            visBack="Terug naar het rustige scherm", visWait="{name} wordt geopend…", visFail="{name} kon hier niet worden geopend: ",
            name="Rustig scherm", big="Er hoeft nu niets te gebeuren.", back="Ik ben klaar om terug te komen", thought="💭 Er kwam een gedachte op",
            sound="♪ Zacht geluid"),
    de=dict(place="Die Stadt am anderen Ufer", places="Wähle die Stadt am anderen Ufer",
            imagined="Jede Stadt ist eine erdachte Ansicht, kein genaues Abbild.",
            ctl="Die Aussicht und ihr Licht", whole="Zurück zur ganzen Aussicht", explore="Erkunden", close="Schließen", lightDay="Licht des Tages",
            lightNight="Licht der Nacht", lHour="Nach der Uhrzeit", lDawn="Morgendämmerung", lMorning="Morgen", lNoon="Mittag",
            lAfternoon="Nachmittag", lGolden="Goldene Stunde", lDusk="Abenddämmerung", lMoonrise="Mondaufgang", lMoonlight="Mondschein",
            lDeep="Tiefe Nacht", byHourNow="nach der Uhrzeit", view="Aussicht", zoom="Nähe", closer="Näher", further="Weiter weg",
            lookLeft="Nach links schauen", lookRight="Nach rechts schauen", lookUp="Nach oben schauen", lookDown="Nach unten schauen",
            wholeL="Ganze Aussicht", cityL="Stadt", sky="Himmel", clouds="Wolken", calm="Ruhig", breezy="Brise", windy="Wind",
            birds="Vorbeiziehende Vögel", stars="Sternschnuppen", screenL="Bildschirm", wordsL="Worte auf dem Bildschirm", motion="Bewegung",
            motionApp="Wie die App", motionOn="Immer in Bewegung", soundL="Leiser Klang", volume="Lautstärke",
            waterL="Wasser", thLotus="Rosa Lotus", thWlBlue="Blaue Seerose", thWlWhite="Weiße Seerose", thHibiscus="Roter Hibiskus",
            thDahlia="Rote Dahlie", thMlily="Madonnenlilie", thMship="Minoisches Schiff", thMoonflower="Mondblume", thCereus="Königin der Nacht",
            thPomegranate="Granatapfelblüte", thReedboat="Schilfboot", thWhiteship="Weißes Segelschiff", middle="In der Mitte",
            lantern="Laterne", nothing="Nichts", lily="Seerose", float="Glasschwimmer", boat="Papierboot", placeOwn="Was zum Ort gehört",
            weatherL="Wetter", fair="Heiter", showers="Schauer", rain="Regen",
            visBack="Zurück zum ruhigen Bildschirm", visWait="{name} wird geöffnet…", visFail="{name} konnte hier nicht geöffnet werden: ",
            name="Ruhiger Bildschirm", big="Gerade muss nichts erledigt werden.", back="Ich bin bereit zurückzukommen",
            thought="💭 Mir kam ein Gedanke", sound="♪ Leiser Klang"))
for _c in MORE:
    WORDS[_c].update(_hints(_c))

# La Citadelle's card: each sentence says what places.py's says, whose facts were checked on 19 December 2026 (its note there)
VISITS = dict(citadelle=dict(
    es=dict(key="Visitar La Citadelle", about="Sobre La Citadelle", title="La Citadelle",
            sub="La Citadelle Laferrière, sobre Milot, en el norte de Haití",
            paras=["La Citadelle se alza en la montaña llamada Bonnet à l’Évêque, a unos 900 metros de altitud, a unos 8 kilómetros cuesta arriba "
                   "de la ciudad de Milot y a 27 kilómetros al sur de la ciudad de Cap-Haïtien.",
                   "Henri Christophe, general del ejército haitiano y administrador principal de las regiones del norte del país, la mandó "
                   "construir en 1805, y se terminó en 1820. En 1811 se proclamó rey del norte de Haití.",
                   "Se construyó para ayudar al Primer Imperio de Haití, recién independiente, a defenderse de una posible incursión francesa, "
                   "que nunca llegó.",
                   "Hasta 20\u202f000 personas trabajaron en ella, y se cree que murió aproximadamente una de cada diez.",
                   "Los haitianos la armaron con 365 cañones de distintos tamaños. Es la fortaleza más grande de Haití y una de las más grandes "
                   "del Nuevo Mundo.",
                   "Christophe murió en 1820, y unos seguidores leales lo enterraron en uno de sus patios interiores.",
                   "Ha resistido muchos terremotos y se ha reparado varias veces, entre ellas en la década de 1980, con la ayuda de la UNESCO y "
                   "del World Monuments Fund.",
                   "En 1982 la UNESCO la declaró Patrimonio de la Humanidad, junto con el Palacio de Sans-Souci."],
            note=["La imagen es una vista hecha en 3D sobre el terreno real de su montaña, no una fotografía.",
                  "Fuentes: los artículos «Citadelle Laferrière» y «Henri Christophe» de la Wikipedia en inglés, leídos el 19 de diciembre de 2026."]),
    pt=dict(key="Visitar La Citadelle", about="Sobre La Citadelle", title="La Citadelle",
            sub="A Citadelle Laferrière, acima de Milot, no norte do Haiti",
            paras=["La Citadelle fica na montanha chamada Bonnet à l’Évêque, a cerca de 900 metros de altitude, uns 8 quilômetros morro acima da "
                   "cidade de Milot e 27 quilômetros ao sul da cidade de Cap-Haïtien.",
                   "Henri Christophe, general do exército haitiano e principal administrador das regiões do norte do país, mandou construí-la em "
                   "1805, e ela foi concluída em 1820. Em 1811, ele se declarou rei do norte do Haiti.",
                   "Foi construída para ajudar o Primeiro Império do Haiti, recém-independente, a se defender de uma possível incursão francesa, "
                   "que nunca aconteceu.",
                   "Até 20 mil pessoas trabalharam nela, e acredita-se que cerca de uma em cada dez tenha morrido.",
                   "Os haitianos a armaram com 365 canhões de tamanhos diferentes. É a maior fortaleza do Haiti e uma das maiores do Novo Mundo.",
                   "Christophe morreu em 1820, e seguidores leais o enterraram em um de seus pátios internos.",
                   "Ela resistiu a muitos terremotos e foi reparada várias vezes, entre elas na década de 1980, com a ajuda da UNESCO e do World "
                   "Monuments Fund.",
                   "Em 1982, a UNESCO a declarou Patrimônio Mundial, junto com o Palácio de Sans-Souci."],
            note=["A imagem é uma vista feita em 3D sobre o relevo real de sua montanha, não uma fotografia.",
                  "Fontes: os artigos “Citadelle Laferrière” e “Henri Christophe” da Wikipédia em inglês, lidos em 19 de dezembro de 2026."]),
    it=dict(key="Visita La Citadelle", about="Informazioni su La Citadelle", title="La Citadelle",
            sub="La Citadelle Laferrière, sopra Milot, nel nord di Haiti",
            paras=["La Citadelle sorge sulla montagna chiamata Bonnet à l’Évêque, a circa 900 metri di altitudine, a circa 8 chilometri in salita "
                   "dalla città di Milot e a 27 chilometri a sud della città di Cap-Haïtien.",
                   "Henri Christophe, generale dell’esercito haitiano e principale amministratore delle regioni settentrionali del paese, ne "
                   "ordinò la costruzione nel 1805, e fu completata nel 1820. Nel 1811 si proclamò re del nord di Haiti.",
                   "Fu costruita per aiutare il Primo Impero di Haiti, da poco indipendente, a difendersi da una possibile incursione francese, "
                   "che non arrivò mai.",
                   "Vi lavorarono fino a 20.000 persone, e si ritiene che circa una su dieci vi sia morta.",
                   "Gli haitiani la armarono con 365 cannoni di varie dimensioni. È la più grande fortezza di Haiti e una delle più grandi del "
                   "Nuovo Mondo.",
                   "Christophe morì nel 1820, e alcuni seguaci fedeli lo seppellirono in uno dei suoi cortili interni.",
                   "Ha resistito a molti terremoti ed è stata riparata più volte, anche negli anni Ottanta del Novecento, con l’aiuto "
                   "dell’UNESCO e del World Monuments Fund.",
                   "Nel 1982 l’UNESCO l’ha dichiarata Patrimonio dell’umanità, insieme al Palazzo Sans-Souci."],
            note=["L’immagine è una veduta realizzata in 3D sul terreno reale della sua montagna, non una fotografia.",
                  "Fonti: le voci «Citadelle Laferrière» e «Henri Christophe» della Wikipedia in inglese, lette il 19 dicembre 2026."]),
    nl=dict(key="La Citadelle bezoeken", about="Over La Citadelle", title="La Citadelle",
            sub="Citadelle Laferrière, boven Milot, in het noorden van Haïti",
            paras=["La Citadelle staat op de berg die Bonnet à l’Évêque heet, op ongeveer 900 meter hoogte, zo’n 8 kilometer bergop vanaf de stad "
                   "Milot en 27 kilometer ten zuiden van de stad Cap-Haïtien.",
                   "Henri Christophe, generaal in het Haïtiaanse leger en hoofdbestuurder van de noordelijke gebieden van het land, gaf in 1805 "
                   "opdracht voor de bouw, en in 1820 was ze voltooid. In 1811 riep hij zichzelf uit tot koning van Noord-Haïti.",
                   "Ze werd gebouwd om het pas onafhankelijke Eerste Keizerrijk Haïti te helpen zich te verdedigen tegen een mogelijke Franse "
                   "inval, die er nooit kwam.",
                   "Tot wel 20.000 mensen werkten eraan, en men denkt dat ongeveer een op de tien van hen is gestorven.",
                   "De Haïtianen bewapenden haar met 365 kanonnen van verschillende groottes. Het is het grootste fort van Haïti en een van de "
                   "grootste van de Nieuwe Wereld.",
                   "Christophe stierf in 1820, en trouwe volgelingen begroeven hem op een van de binnenplaatsen.",
                   "Ze heeft veel aardbevingen doorstaan en is meermaals hersteld, onder meer in de jaren 1980, met hulp van UNESCO en het World "
                   "Monuments Fund.",
                   "In 1982 plaatste UNESCO haar op de Werelderfgoedlijst, samen met het paleis Sans-Souci."],
            note=["De afbeelding is een uitzicht dat in 3D is gemaakt op het echte terrein van de berg, geen foto.",
                  "Bronnen: de artikelen ‘Citadelle Laferrière’ en ‘Henri Christophe’ op de Engelstalige Wikipedia, gelezen op 19 december 2026."]),
    de=dict(key="La Citadelle besuchen", about="Über La Citadelle", title="La Citadelle",
            sub="Die Citadelle Laferrière, oberhalb von Milot, im Norden Haitis",
            paras=["La Citadelle steht auf dem Berg namens Bonnet à l’Évêque, in etwa 900 Metern Höhe, rund 8 Kilometer bergauf von der Stadt "
                   "Milot und 27 Kilometer südlich der Stadt Cap-Haïtien.",
                   "Henri Christophe, General der haitianischen Armee und oberster Verwalter der nördlichen Regionen des Landes, gab sie 1805 in "
                   "Auftrag, und 1820 wurde sie fertiggestellt. 1811 erklärte er sich zum König von Nordhaiti.",
                   "Sie wurde gebaut, um dem gerade unabhängig gewordenen Ersten Kaiserreich Haiti zu helfen, sich gegen einen möglichen "
                   "französischen Einfall zu verteidigen, der nie kam.",
                   "Bis zu 20.000 Menschen arbeiteten an ihr, und man nimmt an, dass etwa jeder Zehnte von ihnen starb.",
                   "Die Haitianer bewaffneten sie mit 365 Kanonen verschiedener Größe. Sie ist die größte Festung Haitis und eine der größten der "
                   "Neuen Welt.",
                   "Christophe starb 1820, und treue Anhänger begruben ihn in einem ihrer Innenhöfe.",
                   "Sie hat vielen Erdbeben standgehalten und wurde mehrmals instand gesetzt, unter anderem in den 1980er Jahren mit Hilfe der "
                   "UNESCO und des World Monuments Fund.",
                   "1982 ernannte die UNESCO sie zum Welterbe, zusammen mit dem Palast Sans-Souci."],
            note=["Das Bild ist eine in 3D erstellte Ansicht auf dem echten Gelände ihres Berges, keine Fotografie.",
                  "Quellen: die Artikel „Citadelle Laferrière“ und „Henri Christophe“ der englischsprachigen Wikipedia, gelesen am "
                  "19. Dezember 2026."])))

# 5.0 (26 December 2026): the four quiet scenes (their names and lines are joined to PLACES above; their breathing words, for the
# screen to say over each, and the place key's words for a scene are below)
for _sid, _d in {'moonlake': {'es': ('Lago bajo la luna', 'La luna llena brilla sobre el lago en calma.', 'Una luna pálida se demora sobre el lago en calma.'), 'pt': ('Lago ao luar', 'A lua cheia paira sobre o lago tranquilo.', 'Uma lua pálida se demora sobre o lago tranquilo.'), 'it': ('Lago al chiaro di luna', 'La luna piena veglia sul lago tranquillo.', 'Una luna pallida indugia sul lago tranquillo.'), 'nl': ('Meer in het maanlicht', 'Een volle maan staat boven het stille meer.', 'Een bleke maan talmt boven het stille meer.'), 'de': ('See im Mondschein', 'Ein voller Mond steht über dem stillen See.', 'Ein blasser Mond verweilt über dem stillen See.')}, 'mistlake': {'es': ('Luna en la bruma', 'La bruma se desliza sobre las colinas y ante la luna.', 'La bruma de la mañana se desliza sobre las colinas.'), 'pt': ('Lua na névoa', 'A névoa desliza sobre as colinas e diante da lua.', 'A névoa da manhã desliza sobre as colinas.'), 'it': ('Luna nella nebbia', 'La nebbia scivola sulle colline e davanti alla luna.', 'La nebbia del mattino scivola sulle colline.'), 'nl': ('Maan in de mist', 'Mist drijft over de heuvels en langs de maan.', 'De ochtendmist drijft over de heuvels.'), 'de': ('Mond im Nebel', 'Nebel zieht über die Hügel und am Mond vorbei.', 'Der Morgennebel zieht über die Hügel.')}, 'dusklake': {'es': ('Crepúsculo', 'La luz se ha puesto tras las colinas.'), 'pt': ('Crepúsculo', 'A luz se pôs atrás das colinas.'), 'it': ('Crepuscolo', 'La luce è tramontata dietro le colline.'), 'nl': ('Schemering', 'Het licht is achter de heuvels ondergegaan.'), 'de': ('Abenddämmerung', 'Das Licht ist hinter den Hügeln untergegangen.')}, 'lanternlake': {'es': ('Farol', 'Un farol de papel flota cerca de ti en el lago en calma.'), 'pt': ('Lanterna', 'Uma lanterna de papel flutua perto de você no lago calmo.'), 'it': ('Lanterna', 'Una lanterna di carta galleggia vicino a te sul lago immobile.'), 'nl': ('Lantaarn', 'Een papieren lantaarn drijft dicht bij je op het stille meer.'), 'de': ('Laterne', 'Eine Papierlaterne schwimmt nah bei dir auf dem stillen See.')}}.items():
    PLACES[_sid] = _d
SCENES = {'moonlake': {'es': 'Inspira cuando su luz crece y espira cuando se atenúa.', 'pt': 'Inspire quando sua luz cresce e expire quando ela diminui.', 'it': 'Inspira quando la sua luce cresce ed espira quando si affievolisce.', 'nl': 'Adem in als haar licht toeneemt en uit als het afneemt.', 'de': 'Atme ein, wenn sein Licht wächst, und aus, wenn es schwächer wird.'}, 'mistlake': {'es': 'Inspira cuando la luz crece y espira cuando se suaviza.', 'pt': 'Inspire quando a luz cresce e expire quando ela se suaviza.', 'it': 'Inspira quando la luce cresce ed espira quando si attenua.', 'nl': 'Adem in als het licht toeneemt en uit als het zachter wordt.', 'de': 'Atme ein, wenn das Licht wächst, und aus, wenn es sanfter wird.'}, 'dusklake': {'es': 'Inspira cuando su resplandor sube y espira cuando se apaga.', 'pt': 'Inspire quando seu brilho sobe e expire quando ele se apaga.', 'it': 'Inspira quando il suo bagliore sale ed espira quando svanisce.', 'nl': 'Adem in als de gloed opkomt en uit als hij vervaagt.', 'de': 'Atme ein, wenn sein Schein aufsteigt, und aus, wenn er verblasst.'}, 'lanternlake': {'es': 'Inspira cuando crece y espira cuando mengua.', 'pt': 'Inspire quando ela cresce e expire quando ela encolhe.', 'it': 'Inspira quando cresce ed espira quando si rimpicciolisce.', 'nl': 'Adem in als hij groeit en uit als hij krimpt.', 'de': 'Atme ein, wenn sie wächst, und aus, wenn sie schrumpft.'}}
for _c, _k in {'es': {'scenes': 'Escenas tranquilas', 'placeS': 'La escena tranquila', 'placesS': 'Elige una ciudad o una escena tranquila'}, 'pt': {'scenes': 'Cenas tranquilas', 'placeS': 'A cena tranquila', 'placesS': 'Escolha uma cidade ou uma cena tranquila'}, 'it': {'scenes': 'Scene tranquille', 'placeS': 'La scena tranquilla', 'placesS': 'Scegli una città o una scena tranquilla'}, 'nl': {'scenes': 'Stille taferelen', 'placeS': 'Het stille tafereel', 'placesS': 'Kies een stad of een stil tafereel'}, 'de': {'scenes': 'Stille Szenen', 'placeS': 'Die stille Szene', 'placesS': 'Wähle eine Stadt oder eine stille Szene'}}.items():
    WORDS[_c].update(_k)


def words(app, own=True):
    """every word of the screen in the five languages, for an app: {'es': {...}, ...} (own: with the screen's own keys and lines, as the
    apps that speak with Ingenium's words have them)"""
    out = {}
    for c in MORE:
        o = dict(WORDS[c])
        last = LAST[app][c]
        o.update(breathe=IN[c] + " " + last, stay=last, breatheNone=NONE[c] + " " + last)
        if not own:
            for k in ("name", "big", "back", "thought", "sound"):
                o.pop(k)
        out[c] = o
    return out
