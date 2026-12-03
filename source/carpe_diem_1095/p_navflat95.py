"""1095 · the side bar's keys lie flat at rest, as Ingenium's and Phaistos's rows do.

The owner's words (3 December 2026): "Please also remove all of the raised popped out 3D button at rest look from Carpe Diem
and the Forge's side navigation bars to match Ingenium's and Phaistos displays better."

Read on 3 December 2026 in the pages themselves (each rule that matches a key, by day, by night, in Folio and in Folio by
night). By day the keys were already flat at rest. By night every key stood as a dark raised card (cd-chunk4-fixes), and in
Folio every key was a raised paper card with a white face (cd-chunk4-fixes and cd-polish-1048), the chosen one too.
Ingenium 8.30 and Phaistos draw their side bar as flat rows in every theme: at rest nothing but the word, under the pointer
a soft tint of the accent (6 per cent) and a lift of one pixel with no shadow, the chosen row in the accent's colour and
weight with its mark beside it.

Now Carpe Diem's keys are the same in every look: flat at rest; under the pointer the same soft tint (Carpe Diem's blue by
day, its night blue by night, the Folio gold in Folio) and one pixel up, no shadow; pressed, they settle back. The chosen
key keeps Carpe Diem's own mark on the rail at the bar's left and its blue, bold word. On a narrow window the chosen key
keeps its tint, as before. Minimal motion and the system's reduced motion keep the keys still. The rules carry the weight
of an id (body:not(#cdnf95)), over the older ones that raised the keys."""

CSS = r"""<style id="cd-1095-navflat">
/* 1095 · the side bar's keys lie flat at rest, as Ingenium's and Phaistos's rows do (her words, 3 December 2026) */
html body:not(#cdnf95) .nav-bar .nav-btn,
html body:not(#cdnf95) .nav-bar .nav-btn.nav-btn{box-shadow:none !important;background:transparent !important;background-image:none !important;
  transition:transform .14s cubic-bezier(.34,1.35,.64,1),background-color .14s ease,color .14s ease !important}
html body:not(#cdnf95) .nav-bar .nav-btn.nav-btn:hover{background:rgba(27,107,147,.06) !important;background-image:none !important;box-shadow:none !important;transform:translateY(-1px) !important}
html body[data-theme="night"]:not(#cdnf95) .nav-bar .nav-btn.nav-btn:hover{background:rgba(91,174,219,.08) !important}
html body.mode-folio:not(#cdnf95) .nav-bar .nav-btn.nav-btn:hover{background:rgba(176,131,47,.08) !important}
html body:not(#cdnf95) .nav-bar .nav-btn.nav-btn:active{transform:translateY(0) scale(.985) !important;box-shadow:none !important;transition-duration:.05s !important}
html body:not(#cdnf95) .nav-bar .nav-btn.nav-btn.active,
html body:not(#cdnf95) .nav-bar .nav-btn.nav-btn.active:hover{background:transparent !important;box-shadow:none !important}
@media (max-width:980px){
  html body.nav-side:not(#cdnf95) .nav-bar .nav-btn.nav-btn.active{background:rgba(27,107,147,.12) !important}
  html body.nav-side[data-theme="night"]:not(#cdnf95) .nav-bar .nav-btn.nav-btn.active{background:rgba(91,174,219,.14) !important}
  html body.mode-folio.nav-side:not(#cdnf95) .nav-bar .nav-btn.nav-btn.active{background:rgba(176,131,47,.16) !important}
}
html body[data-motion="minimal"]:not(#cdnf95) .nav-bar .nav-btn.nav-btn,
html body[data-motion="minimal"]:not(#cdnf95) .nav-bar .nav-btn.nav-btn:hover,
html body[data-motion="minimal"]:not(#cdnf95) .nav-bar .nav-btn.nav-btn:active{transform:none !important;transition:none !important}
@media (prefers-reduced-motion:reduce){
  html body:not(#cdnf95) .nav-bar .nav-btn.nav-btn:hover,
  html body:not(#cdnf95) .nav-bar .nav-btn.nav-btn:active{transform:none !important}
}
</style>"""


def apply(p, full):
    if 'id="cd-1095-navflat"' in p.s:
        raise SystemExit("p_navflat95: already applied")
    p.before_body_end(CSS)
