"""Removes the blue studio background from the profile photo, once.

Reads  source/bangwid-profil.jpg
Writes source/bangwid-profil-cutout.png (transparent background), which build_assets.py uses.

Needs:  pip install "rembg[cpu]"   (downloads a ~170 MB model on first run)
Run from the site folder:  python3 tools/cutout_profile.py
"""
from pathlib import Path

import numpy as np
from PIL import Image
from rembg import new_session, remove

SRC = Path(__file__).resolve().parent.parent / "source"


def main() -> None:
    photo = Image.open(SRC / "bangwid-profil.jpg").convert("RGB")
    cut = remove(
        photo,
        session=new_session("isnet-general-use"),  # keeps the bar stool, unlike the person-only model
        alpha_matting=True,
        alpha_matting_foreground_threshold=240,
        alpha_matting_background_threshold=20,
        alpha_matting_erode_size=8,
    ).convert("RGBA")
    px = np.array(cut).astype(np.int16)
    # Blue spill from the backdrop (stool base, suit edges): blue may not exceed the stronger of red and green.
    px[..., 2] = np.minimum(px[..., 2], np.maximum(px[..., 0], px[..., 1]))
    Image.fromarray(px.astype(np.uint8), "RGBA").save(SRC / "bangwid-profil-cutout.png")
    print("saved", SRC / "bangwid-profil-cutout.png")


if __name__ == "__main__":
    main()
