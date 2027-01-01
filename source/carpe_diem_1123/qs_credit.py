"""1116 · the filmed waterfalls in place of the film of 4.4 (FALLS, falls()); 1103 · the Quiet Screen's credits (from 1103, the visit of La Citadelle too, after the clouds); 1101, for a THIRD_PARTY_NOTICES.txt: the gull model (CC BY 4.0), the waterfall film (CC0), the
ground of the Citadelle's mountain (SRTM, public domain) and, from 1101, the clouds of its sky (a Poly Haven sky, CC0), as the
next number of the list, before its closing line; notices that have the first three already take the clouds after them."""
import re

# 1116: the filmed waterfalls of the Quiet Screen 5.0, in place of the film of 4.4, which is no longer carried
FALLS = [
    "- The filmed waterfalls of the elven valley and of Velaris (build 1116),",
    "  with the cliffs behind the two great falls and the forest at the foot",
    "  of Velaris's fall. Each film was changed for this use: held steady,",
    "  cut out, made into a loop, coloured for the hour, turned round or",
    "  straightened, and laid into a rendered landscape; only grey frames of",
    "  its water and pictures of its rock are carried.",
    "  \"Yosemite Upper Falls high flow Yosemite CA 2023-07-13 14-42-17 1.webm\"",
    "  by G. Edward Johnson, on Wikimedia Commons,",
    "  https://commons.wikimedia.org/wiki/File:Yosemite_Upper_Falls_high_flow_Yosemite_CA_2023-07-13_14-42-17_1.webm",
    "  under the Creative Commons Attribution 4.0 International licence",
    "  (CC BY 4.0, https://creativecommons.org/licenses/by/4.0/): the great",
    "  fall of the elven valley and its cliff.",
    "  \"Bridalveil Falls from Valley View Yosemite CA 2023-07-13 18-05-30 1.webm\"",
    "  by G. Edward Johnson, on Wikimedia Commons,",
    "  https://commons.wikimedia.org/wiki/File:Bridalveil_Falls_from_Valley_View_Yosemite_CA_2023-07-13_18-05-30_1.webm",
    "  under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/): the",
    "  fall of Velaris, its cliff and its forest, and the elven valley's",
    "  fall on the right.",
    "  \"Falls Straight On\" (Deer Creek Falls), NPS Video: Blum, Wells, and",
    "  Wang, Grand Canyon National Park,",
    "  https://www.nps.gov/media/video/view.htm?id=46D6B336-AA98-49FB-B7F8-D238C47D12F9",
    "  a work of the U.S. National Park Service: the elven valley's fall on",
    "  the left. These makers do not endorse this work.",
    "- The rendered landscapes of the elven valley, of Velaris and of the",
    "  quiet scenes' lake: their rocks, trees, plants and building materials",
    "  are photo scans by the makers of Poly Haven, https://polyhaven.com,",
    "  CC0 1.0; Velaris's snowy mountains are measured ground from the U.S.",
    "  Geological Survey's 3D Elevation Program (public domain), read from",
    "  the Terrain Tiles set, then turned, mirrored and scaled, so that they",
    "  are no known place.",
    "- The full moon of the quiet scenes: NASA's Scientific Visualization",
    "  Studio, CGI Moon Kit, https://svs.gsfc.nasa.gov/4720 (public domain).",
    "  NASA does not endorse this work.",
]
NIMROD = '"Mt Nimrod Scenic Reserve - Waterfall on Nimrod Stream (video).webm"'


