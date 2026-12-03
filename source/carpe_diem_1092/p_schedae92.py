"""1092 · the Schedae panel in the design of Ingenium's, in Carpe Diem's own colours.

The owner's words (28 November 2026): "make the Tabula and Imago apps buttons smaller and the exact same size as their default
shapes from Magister's dock"; asked whether she meant Carpe Diem's own Schedae panel: "Yes ... Please make the changes there
too"; then, shown the panel with the two keys at the dock's size: "Actually it looks weird now, please give it the same design
as the Schedae panel from Ingenium and the rest of my other apps instead."

Ingenium's panel is as she made it there (Ingenium 7.33, 17 November 2026: "Please remove the arrows to Tabula and Abacus
buttons that are directly under the Schedae title on the panel"; "Bring the old look back with the gold jewelled new note button
and the glossy look"), and Clavis's notes card follows it: the title and a jewelled New note; no app keys under the title; the
search; and each note, its paper's dot and its first words, then Pin, Send to Tabula and, apart at the right, Delete, raised
keys that rise into place one after another and lift three pixels under the pointer. Carpe Diem's panel is now the same:
- the two keys under the title (Tabula and Imago) are taken away; Tabula and Imago stay a press away on Magister's dock and
  every studio's bar, and a note still goes to Tabula with its own key;
- New note is a jewelled stone, Carpe Diem's own gold stone (the one its painter keeps for the curriculum's workspace key),
  with the gold rim, the depth, the lift and the sparkle of the dock's stones;
- Pin and Send to Tabula ("To Tabula" before, as Ingenium's) are Ingenium's glossy raised keys in Carpe Diem's blue wash, and
  Delete the same key with no wash, in Carpe Diem's quiet ink (Carpe Diem has never put red on it), at the right;
- the Guide's and the tour's words that showed the two keys say what the panel holds now, in English and in French.
What each key does is unchanged.

In the owner's edition and the public sample (whose script is made compact, so the same edits are made by their pattern). The
committee demonstration is sealed with its access code, which no repository holds."""
import base64
import re

# the dock's sparkle: a small white four-pointed star (the same drawing as the stones' own, cd-jewel-css)
STAR = "data:image/svg+xml;base64," + base64.b64encode(
    b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path d="M12 0 L13.3 10.7 L24 12 L13.3 13.3 L12 24 '
    b'L10.7 13.3 L0 12 L10.7 10.7 Z" fill="#fff"/></svg>').decode()

