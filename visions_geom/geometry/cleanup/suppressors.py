# visions_geom/geometry/cleanup/suppressors.py

def suppress_ribbon_trio(clusters):
    """
    Removes the ribbon top, decorative line, and ribbon bottom.
    These appear as three consecutive thin clusters before the first wide band.
    Works on mailbox and non-mailbox screenshots.
    """
    cleaned = []
    i = 0

    while i < len(clusters):
        # Need at least 3 clusters to match the trio
        if i + 2 < len(clusters):
            c1, c2, c3 = clusters[i], clusters[i+1], clusters[i+2]

            # Heights
            h1 = c1[-1] - c1[0] + 1
            h2 = c2[-1] - c2[0] + 1
            h3 = c3[-1] - c3[0] + 1

            # Gaps
            gap12 = c2[0] - c1[-1]
            gap23 = c3[0] - c2[-1]

            # Trio signature:
            # - all thin (<= 8 px)
            # - small vertical gaps (<= 10 px)
            # - appear before the first wide band
            thin = (h1 <= 8 and h2 <= 8 and h3 <= 8)
            close = (0 <= gap12 <= 10 and 0 <= gap23 <= 10)

            if thin and close:
                # Skip all three clusters
                i += 3
                continue

        cleaned.append(clusters[i])
        i += 1

    return cleaned
