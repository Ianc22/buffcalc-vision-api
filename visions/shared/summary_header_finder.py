def detect_header_bottom(blocks):
    """
    Finds the bottom Y of the header by locating the casualty ratio block.
    """

    for b in blocks:
        t = (b.get("text") or "").lower().replace(" ", "")
        if "casualty" in t:
            bbox = b.get("bbox")
            if bbox:
                return bbox[3] + 10
            quad = b.get("quad") or []
            ys = [p[1] for p in quad]
            return (max(ys) + 10) if ys else 260

    return 260
