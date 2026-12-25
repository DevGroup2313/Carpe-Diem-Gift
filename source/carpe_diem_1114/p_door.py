"""1114: Carpe Diem's introduction door, the design the owner approved on 25 December 2026 ("I really like the new previews for all
the apps' introduction door. Please build them into Carpe Diem, the Forge and Inkwell"), and asked for again that evening ("Carpe
Diem's introduction door was never redesigned, please do so"): the brass hourglass on two navy books, filling the whole window, by
Day in a cream study and by Night in deep navy (source/door_v3, which the Forge 668 and Inkwell 7.55 carry already). New in this
pass: the door grows with the screen (door_v3/door_fit.py), its pictures are drawn at 1,200 pixels, sharp on a Retina screen, and
the title in gilt on the book's spine reads whole (its letters had holes)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "door_v3"))


def apply(p, full):
    import door
    p.s, blocks = door.cd_blocks("cd", p.s)
    p.before_body_end(blocks)
