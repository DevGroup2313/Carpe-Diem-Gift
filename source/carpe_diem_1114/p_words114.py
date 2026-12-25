"""1114: what the Guide and the guided tour say of the introduction door and of the size on this screen, in English and in French. The
door was called a small introduction, and the tour said that it floats above its card: it fills the window now. The Guide's card
The morning door has a line on the hourglass, and The top bar a line on Display's new row."""

DOOR_EN = ("When you first open Carpe Diem each day, a small introduction greets you by name, notes the season",
           "When you first open Carpe Diem each day, the introduction opens over the whole window, greets you by name, notes the season")
DOOR_FR = ("Quand vous ouvrez Carpe Diem chaque jour, une courte introduction vous accueille par votre nom, note la saison",
           "Quand vous ouvrez Carpe Diem chaque jour, l\u2019introduction s\u2019ouvre sur toute la fen\u00eatre, vous accueille par votre nom, note la saison")
GLASS = ("The hourglass", "A brass hourglass stands on two navy books beside the greeting, in daylight by day and in lamplight by night. Press it and it turns over.",
         "Le sablier", "Un sablier de laiton se dresse sur deux livres bleu marine, \u00e0 c\u00f4t\u00e9 du mot d\u2019accueil, \u00e0 la lumi\u00e8re du jour le jour et \u00e0 celle de la lampe la nuit. Appuyez dessus et il se retourne.")
SIZE = ("Size on this screen", "On a Mac, Display also sets how large Carpe Diem is drawn. Auto follows the window, larger on a large screen; or choose 100, 110, 125 or 150 per cent yourself. The choice is kept on that device.",
        "Taille sur cet \u00e9cran", "Sur un Mac, Affichage r\u00e8gle aussi la taille \u00e0 laquelle Carpe Diem est dessin\u00e9. Auto suit la fen\u00eatre, plus grand sur un grand \u00e9cran ; ou choisissez vous-m\u00eame 100, 110, 125 ou 150 pour cent. Le choix est gard\u00e9 sur cet appareil.")


def apply(p, full):
    if '"The hourglass"' in p.s or '"Size on this screen"' in p.s:
        raise SystemExit("words: already there")
    p.rep(DOOR_EN[0], DOOR_EN[1], 2)     # the card, and its French's key
    p.rep(DOOR_FR[0], DOOR_FR[1])
    p.rep('Tap the chosen sky again to let it go." }, { label: "The seal badge"',
          'Tap the chosen sky again to let it go." }, { label: "%s", body: "%s" }, { label: "The seal badge"' % GLASS[:2])
    p.rep('Tabula, Abacus and Imago included." }, { label: "Guide and About"',
          'Tabula, Abacus and Imago included." }, { label: "%s", body: "%s" }, { label: "Guide and About"' % SIZE[:2])
    key = '  "The Quiet Index": "L\u2019index tranquille",\n'
    p.rep(key, key + "".join('  "%s": "%s",\n  "%s": "%s",\n' % (w[0], w[2], w[1], w[3]) for w in (GLASS, SIZE)))
    # the tour's step is written twice: once with straight apostrophes (the badge), once with curly ones (the seal, which is the one shown)
    for who, a in (("the badge", "'"), ("the seal", "\u2019")):
        p.rep("%s has opened the morning door for us, floating above this card. From here you can change the day%ss shape or the sky whenever the day turns underneath you. It will" % (who, a),
              "%s has opened the morning door for us, over the whole window, behind this card. From here you can change the day%ss shape or the sky whenever the day turns underneath you, and the hourglass turns over when you press it. The door will" % (who, a))
    p.rep("le badge a rouvert pour nous la porte du matin, au-dessus de cette carte. D'ici, changez la forme du jour ou le ciel quand la journ\u00e9e tourne sous vos pas. Elle",
          "le badge a rouvert pour nous la porte du matin, sur toute la fen\u00eatre, derri\u00e8re cette carte. D'ici, changez la forme du jour ou le ciel quand la journ\u00e9e tourne sous vos pas, et le sablier se retourne quand on appuie dessus. La porte")
    p.rep("le sceau a ouvert pour nous la porte du matin, au-dessus de cette carte. D\u2019ici, changez la forme du jour ou le ciel quand la journ\u00e9e tourne sous vos pas. Elle",
          "le sceau a ouvert pour nous la porte du matin, sur toute la fen\u00eatre, derri\u00e8re cette carte. D\u2019ici, changez la forme du jour ou le ciel quand la journ\u00e9e tourne sous vos pas, et le sablier se retourne quand on appuie dessus. La porte")
