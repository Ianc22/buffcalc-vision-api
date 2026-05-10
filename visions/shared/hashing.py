# visions/shared/hashing.py

from pathlib import Path

import imagehash
from PIL import Image


def mask_badge_region(img: Image.Image) -> Image.Image:
    img = img.convert("RGB")
    width, height = img.size
    badge_w = int(width * 0.25)
    badge_h = int(height * 0.25)

    masked = img.copy()
    for x in range(width - badge_w, width):
        for y in range(height - badge_h, height):
            masked.putpixel((x, y), (0, 0, 0))

    return masked


def compute_phash(img: Image.Image):
    masked = mask_badge_region(img)
    return imagehash.phash(masked)


def hamming_distance(h1, h2):
    return h1 - h2

def build_hero_hashes(portraits_dir: str) -> dict:
    hero_hashes = {}
    base = Path(portraits_dir)

    for img_path in base.glob("*-headshot.png"):
        hero_name = img_path.stem.replace("-headshot", "")
        img = Image.open(img_path).convert("RGB")
        hero_hashes[hero_name] = compute_phash(img)
        print(f"Hashed {hero_name}")

    return hero_hashes
