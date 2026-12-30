# Carpe Diem's editions

Every build of Carpe Diem is made into every edition below, in the same session (the working rule "Every edition follows every build", CLAUDE.md). The release that makes a build writes each row's new build here. A row marked behind or waiting is not done.

| Edition | Where it lives | Devices | Build | Made by | Checked by |
| --- | --- | --- | --- | --- | --- |
| Full (the owner's own) | Carpe-Diem-Gift: `Mac project`, `Windows project`, `Fire tablet project`; its Releases | Mac, Windows, Fire and Android | 1121 (29 December 2026) | `source/carpe_diem_NNNN/cdNNNN.py`, `release.py notes.json gift` | the pass's tests |
| Full, for iPhone and iPad | Offline-ios `iphone-ipad/` | iPhone and iPad | 1121 (29 December 2026) | `release.py notes.json ios REPO FULL_PAGE.html` | the iPhone build |
| Public sample | Carpe-DIem-Demo `index.html` (a website) | web | 1121 (30 December 2026) | the full page with its record set to Public sample, then `source/evaluation/make_eval.py --copy CD-N8YDEU` | `source/evaluation/t_eval.js` |
| Committee demo | Carpe-Diem-Offline `index.html` (a website, sealed) | web | 1090, waiting for the access code from the owner | the full page with its record set to Committee demo, `make_eval.py --copy CD-G9DCXS`, then `lock_page.js` with the access code (never written into a repository) | `t_eval.js`, `t_lock.js` |
| Gift editions for named people | made by the owner in the app's Author Studio | — | as each was made | the Author Studio | — |
| The public sample carried by The Offline Project | Offline-project-forest `apps/carpe-diem.html` | (inside The Offline Project) | 1093, behind | the public sample copied in as its own step | The Offline Project's tests |
| The copies in Ingenium's app library | Ingenium `source/build/apps/builtin/cd.html.gz` and `apps/demos` | (inside Ingenium) | 1120 and 1093, behind | Ingenium's `apps/update_builtin.py`, `apps/demos/make_demos.py`, `make_cd_demo.py` | Ingenium's `build_page.py` |
