# visions_debug/overlays/thumbnail.py

from PIL import Image

def make_thumbnail(tab_overlay, classification, yellow_mask, segments_montage, size=300):
    """
    Creates a compact 2x2 thumbnail:
        [ tab overlay      | classification ]
        [ yellow mask      | segments montage ]

    Then scales it down to `size` px width.
    """

    # Normalize sizes
    w, h = tab_overlay.size

    # Create 2x2 grid
    grid = Image.new("RGB", (w * 2, h * 2), "black")

    grid.paste(tab_overlay, (0, 0))
    grid.paste(classification, (w, 0))
    grid.paste(yellow_mask, (0, h))

    # Resize segments montage to fit bottom-right cell
    seg_scaled = segments_montage.resize((w, h))
    grid.paste(seg_scaled, (w, h))

    # Scale down to thumbnail size
    aspect = grid.height / grid.width
    thumb_h = int(size * aspect)
    thumbnail = grid.resize((size, thumb_h), Image.LANCZOS)

    return thumbnail
