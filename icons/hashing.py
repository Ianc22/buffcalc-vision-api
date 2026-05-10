# icons/hashing.py

# pHash/aHash functions

import imagehash
from PIL import Image


# Mask out bottom-right badge region (e.g. 25% width/height)
def mask_badge_region(img: Image.Image) -> Image.Image:
    img = img.convert("RGB")
    width, height = img.size
    badge_w = int(width * 0.25)
    badge_h = int(height * 0.25)

    # Create a copy and draw over badge region
    masked = img.copy()
    for x in range(width - badge_w, width):
        for y in range(height - badge_h, height):
            masked.putpixel((x, y), (0, 0, 0))  # black out badge

    return masked

# Compute perceptual hash (pHash)
def compute_phash(img: Image.Image) -> str:
    masked = mask_badge_region(img)
    return str(imagehash.phash(masked))

# Compute Hamming distance between two hashes
def hamming_distance(hash1: str, hash2: str) -> int:
    return imagehash.hex_to_hash(hash1) - imagehash.hex_to_hash(hash2)
