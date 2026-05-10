# visions_geom/debug/draw/band_debug.py

def save_band_debug(img, scan_results, results_dir, fname, step=4, save=False):
    import os
    from PIL import ImageDraw

    for (y, left, center, right, total) in scan_results:
        band = img.crop((0, y, img.width, y + step))
        draw = ImageDraw.Draw(band)

        label = f"y={y}  L={left:.1f}  C={center:.1f}  R={right:.1f}  T={total:.1f}"
        draw.text((10, 2), label, fill="white")

        if save:
            band.save(os.path.join(results_dir, f"{fname}_band_y{y}.png"))

def save_hscan_bands(panel_img, hscan, results_dir, fname, step=10, percentile=95):
    """
    Saves horizontal bands for the strongest horizontal edges.
    hscan may be:
      - [(y, strength)]
      - [(y, left, center, right, total)]
    """
    import numpy as np
    import os
    from PIL import ImageDraw

    if not hscan:
        return

    # Always use the last element as the strength
    strengths = [row[-1] for row in hscan]
    threshold = np.percentile(strengths, percentile)

    for row in hscan:
        y = row[0]
        strength = row[-1]

        if strength >= threshold:
            band = panel_img.crop((0, y, panel_img.width, y + step))
            draw = ImageDraw.Draw(band)
            draw.text((10, 2), f"y={y}  S={strength:.1f}", fill="white")

            band.save(os.path.join(
                results_dir,
                f"{fname}_hband_y{y}.png"
            ))


# def save_hscan_bands(panel_img, hscan, results_dir, fname, step=10, percentile=95):
#     """
#     Saves horizontal bands for the strongest horizontal edges.
#     panel_img: cropped content slice or panel
#     hscan: list of (y, strength)
#     """
#     import numpy as np
#     import os
#     from PIL import ImageDraw

#     # Determine threshold for "strong" edges
#     strengths = [s for (_, s) in hscan]
#     if not strengths:
#         return

#     threshold = np.percentile(strengths, percentile)

#     for (y, strength) in hscan:
#         if strength >= threshold:
#             band = panel_img.crop((0, y, panel_img.width, y + step))
#             draw = ImageDraw.Draw(band)
#             draw.text((10, 2), f"y={y}  S={strength:.1f}", fill="white")

#             band.save(os.path.join(
#                 results_dir,
#                 f"{fname}_hband_y{y}.png"
#             ))
