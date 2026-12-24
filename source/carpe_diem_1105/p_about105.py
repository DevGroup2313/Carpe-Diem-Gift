"""1105 · one sentence of the About panel made true again, in the owner's own words.

Build 1104 restored the About panel as the owner wrote it before build 1060. Its opening paragraph said "There are no
notifications, no accounts, and nothing to sign in to". Two things in the app had come to qualify that sentence: the Reminders
panel's Desktop alerts (off until turned on; a browser that cannot show them says so and offers no key), and since build 1086 a
sign-in of the owner's own choosing, with a user name and a password, that seals on the device everything Carpe Diem keeps there
("Protect this copy with a sign-in"; off until turned on). Asked whether to keep the sentence as written or adjust it, the owner
answered (24 December 2026): "Adjust that sentence".

So the sentence keeps the owner's words and order and gains two conditions, in English and in French: no notifications unless
you turn on desktop alerts, and nothing to sign in to unless you choose to protect your copy with a password of your own. The
words "no accounts" stay: the sign-in belongs to this copy alone and is no account with anyone. Nothing else in the panel
changes; the pass checks the panel's code (openAbout) before and after by its fingerprint.

The French and English are JavaScript string slices exactly as the page writes them (the French with its accents as \\u
escapes, as the rest of that paragraph has them)."""
import hashlib

BEFORE = "a56c7d496ec2e68648b6bcafc5266ae30e32f008ecb1ce2943665029c6940415"   # SHA-256 of openAbout in build 1104 (build 1059's)
AFTER = "314bdac8205b1213e337367cb6060947f5028c66c1db02a2ce2d8300eebb1896"    # SHA-256 of openAbout after this pass

SENTENCES = [
    # English
    ("There are no notifications, no accounts, and nothing to sign in to; the app runs entirely on your own device and keeps "
     "your work with you.",
     "There are no notifications unless you turn on desktop alerts, no accounts, and nothing to sign in to unless you choose to "
     "protect your copy with a password of your own; the app runs entirely on your own device and keeps your work with you."),
    # French
    (r"Aucune notification, aucun compte, aucune connexion; l'application fonctionne enti\u00e8rement sur votre appareil et "
     r"garde votre travail avec vous.",
     r"Aucune notification, sauf si vous activez les alertes de bureau, aucun compte, et aucune connexion, sauf si vous "
     r"choisissez de prot\u00e9ger votre exemplaire par un mot de passe bien \u00e0 vous; l'application fonctionne "
     r"enti\u00e8rement sur votre appareil et garde votre travail avec vous."),
]


def apply(p, full):
    a = p.s.find("function openAbout() {")
    if a < 0 or p.s.count("function openAbout() {") != 1:
        raise SystemExit("About: openAbout not found once")
    b = p.s.find("\nfunction ", a + 20)
    src = p.s[a:b]
    if hashlib.sha256(src.encode("utf-8")).hexdigest() != BEFORE:
        raise SystemExit("About: openAbout is not the panel of build 1104")
    for old, new in SENTENCES:
        if p.s.count(old) != 1 or src.count(old) != 1:
            raise SystemExit("About: %r is not found once, in the panel alone" % old[:60])
        src = src.replace(old, new)
    got = hashlib.sha256(src.encode("utf-8")).hexdigest()
    if AFTER and got != AFTER:
        raise SystemExit("About: the panel after this pass is not the one checked (%s)" % got[:16])
    p.s = p.s[:a] + src + p.s[b:]
    print("    About: the opening sentence adjusted, in English and in French; openAbout %s" % got[:16])