CSS = """<style id="cd-1092-schedae">
/* 1092 · the Schedae panel in the design of Ingenium's (the owner's words, 28 November 2026): see source/carpe_diem_1092 */
.cd-sch-new{flex:0 0 auto;position:relative;isolation:isolate;overflow:hidden;box-sizing:border-box;height:26px;padding:0 14px;
  display:inline-flex;align-items:center;justify-content:center;cursor:pointer;border-radius:8px !important;
  background-color:transparent;background-image:url("GOLD") !important;background-size:100% 100% !important;background-repeat:no-repeat !important;
  border:1px solid #bd9a52 !important;color:#fff;font:600 12px/1 Georgia,"Iowan Old Style","Times New Roman",serif;letter-spacing:.02em;
  text-shadow:0 1px 0 rgba(0,0,0,.55),0 -1px 0 rgba(255,255,255,.14),0 2px 3px rgba(0,0,0,.4);
  box-shadow:inset 0 1px 0 rgba(255,255,255,.24),0 1px 0 rgba(12,18,26,.55),0 3px 4px rgba(12,18,26,.4),0 7px 11px rgba(12,18,26,.28),
    0 13px 20px rgba(12,18,26,.2),0 22px 34px rgba(12,18,26,.12) !important;
  transition:transform .09s cubic-bezier(.34,1.3,.64,1),box-shadow .09s ease,filter .12s ease;transform:none}
body[data-theme="night"] .cd-sch-new{box-shadow:inset 0 1px 0 rgba(255,255,255,.14),0 1px 0 rgba(0,0,0,.7),0 2px 3px rgba(0,0,0,.55),
  0 5px 8px rgba(0,0,0,.45),0 10px 16px rgba(0,0,0,.32) !important}
.cd-sch-new:hover{transform:translateY(-4px);filter:brightness(1.08)}
.cd-sch-new:active{transform:translateY(0);transition-duration:.04s;
  box-shadow:inset 0 0 0 1px rgba(198,166,104,.5),inset 0 3px 8px rgba(0,0,0,.55),inset 0 -1px 0 rgba(255,255,255,.12),0 1px 1px rgba(12,18,26,.4) !important}
.cd-sch-new:focus-visible{outline:2px solid var(--accent);outline-offset:3px}
.cd-sch-new::before{content:"";position:absolute;inset:0;pointer-events:none;z-index:2;border-radius:inherit;
  background-image:url("STAR"),url("STAR"),url("STAR"),url("STAR"),url("STAR"),url("STAR");background-repeat:no-repeat;
  background-position:7% 16%,93% 16%,7% 84%,93% 84%,50% 4%,50% 96%;background-size:0 0,0 0,0 0,0 0,0 0,0 0;
  filter:drop-shadow(0 0 2px rgba(255,255,255,1)) drop-shadow(0 0 6px rgba(255,255,255,.95)) drop-shadow(0 0 12px rgba(255,250,232,.8)) drop-shadow(0 0 24px rgba(226,190,112,.7));
  animation:cdGlitter 9.6s linear 4.2s infinite}
body[data-motion="calm"] .cd-sch-new::before{opacity:.55;animation:cdGlitter 15s linear 4.2s infinite}
body[data-motion="minimal"] .cd-sch-new::before{animation:none;background-size:0 0;opacity:0}
/* Pin, Send to Tabula and Delete: Ingenium's raised keys in Carpe Diem's blue wash */
.cd-sch-btn{box-sizing:border-box;font:600 11px/1.2 var(--cd-ui,-apple-system,"Segoe UI",system-ui,sans-serif);padding:4px 9px;border-radius:7px;cursor:pointer;
  border:.5px solid var(--accent-soft);background:var(--accent-soft);color:var(--accent);
  box-shadow:inset 0 1.5px 0 rgba(255,255,255,.95),inset 0 -3px 5px rgba(16,42,58,.16),0 1px 1px rgba(16,42,58,.3),0 3px 4px rgba(16,42,58,.24),
    0 6px 9px rgba(16,42,58,.18),0 12px 20px rgba(16,42,58,.12);
  transition:transform .09s cubic-bezier(.34,1.3,.64,1),box-shadow .09s ease,filter .12s ease,background .14s ease;
  animation:cdSchIn .22s cubic-bezier(.2,.9,.3,1.25) backwards}
.cd-sch-btn:hover{transform:translateY(-3px);box-shadow:inset 0 1.5px 0 #fff,0 3px 4px rgba(16,42,58,.24),0 9px 16px rgba(16,42,58,.18),0 18px 32px rgba(16,42,58,.13)}
.cd-sch-btn:active{transform:translateY(1px);transition-duration:.04s;box-shadow:inset 0 2px 5px rgba(16,42,58,.3),inset 0 -1px 0 rgba(255,255,255,.2)}
.cd-sch-btn:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.cd-sch-btn.del{margin-left:auto;background:transparent;color:var(--text-secondary);border-color:var(--hairline)}
body[data-theme="night"] .cd-sch-btn{background:rgba(91,174,219,.14);color:#cfe4f2;border-color:rgba(91,174,219,.3);
  box-shadow:inset 0 1.5px 0 rgba(255,255,255,.16),inset 0 -3px 5px rgba(0,0,0,.45),0 1px 1px rgba(0,0,0,.65),0 3px 4px rgba(0,0,0,.55),0 6px 9px rgba(0,0,0,.45),0 12px 20px rgba(0,0,0,.32)}
body[data-theme="night"] .cd-sch-btn:hover{box-shadow:inset 0 1.5px 0 rgba(255,255,255,.2),0 3px 4px rgba(0,0,0,.6),0 9px 16px rgba(0,0,0,.5),0 18px 32px rgba(0,0,0,.38)}
body[data-theme="night"] .cd-sch-btn:active{box-shadow:inset 0 2px 5px rgba(0,0,0,.55)}
body[data-theme="night"] .cd-sch-btn.del{background:transparent;color:var(--text-secondary);border-color:var(--hairline)}
@keyframes cdSchIn{from{opacity:0;transform:translateY(5px) scale(.94)}}
body[data-motion="minimal"] .cd-sch-btn{animation:none}
body[data-motion="minimal"] .cd-sch-btn:hover,body[data-motion="minimal"] .cd-sch-new:hover{transform:none}
</style>"""

