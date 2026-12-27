# How Carpe Diem is built (since 27 December 2026)

CARPE DIEM  |  Copyright (c) 2026 Yannie D. Forest. All rights reserved. NO LICENCE IS GRANTED.

The owner's rule of 27 December 2026: "I want my apps to not have any dependencies on any other apps, not even the ones that I make.
Everything should always be optional and the apps be self sustained." So Carpe Diem is built from its own repositories alone, and
this folder holds what makes it.

## The page is Carpe Diem's source

The page as released is Carpe Diem. A change is a pass on it: `carpe_diem_NNNN/cdNNNN.py` reads the page as released and writes
the next one, with the parts it names (`p_*.py`), and the same folder's scripts write the editions and the device projects. A new
pass starts from the newest folder and reads Carpe Diem's own page and this folder, and nothing of another app.

## What is here

- `carpe_diem_1052` to `carpe_diem_1058`: Carpe Diem's passes of 17 to 19 October 2026, kept in Ingenium's repository
  (`source/offline_project`) until 27 December 2026, with the French layer of 1052's studio (`french`) and Carpe Diem's own copies of
  the helpers they share with The Forge (`forge_fit.py`, `mac_start_check.py`, `no_build_dates.py`). The notes kept with them are
  here whole, as a record (`record_until_1058.md`).
- `carpe_diem_1060` onwards: every later pass, with the Quiet Screen (`quiet_screen_v3`), the doors (`door_v3`, `door_v3_1115`) and
  the evaluation copy (`evaluation`).
- The Forge's passes 658 to 671 were kept here too. They moved to The Forge's own repository (Forge-Mac, `source/passes`); see
  `FORGE_MOVED.md`.

## Steps that read another app (optional, never needed)

Two steps in the newest folder bring in a newer copy of a piece from another app. Each runs only when it is given that app's file,
and stops with a plain message otherwise:

- the Quiet Screen's places (pass 1116, `cd1116.py`): Ingenium's places, given by `INGENIUM_LANDS`;
- the mini Forge in the Author Studio (`p_minforge.py`, first run in pass 1062): The Forge's page, given by `FORGE_PAGE`. Later
  passes do not run it; the page carries the mini Forge it was given.

The older passes are a record. They were run in temporary folders and name paths of that time, among them other apps'
repositories; Carpe Diem is never built by running them again.
