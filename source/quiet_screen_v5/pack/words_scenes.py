"""The four simple scenes' words in Spanish, Portuguese (as in Brazil), Italian, Dutch and German (26 December 2026), to be joined to
words_more.py when the scenes are released (English, French and Haitian Creole stand in places50.py). The reader is spoken to as in the
rest of the app: tú, você, tu, je, du.

Each scene: its name, the line said about it, its own line by day (None: the same), and its breathing words."""

SCENES = {
    "moonlake": dict(
        es=("Lago bajo la luna", "La luna llena brilla sobre el lago en calma.", "Una luna pálida se demora sobre el lago en calma.", "Inspira cuando su luz crece y espira cuando se atenúa."),
        pt=("Lago ao luar", "A lua cheia paira sobre o lago tranquilo.", "Uma lua pálida se demora sobre o lago tranquilo.", "Inspire quando sua luz cresce e expire quando ela diminui."),
        it=("Lago al chiaro di luna", "La luna piena veglia sul lago tranquillo.", "Una luna pallida indugia sul lago tranquillo.", "Inspira quando la sua luce cresce ed espira quando si affievolisce."),
        nl=("Meer in het maanlicht", "Een volle maan staat boven het stille meer.", "Een bleke maan talmt boven het stille meer.", "Adem in als haar licht toeneemt en uit als het afneemt."),
        de=("See im Mondschein", "Ein voller Mond steht über dem stillen See.", "Ein blasser Mond verweilt über dem stillen See.", "Atme ein, wenn sein Licht wächst, und aus, wenn es schwächer wird.")),
    "mistlake": dict(
        es=("Luna en la bruma", "La bruma se desliza sobre las colinas y ante la luna.", "La bruma de la mañana se desliza sobre las colinas.", "Inspira cuando la luz crece y espira cuando se suaviza."),
        pt=("Lua na névoa", "A névoa desliza sobre as colinas e diante da lua.", "A névoa da manhã desliza sobre as colinas.", "Inspire quando a luz cresce e expire quando ela se suaviza."),
        it=("Luna nella nebbia", "La nebbia scivola sulle colline e davanti alla luna.", "La nebbia del mattino scivola sulle colline.", "Inspira quando la luce cresce ed espira quando si attenua."),
        nl=("Maan in de mist", "Mist drijft over de heuvels en langs de maan.", "De ochtendmist drijft over de heuvels.", "Adem in als het licht toeneemt en uit als het zachter wordt."),
        de=("Mond im Nebel", "Nebel zieht über die Hügel und am Mond vorbei.", "Der Morgennebel zieht über die Hügel.", "Atme ein, wenn das Licht wächst, und aus, wenn es sanfter wird.")),
    "dusklake": dict(
        es=("Crepúsculo", "La luz se ha puesto tras las colinas.", None, "Inspira cuando su resplandor sube y espira cuando se apaga."),
        pt=("Crepúsculo", "A luz se pôs atrás das colinas.", None, "Inspire quando seu brilho sobe e expire quando ele se apaga."),
        it=("Crepuscolo", "La luce è tramontata dietro le colline.", None, "Inspira quando il suo bagliore sale ed espira quando svanisce."),
        nl=("Schemering", "Het licht is achter de heuvels ondergegaan.", None, "Adem in als de gloed opkomt en uit als hij vervaagt."),
        de=("Abenddämmerung", "Das Licht ist hinter den Hügeln untergegangen.", None, "Atme ein, wenn sein Schein aufsteigt, und aus, wenn er verblasst.")),
    "lanternlake": dict(
        es=("Farol", "Un farol de papel flota cerca de ti en el lago en calma.", None, "Inspira cuando crece y espira cuando mengua."),
        pt=("Lanterna", "Uma lanterna de papel flutua perto de você no lago calmo.", None, "Inspire quando ela cresce e expire quando ela encolhe."),
        it=("Lanterna", "Una lanterna di carta galleggia vicino a te sul lago immobile.", None, "Inspira quando cresce ed espira quando si rimpicciolisce."),
        nl=("Lantaarn", "Een papieren lantaarn drijft dicht bij je op het stille meer.", None, "Adem in als hij groeit en uit als hij krimpt."),
        de=("Laterne", "Eine Papierlaterne schwimmt nah bei dir auf dem stillen See.", None, "Atme ein, wenn sie wächst, und aus, wenn sie schrumpft.")),
}
# the list's small heading, the place key's name, and what the key does
KEYS = dict(
    es=dict(scenes="Escenas tranquilas", placeS="La escena tranquila", placesS="Elige una ciudad o una escena tranquila"),
    pt=dict(scenes="Cenas tranquilas", placeS="A cena tranquila", placesS="Escolha uma cidade ou uma cena tranquila"),
    it=dict(scenes="Scene tranquille", placeS="La scena tranquilla", placesS="Scegli una città o una scena tranquilla"),
    nl=dict(scenes="Stille taferelen", placeS="Het stille tafereel", placesS="Kies een stad of een stil tafereel"),
    de=dict(scenes="Stille Szenen", placeS="Die stille Szene", placesS="Wähle eine Stadt oder eine stille Szene"),
)
