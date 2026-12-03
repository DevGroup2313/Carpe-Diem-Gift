"""1094 · the thoughts panel and the support module, Ingenium's own, whole.

The owner's words (3 December 2026): "the thought bubble panel has massively regressed and I am pissed and I hate this colourful
flat weird looking thing that is currently there, I was very clear that I want full and absolute parity with Ingenium's thought
bubble panel and system."

Carpe Diem and Ingenium carry the same two shared modules, each copied whole into each app: the thoughts panel (ThoughtCloud,
build/thoughts/thought_cloud.html in Ingenium's sources, dressed per app by data-tc-app: "ingenium", "forge" or "cd") and the
support module (SupportCore, build/thoughts/support_core.html: steps, time you can see, the Inbox's sheet, the gentle notices).
Carpe Diem's copies were older than Ingenium 8.30's, read side by side on 3 December 2026:
- the thoughts panel: the 💭's little number in its own gradient; keys' shadows; a thought kept only when it changed; the
  reminder card's look, which an app can give (reminders()), and the guards that keep a card's words as words;
- the support module: Break it down now reads the task (each part, its doing word and what it is about) and offers 3 to 6 steps
  that name it; a task may be 2,000 characters and a step 2,400, and 400 tasks are kept (40 before); the gentle notices can be
  dressed as an app's reminder card; a toast that should not move keeps still.
Both are now Ingenium 8.30's files, byte for byte, in the place of the old copies, so the panel and its system are the same
code in both apps; Carpe Diem's own dress (data-tc-app="cd", its blue and its night) is part of the shared file. What Carpe
Diem hands each module (its 💭 key, its Inbox, its words, its Focus page) is unchanged."""
import os

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "shared")


def _read(name):
    t = open(os.path.join(SRC, name), encoding="utf-8").read()
    if t.endswith("\n"):
        t = t[:-1]
    return t


def apply(p, full):
    if not full:
        raise SystemExit("p_thought94: made on the owner's edition only")
    tc, sc = _read("thought_cloud.html"), _read("support_core.html")
    if not tc.startswith('<style id="tc-css">') or not tc.endswith("</script>"):
        raise SystemExit("p_thought94: thought_cloud.html is not the shared module")
    if not sc.startswith('<style id="sc-css">') or not sc.endswith("</script>"):
        raise SystemExit("p_thought94: support_core.html is not the shared module")
    if "reminders:reminders" not in sc or "dressRemind" not in tc:
        raise SystemExit("p_thought94: the shared modules are older than Ingenium 8.30")
    # the thoughts panel: its style and the script that follows it
    i = p.s.find('<style id="tc-css">')
    if i < 0 or p.s.count('<style id="tc-css">') != 1:
        raise SystemExit("p_thought94: tc-css not found once")
    j = p.s.find("</style>", i)
    k = p.s.find("<script", j)
    if p.s[j:k].strip() != "</style>":
        raise SystemExit("p_thought94: the thoughts panel's script does not follow its style")
    e = p.s.find("</script>", k) + len("</script>")
    if "ThoughtCloud" not in p.s[k:e]:
        raise SystemExit("p_thought94: the script after tc-css is not ThoughtCloud")
    p.s = p.s[:i] + tc + p.s[e:]
    # the support module: its style and its core script
    i = p.s.find('<style id="sc-css">')
    if i < 0 or p.s.count('<style id="sc-css">') != 1:
        raise SystemExit("p_thought94: sc-css not found once")
    k = p.s.find('<script id="sc-core">', i)
    if k < 0 or p.s[p.s.find("</style>", i):k].strip() != "</style>":
        raise SystemExit("p_thought94: sc-core does not follow sc-css")
    e = p.s.find("</script>", k) + len("</script>")
    if "SupportCore" not in p.s[k:e]:
        raise SystemExit("p_thought94: sc-core is not SupportCore")
    p.s = p.s[:i] + sc + p.s[e:]
