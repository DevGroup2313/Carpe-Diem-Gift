"""1100 · the Quiet Screen's credits, for a THIRD_PARTY_NOTICES.txt: the gull model (CC BY 4.0), the waterfall film (CC0) and
the ground of the Citadelle's mountain (SRTM, public domain), as the next number of the list, before its closing line."""
import re

CLOSE = "The licences named above can be read in full"
LINES = [
    "The Quiet Screen's pictures made from the work of others (build 1100),",
    "inside the page:",
    "- \"Seagull\" by Dayvable, on Sketchfab,",
    "  https://sketchfab.com/3d-models/seagull-dc42ffc81c86480e9e7f7752fa134174,",
    "  under the Creative Commons Attribution 4.0 International licence",
    "  (CC BY 4.0, https://creativecommons.org/licenses/by/4.0/). It was",
    "  changed: its wing beat was made gentler, and the bird was rendered",
    "  from fifteen views as grey pictures, which are all that is carried.",
    "- \"Mt Nimrod Scenic Reserve - Waterfall on Nimrod Stream (video).webm\"",
    "  by David Nind (2025), on Wikimedia Commons, given to the public",
    "  domain under the Creative Commons CC0 1.0 dedication:",
    "  https://commons.wikimedia.org/wiki/File:Mt_Nimrod_Scenic_Reserve_-_Waterfall_on_Nimrod_Stream_(video).webm",
    "  Only its water, as grey frames, is carried, laid over the falls of the",
    "  elven valley. CC0 asks for no credit; it is given all the same.",
    "- The ground of the Citadelle's mountain, from NASA's Shuttle Radar",
    "  Topography Mission (SRTM) at one arc second, in the public domain,",
    "  read from the tile N19W073 as served by the Terrain Tiles set on",
    "  Amazon Web Services:",
    "  https://s3.amazonaws.com/elevation-tiles-prod/skadi/N19/N19W073.hgt.gz",
]


def add(text):
    """the notices with the Quiet Screen's credits as their next number (unchanged if they are there already)"""
    if "Dayvable" in text:
        return text
    nl = "\r\n" if "\r\n" in text else "\n"
    t = text.replace("\r\n", "\n")
    nums = [int(n) for n in re.findall(r"^(\d+)\. ", t, re.M)]
    num = str((max(nums) if nums else 0) + 1)
    pad = " " * (len(num) + 2)
    block = num + ". " + LINES[0] + "\n" + "\n".join(pad + l for l in LINES[1:]) + "\n\n"
    i = t.find("\n" + CLOSE)
    if i < 0 or t.count("\n" + CLOSE) != 1:
        raise SystemExit("qs_credit: the notices' closing line was not found once")
    t = t[:i + 1] + block + t[i + 1:]
    return t.replace("\n", nl)
