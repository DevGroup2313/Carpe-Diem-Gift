"""1099 · Open the Inbox stands up from its card, by Day and by Night: the thoughts panel, Ingenium 8.57's, whole.

The owner's words (17 December 2026), of Ingenium's Home by Night: "The "Open the inbox" button from the Thoughts popup panel is
way too flat on all of my apps (Ingenium, Carpe Diem, and so forth). I want you to fix that".

Carpe Diem 1098 carries Ingenium 8.56's thoughts panel byte for byte (pass 1094 made the two the same file). Ingenium 8.57's
changes only the keys: by Night the first key's edge was close to the card's own colour and its shadow tinted, so it lay flat.
It now has an edge of its own (--tc-acc-lip; Carpe Diem's night: #06131c), a black shadow by Night and a tinted one by Day, rises
under the pointer and presses down when pressed; on a returning thought's card the plain keys are raised too. Carpe Diem's Day
look keeps its own blue edge (--tc-acc-edge). The support module is unchanged."""
import os

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "shared", "thought_cloud.html")


def apply(p, full):
    if not full:
        raise SystemExit("p_thought99: made on the owner's edition only")
    tc = open(SRC, encoding="utf-8").read()
    if tc.endswith("\n"):
        tc = tc[:-1]
    if not tc.startswith('<style id="tc-css">') or not tc.endswith("</script>") or "--tc-acc-lip" not in tc:
        raise SystemExit("p_thought99: thought_cloud.html is not Ingenium 8.57's shared module")
    if p.s.count('<style id="tc-css">') != 1:
        raise SystemExit("p_thought99: tc-css not found once")
    i = p.s.find('<style id="tc-css">')
    j = p.s.find("</style>", i)
    k = p.s.find("<script", j)
    if p.s[j:k].strip() != "</style>":
        raise SystemExit("p_thought99: the thoughts panel's script does not follow its style")
    e = p.s.find("</script>", k) + len("</script>")
    if "ThoughtCloud" not in p.s[k:e] or "--tc-acc-lip" in p.s[i:e]:
        raise SystemExit("p_thought99: the panel found is not 1098's")
    p.s = p.s[:i] + tc + p.s[e:]
