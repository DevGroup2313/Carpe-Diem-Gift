"""The Quiet Screen 5.2's real sky: the band of a photographed sky that the screen shows, all round the horizon (29 December 2026).

    python3 make_sky.py <the sky's tone-mapped 8K picture, JPG> <out folder>

The photograph: Kloofendal 48d Partly Cloudy (Pure Sky), by Poly Haven (polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky), given to
the public domain under CC0. Its tone-mapped JPG (8192 by 4096, equirectangular, md5 3f2b19fa9c14943b34e5d4f480ba13ba) is cut from the
horizon up to 46 degrees (the highest the screen's view can look is about 41), kept at 8192 points round, and saved as WebP. The measures
beside it (sky8192.json) tell the screen how to lay it: the height of its top edge (el), the bearing of its middle (az0), how fast it
drifts round (drift, radians a second: once in about half an hour), its brightness by Day (gain), how far its clear sky is drawn toward
the app's own sky colours by default (soft), and the clear sky's colour strength at each height (sat: A - B exp(-e / C)), by which the
screen tells its clouds from its blue."""
import json, os, sys
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
EL = 46.0


def main(src, out):
    im = Image.open(src).convert("RGB")
    W, H = im.size
    if (W, H) != (8192, 4096):
        sys.exit("the picture is %dx%d, not 8192x4096" % (W, H))
    top = round((90.0 - EL) / 180.0 * H)
    band = im.crop((0, top, W, H // 2))
    os.makedirs(out, exist_ok=True)
    band.save(os.path.join(out, "sky8192.webp"), "WEBP", quality=82, method=6)
    json.dump({"el": EL, "az0": -36.0, "size": [band.width, band.height], "drift": 0.0035, "gain": 1.0,
               "sat": [0.85, 0.69, 9.75], "source": "Kloofendal 48d Partly Cloudy (Pure Sky), Poly Haven, CC0", "soft": 1.0},
              open(os.path.join(out, "sky8192.json"), "w"))
    print("sky8192.webp", band.size, os.path.getsize(os.path.join(out, "sky8192.webp")) // 1000, "KB")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