# the owner's edition, as written
FULL = [
    ('''  const add = el("button", { "data-cd-lift": "1", class: "btn btn-primary btn-sm", text: tr("sn.new", "New note") });''',
     '''  // 1092: New note is a jewelled stone, Carpe Diem's gold (the owner's words, 28 November 2026: Ingenium's panel's design)
  const add = el("button", { class: "cd-sch-new", text: tr("sn.new", "New note") });'''),
    ('''  const goRow = el("div", { style: { display: "flex", gap: "6px", marginBottom: "8px" } });
  const goT = el("button", { class: "tabula-btn", style: { flex: "1" }, text: "Tabula" });
  goT.onclick = () => { back.remove(); openExt("tabula"); };
  const goA = el("button", { class: "imago-btn", style: { flex: "1" }, text: "Imago" });
  goA.onclick = () => { back.remove(); openExt("slides"); };
  goRow.appendChild(goT); goRow.appendChild(goA); panel.appendChild(goRow);
''',
     '''  // 1092: no app keys under the title, as in Ingenium's panel; Tabula and Imago stay on Magister's dock and every studio's bar
'''),
    ('''    const pin = el("button", { class: "btn btn-soft btn-xs", text: n.pinned ? "Unpin" : "Pin" });''',
     '''    const pin = el("button", { class: "cd-sch-btn", text: n.pinned ? "Unpin" : "Pin" });'''),
    ('''    const sv = el("button", { class: "btn btn-soft btn-xs", text: tr("sn.toNotebook", "To Tabula") });
    sv.onclick = () => { stickyToNotebook(n.id); sv.textContent = tr("sn.opening", "Opening \\u2713"); setTimeout(() => { sv.textContent = tr("sn.toNotebook", "To Tabula"); }, 1200); };
    const dl = el("button", { class: "btn btn-ghost btn-xs", style: { marginLeft: "auto" }, text: tr("ui.delete", "Delete") });''',
     '''    const sv = el("button", { class: "cd-sch-btn", text: tr("sn.sendTabula", "Send to Tabula") });
    sv.onclick = () => { stickyToNotebook(n.id); sv.textContent = tr("sn.opening", "Opening \\u2713"); setTimeout(() => { sv.textContent = tr("sn.sendTabula", "Send to Tabula"); }, 1200); };
    const dl = el("button", { class: "cd-sch-btn del", text: tr("ui.delete", "Delete") });'''),
]
# the public sample, made compact: the same lines with one-letter names
SMALL = [
    (r'el\("button",\{"data-cd-lift":"1",class:"btn btn-primary btn-sm",text:tr\("sn\.new","New note"\)\}\)',
     'el("button",{class:"cd-sch-new",text:tr("sn.new","New note")})'),
    (r'const (\w+)=el\("div",\{style:\{display:"flex",gap:"6px",marginBottom:"8px"\}\}\);const (\w+)=el\("button",\{class:"tabula-btn",style:\{flex:"1"\},text:"Tabula"\}\);'
     r'\2\.onclick=\(\)=>\{\w+\.remove\(\);openExt\("tabula"\)\};const (\w+)=el\("button",\{class:"imago-btn",style:\{flex:"1"\},text:"Imago"\}\);'
     r'\3\.onclick=\(\)=>\{\w+\.remove\(\);openExt\("slides"\)\};\1\.appendChild\(\2\);\1\.appendChild\(\3\);\w+\.appendChild\(\1\);', ''),
    (r'el\("button",\{class:"btn btn-soft btn-xs",text:(\w+)\.pinned\?"Unpin":"Pin"\}\)', r'el("button",{class:"cd-sch-btn",text:\1.pinned?"Unpin":"Pin"})'),
    (r'el\("button",\{class:"btn btn-soft btn-xs",text:tr\("sn\.toNotebook","To Tabula"\)\}\)(;\w+\.onclick=\(\)=>\{stickyToNotebook\(\w+\.id\);\w+\.textContent=tr\("sn\.opening","Opening ✓"\);setTimeout\(\(\(\)=>\{\w+\.textContent=)tr\("sn\.toNotebook","To Tabula"\)',
     r'el("button",{class:"cd-sch-btn",text:tr("sn.sendTabula","Send to Tabula")})\1tr("sn.sendTabula","Send to Tabula")'),
    (r'el\("button",\{class:"btn btn-ghost btn-xs",style:\{marginLeft:"auto"\},text:tr\("ui\.delete","Delete"\)\}\)(;\w+\.onclick=\(\)=>\{deleteSticky\(\w+\.id\)\})',
     r'el("button",{class:"cd-sch-btn del",text:tr("ui.delete","Delete")})\1'),
]
# the Guide's and the tour's words that showed the two keys (in both editions; one French line is written with escapes in the owner's)
WORDS = [
    ("and Schedae keeps a shortcut to Tabula and Imago at the head of its panel.",
     "and each note in Schedae goes on to Tabula with its own Send to Tabula.", 2),
    ("At the top is a New note button and two quick shortcuts side by side: one to Tabula for writing, one to Imago for slides. Below them, a search box and every note you have saved.",
     "At the top is a New note button, and below it a search box and every note you have saved, each with its keys to pin it, send it to Tabula or delete it.", 1),
    ("En haut, un bouton Nouvelle note et deux raccourcis côte à côte : un vers Tabula pour l’écriture, un vers Imago pour les diapositives. En dessous, une recherche et toutes les notes que vous avez gardées.",
     "En haut, un bouton Nouvelle note ; en dessous, une recherche et toutes les notes que vous avez gardées, chacune avec ses touches pour l’épingler, l’envoyer vers Tabula ou la supprimer.", 1),
]
FR_PLAIN = "et Schedae garde en tête de son panneau un raccourci vers Tabula et vers Imago."
FR_ESC = "et Schedae garde en t\\u00eate de son panneau un raccourci vers Tabula et vers Imago."
FR_NEW = "et chaque note de Schedae passe dans Tabula par son propre Envoyer vers Tabula."


