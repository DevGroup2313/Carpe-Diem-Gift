# Carpe Diem's editions

Every build of Carpe Diem is made into every edition below, in the same session (the working rule "Every edition follows every build", CLAUDE.md). The release that makes a build writes each row's new build here. A row marked behind or waiting is not done.

| Edition | Where it lives | Devices | Build | Made by | Checked by |
| --- | --- | --- | --- | --- | --- |
| Full (the owner's own) | Carpe-Diem-Gift: `Mac project`, `Windows project`, `Fire tablet project`; its Releases | Mac, Windows, Fire and Android | 1123 (1 January 2027) | `source/carpe_diem_NNNN/cdNNNN.py`, `release.py notes.json gift` | the pass's tests (`tests/t_vale1123.js`) |
| Full, for iPhone and iPad | Offline-ios `iphone-ipad/` | iPhone and iPad | 1123 (1 January 2027) | `release.py notes.json ios REPO FULL_PAGE.html` | the iPhone build |
| Public sample | Carpe-DIem-Demo `index.html` (a website); the owner's own website carpediemoffline.com is on her own web host (LiteSpeed), which GitHub does not reach: it served build 1075 on 30 December 2026, and she uploads each build's files there | web | 1123 (1 January 2027) in Carpe-DIem-Demo; 1075 on carpediemoffline.com, waiting for her upload | the full page with its record set to Public sample, then `source/evaluation/make_eval.py --copy CD-N8YDEU` | `source/evaluation/t_eval.js`, `tests/t_rooms1122.js` |
| Committee demo | Carpe-Diem-Offline `index.html` (a website) | web | 1123 (1 January 2027), open without an access code (the owner's words, 30 December 2026: "Please remove that access code since I don't even have it") | the full page with its record set to Committee demo, then `make_eval.py --copy CD-G9DCXS`; no lock | `t_eval.js`, `tests/t_rooms1122.js` |
| Gift editions for named people | made by the owner in the app's Author Studio | — | as each was made | the Author Studio | — |
| The committee demo carried by The Offline Project | Offline-project-forest `apps/carpe-diem.html` and `without-inkwell/apps/carpe-diem.html` | (inside The Offline Project) | 1122 (build 6, 30 December 2026); 1123 waits for The Offline Project 13 | the committee demo copied in as its own step (the owner's words: committee demos are the ones featured) | The Offline Project's `tabs/t_tabs.js` |
| The copies in Ingenium's app library | Ingenium `source/build/apps/builtin/cd.html.gz` and `apps/demos` | (inside Ingenium) | 1120 and 1093, behind: brought to 1122 at Ingenium's next release | Ingenium's `apps/update_builtin.py`, `apps/demos/make_demos.py`, `make_cd_demo.py` | Ingenium's `build_page.py` |
