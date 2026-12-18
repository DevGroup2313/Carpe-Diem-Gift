# Carpe Diem 1099

Copyright (c) 2026 Yannie D. Forest. All rights reserved.

Build 1099 is made from build 1098 by `cd1099.py IN_1098.html OUT.html`, for the owner's full edition, and written into
the repositories by `release.py` (`notes.json`).

The owner's words (17 December 2026): "The "Open the inbox" button from the Thoughts popup panel is way too flat on all of
my apps (Ingenium, Carpe Diem, and so forth). I want you to fix that".

* `p_thought99.py`: **the thoughts panel, Ingenium 8.57's, whole** (`shared/thought_cloud.html`). Build 1098 carried
  Ingenium 8.56's file byte for byte; 8.57's changes only the keys. The first key on a card (Open the Inbox) has an edge
  of its own (`--tc-acc-lip`, Carpe Diem's night: #06131c), a black shadow by Night and a tinted one by Day, rises under
  the pointer and presses down when pressed; on a returning thought's card the plain keys are raised too.
* `p_remind99.py`: **Carpe Diem's own reminder card** (pass 1060, `cd-1060-reminder-card`) set its keys with rules that
  win over the shared panel's: Open the Inbox was a flat #1B6B93 block with a 2 px edge, Not now a white chip. The card
  stays as it is (#eaf3f9 by Day, #d9e8f1 by Night); its keys are now raised. By Day: Open the Inbox in a blue gradient on
  a #0f4560 edge with a blue-grey shadow, Not now in white on a #b9d5e6 edge. By Night: the same faces on darker edges
  (#082c3e and #9fbfd3) with black shadows. Both rise under the pointer (2 px and 1 px) and press down; still motion
  (the panel's `data-tc-still`, or the system's reduced motion) keeps them from moving.
* `p_builders.py`: the install kits carry build 1099.

Test: the reminder card shot by Day and by Night, 1098 against 1099 and under the pointer (the shared panel's style and
Carpe Diem's card style taken from each page); both pages opened whole in Chromium with no page errors, the 💭 key and
the panel present.
