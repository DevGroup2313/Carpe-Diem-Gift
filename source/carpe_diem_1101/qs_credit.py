"""1101 · the Quiet Screen's credits, for a THIRD_PARTY_NOTICES.txt: the gull model (CC BY 4.0), the waterfall film (CC0), the
ground of the Citadelle's mountain (SRTM, public domain) and, from 1101, the clouds of its sky (a Poly Haven sky, CC0), as the
next number of the list, before its closing line; notices that have the first three already take the clouds after them."""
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
] + [
    "- The clouds of the Quiet Screen's sky (build 1101): cut from \"Kloofendal",
    "  48d Partly Cloudy (Pure Sky)\" by Greg Zaal, its sky edited by Jarod",
    "  Guest, from Poly Haven, https://polyhaven.com, given to the public",
    "  domain under the Creative Commons CC0 1.0 dedication. Only its clouds",
    "  are carried, as one grey picture. CC0 asks for no credit; it is given",
    "  all the same.",
]
CLOUDS = LINES[-6:]


def add(text):
    """the notices with the Quiet Screen's credits as their next number (unchanged if they are there already)"""
    if "Kloofendal" in text:
        return text
    if "Dayvable" in text:          # 1100's credits are there: the clouds after the mountain's ground, at the same indent
        nl = "\r\n" if "\r\n" in text else "\n"
        t = text.replace("\r\n", "\n")
        L = t.split("\n")
        k = [i for i, l in enumerate(L) if l.strip() == "https://s3.amazonaws.com/elevation-tiles-prod/skadi/N19/N19W073.hgt.gz"]
        if len(k) != 1:
            raise SystemExit("qs_credit: the mountain's ground was not found once")
        line = L[k[0]]
        pad = line[:len(line) - len(line.lstrip())]
        pad = pad[:-2] if len(pad) >= 2 else pad      # the entry's own indent (its URL is two further in)
        L[k[0] + 1:k[0] + 1] = [pad + c for c in CLOUDS]
        return "\n".join(L).replace("\n", nl)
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
