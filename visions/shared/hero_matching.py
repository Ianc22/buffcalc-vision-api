# visions/hero_matching.py

from icons.hashing import compute_phash, hamming_distance


def match_hero_icon(img, hero_icon_map, max_distance=12):
    """
    img: PIL.Image of the cropped hero head icon
    hero_icon_map: preloaded["hero_head_icons"]
    returns: (best_match_name, distance) or (None, None)
    """

    target_hash = compute_phash(img)

    best_match = None
    best_distance = float("inf")

    for hero_name, data in hero_icon_map.items():
        dist = hamming_distance(target_hash, data["phash"])
        if dist < best_distance:
            best_match = hero_name
            best_distance = dist

    if best_distance <= max_distance:
        return best_match, best_distance

    return None, None