def body_of(s, name):
    """The text of a function, from its name to its closing brace (strings, template strings and comments skipped)."""
    i = s.find("function " + name)
    if i < 0 or s.find("function " + name, i + 1) >= 0:
        raise SystemExit("function %s not found once" % name)
    k, depth, q = s.index("{", i), 0, None
    while k < len(s):
        c = s[k]
        if q:
            if c == "\\":
                k += 2
                continue
            if c == q:
                q = None
        elif c in "\"'`":
            q = c
        elif s.startswith("//", k):
            k = s.find("\n", k)
            continue
        elif s.startswith("/*", k):
            k = s.find("*/", k) + 2
            continue
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return s[i:k + 1]
        k += 1
    raise SystemExit("function %s has no end" % name)


def gold(p):
    ms = re.findall(r'["\']curric-ws-btn["\']\s*:\s*["\'](data:image/svg\+xml;base64,[A-Za-z0-9+/=]+)["\']', p.s)
    if len(set(ms)) != 1:
        raise SystemExit("%s: Carpe Diem's gold stone was not found once in its painter (%d)" % (p.label, len(ms)))
    return ms[0]


def apply(p, full):
    css = CSS.replace("GOLD", gold(p)).replace("STAR", STAR)
    if full:
        for old, new in FULL:
            p.rep(old, new, where="core")
    else:
        for pat, new in SMALL:
            p.resub(pat, new)
    for old, new, n in WORDS:
        p.rep(old, new, count=n)
    k = p.s.count(FR_PLAIN) + p.s.count(FR_ESC)
    if k != 2:
        raise SystemExit("%s: the French line on the two keys found %d times, 2 expected" % (p.label, k))
    p.s = p.s.replace(FR_PLAIN, FR_NEW).replace(FR_ESC, FR_NEW)
    if "cd-1092-schedae" in p.s:
        raise SystemExit("%s: 1092's panel styles are already in" % p.label)
    p.before_body_end(css)
    # nothing of the two keys, nor of the old New note and row keys, is left in the panel
    body = body_of(p.s, "openStickyPanel")
    for gone in ("tabula-btn", "imago-btn", "btn-primary", "btn-soft", "btn-ghost", "sn.toNotebook"):
        if gone in body:
            raise SystemExit("%s: the panel still holds %s" % (p.label, gone))
    for kept in ("cd-sch-new", "cd-sch-btn del", "sn.sendTabula", "stickyToNotebook", "deleteSticky", "toggleStickyPin", "newStickyNote"):
        if kept not in body:
            raise SystemExit("%s: the panel lost %s" % (p.label, kept))