def falls(text):
    """1116: in a notices file that names the film of 4.4, its passage (six lines, at its own indent) gives way to FALLS"""
    lines = text.split("\n")
    at = [i for i, l in enumerate(lines) if NIMROD in l]
    if len(at) != 1:
        raise SystemExit("qs_credit: the film of 4.4 is named %d times" % len(at))
    i = at[0]
    pad = lines[i][:len(lines[i]) - len(lines[i].lstrip())]
    end = i + 1
    while end < len(lines) and "CC0 asks for no credit; it is given all the same." not in lines[end - 1]:
        end += 1
    if end - i != 6:
        raise SystemExit("qs_credit: the film of 4.4's passage is not its six lines")
    return "\n".join(lines[:i] + [pad + l for l in FALLS] + lines[end:])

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
] + FALLS + [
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
VISIT = ["- La Citadelle up close, the Quiet Screen's visit (build 1103): two", '  pictures of the fortress on its mountain, by Day and by Night, made for', "  this app with Blender's path tracer (Blender was used as a tool only;", '  nothing of it is carried), and a map of where the wind bends its',
    '  plants. They were made from:', "  The ground's heights: NASA's SRTM, as above.", "  The ground's colours: Copernicus Sentinel-2 data (the scene of 18", "  January 2023, tile 18QYG, level 2A, read through Element 84's Earth", '  Search on Amazon Web Services). Contains modified Copernicus Sentinel',
    '  data 2023.',
    '  Where the forest stands and how tall it is: High Resolution Canopy',
    '  Height Maps by WRI and Meta, accessed on 18 December 2026 from',
    '  https://registry.opendata.aws/dataforgood-fb-forests, under the',
    '  Creative Commons Attribution 4.0 International licence (CC BY 4.0,',
    '  https://creativecommons.org/licenses/by/4.0/). Meta and World',
    '  Resources Institute (WRI) - 2024. High Resolution Canopy Height Maps',
    '  (CHM). Source imagery for CHM © 2016 Maxar. It was changed: laid on', "  the place's own flat map, its heights set where the trees stand in the", '  pictures.', "  The fortress's outline and the paths: © OpenStreetMap contributors,", '  under the Open Database License 1.0 (ODbL),',
    '  https://www.openstreetmap.org/copyright',
    '  The trees, plants and rocks, the surfaces of the ground and of the',
    '  walls, and the sky by Day: from Poly Haven (https://polyhaven.com),',
    '  given to the public domain under the Creative Commons CC0 1.0',
    '  dedication, which asks for no credit; it is given all the same.',
    '  Island Tree 01, 02 and 03, Jacaranda Tree, Fern 02 and Forest Ground',
    '  04 by Rob Tuytel and Rico Cilliers; Searsia Burchellii, Searsia Lucida',
    '  and Wild Rooibos Bush by James Ray Cock and Jenelle van Heerden; Grass',
    '  Medium 02, Shrub 04 and Boulder 01 by Rico Cilliers; Rock Moss Set 01',
    '  by Kless Gyzen; Leafy Grass and Old Stone Wall by Charlotte Baglioni;',
    '  Red Laterite Soil Stones and Clay Roof Tiles 02 by Amal Kumar;',
    '  Cobblestone Floor 04, Defense Wall 02, Red Brick 03 and Rough Plaster',
    '  Brick by Rob Tuytel; the sky, Kloofendal 48d Partly Cloudy (Pure Sky),',
    '  by Greg Zaal and Jarod Guest, its sun taken out and set again where it',
    '  stands at the hour of the picture.',
    '  The stars by Night: from NASA\'s Scientific Visualization Studio, "Deep',
    '  Star Maps 2020", visualizations by Ernie Wright,',
    '  https://svs.gsfc.nasa.gov/4851, made from the Hipparcos-2, Tycho-2 and',
    '  Gaia Data Release 2 (ESA) star catalogues. NASA is acknowledged as the', "  source, as NASA's media guidelines ask", '  (https://www.nasa.gov/nasa-brand-center/images-and-media/).',
    '  The facts on its card are from the English Wikipedia article',
    '  "Citadelle Laferrière", read on 19 December 2026, in the app\'s own',
    '  words.',
]


def add(text):
    """the notices with the Quiet Screen's credits (1103: the visit's too, after the clouds); unchanged where they are there already"""
    return add_visit(add_clouds(text))


def add_visit(text):
    """1103: the visit's credits after the clouds' credit, at the clouds' own indent (the line that ends it, "all the same.", is the
    first of its lines to end so)"""
    if "svs.gsfc.nasa.gov/4851" in text:
        return text
    nl = "\r\n" if "\r\n" in text else "\n"
    L = text.replace("\r\n", "\n").split("\n")
    k = [i for i, l in enumerate(L) if "cut from \"Kloofendal" in l]
    if len(k) != 1:
        raise SystemExit("qs_credit: the clouds' credit was not found once")
    line = L[k[0]]
    pad = line[:len(line) - len(line.lstrip())]
    end = [e for e in range(k[0], min(len(L), k[0] + 10)) if L[e].rstrip().endswith("all the same.")]
    if not end:
        raise SystemExit("qs_credit: the end of the clouds' credit was not found")
    L[end[0] + 1:end[0] + 1] = [pad + v for v in VISIT]
    return "\n".join(L).replace("\n", nl)


def add_clouds(text):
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
