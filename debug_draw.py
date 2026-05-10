# debug_draw.py
"""
Legacy compatibility layer for older debug scripts.

All drawing logic now lives in the visions_debug package.
This module simply re-exports the new overlay functions so
existing CLI tests and imports continue to work.

Eventually this file can be removed once all callers migrate.
"""

from visions_debug.overlays.legacy.panel_bounds import draw_panel_bounds as draw_debug
from visions_debug.overlays.vertical_edges import draw_vertical_edge_scan
from visions_debug.overlays.legacy.bottom_edges import (
    draw_bottom_edges_in_scan_region,
    draw_bottom_edge_scan,
)
from visions_debug.overlays.legacy.banner_edges import draw_banner_vertical_edges
from visions_debug.overlays.legacy.horizontal_edges import draw_horizontal_edges_in_scan_region
from visions_debug.overlays.legacy.anchor_scan import draw_anchor_scan_region
from visions_debug.overlays.legacy.multi_column import draw_vertical_edges_in_scan_region


def save_out(out_path, out):
    output_path = 'debug_output/'
    out.save(output_path + out_path)

# def save_out(out_path, out):
#     output_dir = "debug_output/"
#     os.makedirs(output_dir, exist_ok=True)

#     # Auto-increment index
#     existing = [
#         f for f in os.listdir(output_dir)
#         if f.endswith(".png") and f[:3].isdigit()
#     ]
#     next_idx = len(existing) + 1
#     prefix = f"{next_idx:03d}_"

#     out.save(os.path.join(output_dir, prefix + out_path))


# def draw_debug(img, bounds, out_path="debug_overlay.png"):
#     out = img.copy()
#     draw = ImageDraw.Draw(out)
#     draw.rectangle(
#         (bounds.left, bounds.top, bounds.right, bounds.bottom),
#         outline="magenta",
#         width=4
#     )
#     save_out("wip/" + out_path, out)

# def draw_vertical_edge_scan(img, out_path="vertical_edges.png", num_lines=10):
#     w, h = img.size
#     x = w // 2

#     slice_img = img.crop((x, 0, x + 1, h))
#     arr = np.array(slice_img.convert("L")).squeeze()

#     diffs = np.abs(np.diff(arr))
#     strength = np.convolve(diffs, np.ones(5) / 5, mode="same")

#     top_indices = np.argsort(strength)[-num_lines:]

#     out = img.copy()
#     draw = ImageDraw.Draw(out)

#     for y in sorted(top_indices):
#         draw.line((0, y, w, y), fill="orange", width=2)
#         draw.text((10, y + 2), f"Y={y}", fill="orange")

#     save_out(out_path, out)

# def draw_bottom_edges_in_scan_region(
#     img,
#     panel_left,
#     panel_right,
#     panel_top,
#     panel_bottom,
#     out_path="scan_region_bottom_edges.png",
#     num_lines=12
# ):
#     """
#     Visualises horizontal edge detection for the bottom of the mail panel.
#     - lime  = top-N strongest edges
#     - yellow = median of top-N (reference only)
#     - orange = strongest edge (the one we actually use)
#     Also draws the scan region so you can see if edges are being clipped.
#     """

#     out = img.copy()
#     draw = ImageDraw.Draw(out)

#     # Draw scan region box (cyan)
#     draw.rectangle(
#         (panel_left, panel_top, panel_right, panel_bottom),
#         outline="cyan",
#         width=2
#     )

#     # Crop scan region
#     slice_img = img.crop((panel_left, panel_top, panel_right, panel_bottom))
#     arr = np.array(slice_img.convert("L"))

#     # Compute horizontal edge strength
#     diffs = np.abs(np.diff(arr, axis=0))
#     strength = diffs.sum(axis=1)
#     if len(strength) > 5:
#         strength = np.convolve(strength, np.ones(5) / 5, mode="same")

#     # Top-N edges
#     top_indices = np.argsort(strength)[-num_lines:]
#     median_idx = int(np.median(top_indices))
#     strongest_idx = int(np.argmax(strength))

#     half_width = (panel_right - panel_left) // 2

#     # Draw lime lines for top-N edges
#     for idx in sorted(top_indices):
#         y = panel_top + idx
#         draw.line((panel_left, y, panel_left + half_width, y), fill="lime", width=2)
#         draw.text((panel_left + 5, y + 2), f"{y}", fill="lime")

#     # Draw median (yellow)
#     y_med = panel_top + median_idx
#     draw.line((panel_left, y_med, panel_left + half_width, y_med), fill="yellow", width=3)
#     draw.text((panel_left + 5, y_med + 2), f"MED {y_med}", fill="yellow")

#     # Draw strongest (orange)
#     y_max = panel_top + strongest_idx
#     draw.line((panel_left, y_max, panel_left + half_width, y_max), fill="orange", width=3)
#     draw.text((panel_left + 5, y_max + 2), f"MAX {y_max}", fill="orange")

#     save_out(out_path, out)

    
# def draw_banner_vertical_edges(img, panel_top, out_path="banner_edges.png"):
#     w, h = img.size
#     y1 = panel_top
#     y2 = panel_top + 40

#     slice_img = img.crop((0, y1, w, y2))
#     arr = np.array(slice_img.convert("L"))

#     diffs = np.abs(np.diff(arr, axis=1))
#     strength = diffs.sum(axis=0)
#     strength = np.convolve(strength, np.ones(5) / 5, mode="same")

#     threshold = np.percentile(strength, 90)
#     strong_edges = np.where(strength > threshold)[0]

#     out = img.copy()
#     draw = ImageDraw.Draw(out)

#     for x in strong_edges:
#         draw.line((x, y1, x, y2), fill="purple", width=2)

#     save_out(out_path, out)



# def draw_bottom_edge_scan(img, panel_left, panel_top, out_path="bottom_edge.png"):
#     w, h = img.size

#     slice_img = img.crop((panel_left + 10, panel_top, panel_left + 40, h))
#     arr = np.array(slice_img.convert("L"))

#     diffs = np.abs(np.diff(arr, axis=0))
#     strength = np.convolve(diffs.sum(axis=1), np.ones(5) / 5, mode="same")

#     y_offset = int(np.argmax(strength))
#     y = panel_top + y_offset

#     out = img.copy()
#     draw = ImageDraw.Draw(out)
#     draw.line((0, y, w, y), fill="blue", width=3)
#     draw.text((10, y + 2), f"Bottom Y={y}", fill="blue")

#     save_out(out_path, out)


# def draw_horizontal_edges_in_scan_region(
#     img,
#     scan_left,
#     slice_top,
#     slice_bottom,
#     out_path="scan_region_edges.png",
#     num_lines=12
# ):
#     """
#     Draws horizontal edge detections ONLY inside the scan region used for top-edge detection.
#     Shows:
#       - lime lines = top N strongest edges
#       - yellow line = median of top N (the one detector will use)
#       - orange line = absolute strongest edge
#     Lines are drawn only halfway across the image for clarity.
#     """

#     w, h = img.size
#     half_width = (w // 2) - 50

#     # Crop the scan region
#     slice_img = img.crop((scan_left, slice_top, img.width, slice_bottom))
#     arr = np.array(slice_img.convert("L"))

#     # Compute horizontal edge strength
#     diffs = np.abs(np.diff(arr, axis=0))
#     strength = diffs.sum(axis=1)
#     if len(strength) > 5:
#         strength = np.convolve(strength, np.ones(5) / 5, mode="same")

#     # Top N strongest edges
#     top_indices = np.argsort(strength)[-num_lines:]
#     median_idx = int(np.median(top_indices))
#     strongest_idx = int(np.argmax(strength))

#     # Draw on full image
#     out = img.copy()
#     draw = ImageDraw.Draw(out)

#     # Draw all top-N edges (lime)
#     for idx in sorted(top_indices):
#         y = slice_top + idx
#         draw.line(
#             (scan_left, y, scan_left + half_width, y),
#             fill="lime",
#             width=2
#         )
#         draw.text((scan_left + 5, y + 2), f"{y}", fill="lime")

#     # Draw median edge (yellow)
#     median_y = slice_top + median_idx
#     draw.line(
#         (scan_left, median_y, scan_left + half_width, median_y),
#         fill="yellow",
#         width=3
#     )
#     draw.text((scan_left + 5, median_y + 2), f"MED {median_y}", fill="yellow")

#     # Draw strongest edge (orange)
#     strongest_y = slice_top + strongest_idx
#     draw.line(
#         (scan_left, strongest_y, scan_left + half_width, strongest_y),
#         fill="orange",
#         width=3
#     )
#     draw.text((scan_left + 5, strongest_y + 2), f"MAX {strongest_y}", fill="orange")

#     save_out(out_path, out)




# def draw_anchor_scan_region(
#     img,
#     anchor_y,
#     slice_top,
#     slice_bottom,
#     scan_left=0,
#     out_path="anchor_scan.png"
# ):
#     out = img.copy()
#     draw = ImageDraw.Draw(out)

#     draw.rectangle(
#         (scan_left, slice_top, img.width, slice_bottom),
#         outline="cyan",
#         width=3
#     )

#     draw.line((0, anchor_y, img.width, anchor_y), fill="red", width=2)
#     draw.text((10, anchor_y + 5), f"ANCHOR Y={anchor_y}", fill="red")

#     draw.text((scan_left + 10, slice_top + 5), f"SCAN TOP={slice_top}", fill="cyan")
#     draw.text((scan_left + 10, slice_bottom - 20), f"SCAN BOTTOM={slice_bottom}", fill="cyan")

#     save_out(out_path, out)

# def draw_vertical_edges_in_scan_region(
#     img,
#     panel_top,
#     panel_bottom,
#     scan_left,
#     out_path="scan_region_vertical_edges.png",
#     num_lines=12,
#     max_gap=10
# ):
#     """
#     Visualises vertical edge detection with cluster colouring.
#     - Each cluster gets its own colour
#     - First cluster = mail panel edge
#     - White line = edge actually used for detection
#     """

#     import random
#     from PIL import ImageDraw
#     import numpy as np

#     w, h = img.size
#     half_height = (panel_bottom - panel_top) // 2

#     # Crop scan region
#     slice_img = img.crop((scan_left, panel_top, w, panel_bottom))
#     arr = np.array(slice_img.convert("L"))

#     # Compute vertical edge strength
#     diffs = np.abs(np.diff(arr, axis=1))
#     strength = diffs.sum(axis=0)
#     if len(strength) > 5:
#         strength = np.convolve(strength, np.ones(5) / 5, mode="same")

#     # Top N strongest edges
#     top_indices = sorted(np.argsort(strength)[-num_lines:])

#     # --- CLUSTERING ---
#     clusters = []
#     current = [top_indices[0]]
#     for i in range(1, len(top_indices)):
#         if top_indices[i] - top_indices[i - 1] <= max_gap:
#             current.append(top_indices[i])
#         else:
#             clusters.append(current)
#             current = [top_indices[i]]
#     clusters.append(current)

#     # First cluster = mail panel edge
#     first_cluster = clusters[0]
#     chosen_idx = int(np.median(first_cluster))
#     chosen_x = scan_left + chosen_idx

#     # Prepare output
#     out = img.copy()
#     draw = ImageDraw.Draw(out)

#     # Draw scan region box
#     draw.rectangle(
#         (scan_left, panel_top, w, panel_bottom),
#         outline="cyan",
#         width=2
#     )

#     # Colours for clusters
#     cluster_colors = ["purple", "blue", "green", "orange", "pink", "red"]

#     # Draw clusters
#     for ci, cluster in enumerate(clusters):
#         color = cluster_colors[ci % len(cluster_colors)]
#         for idx in cluster:
#             x = scan_left + idx
#             draw.line((x, panel_top, x, panel_top + half_height), fill=color, width=2)
#             draw.text((x + 2, panel_top + 5), f"C{ci+1}:{x}", fill=color)

#     # Draw chosen edge (white)
#     draw.line((chosen_x, panel_top, chosen_x, panel_top + half_height),
#               fill="white", width=4)
#     draw.text((chosen_x + 2, panel_top + 20), f"USED {chosen_x}", fill="white")

#     # Draw strongest edge (orange)
#     strongest_idx = int(np.argmax(strength))
#     x_max = scan_left + strongest_idx
#     draw.line((x_max, panel_top, x_max, panel_top + half_height),
#               fill="orange", width=3)
#     draw.text((x_max + 2, panel_top + 35), f"MAX {x_max}", fill="orange")

#     # Draw median of top-N (yellow)
#     median_idx = int(np.median(top_indices))
#     x_med = scan_left + median_idx
#     draw.line((x_med, panel_top, x_med, panel_top + half_height),
#               fill="yellow", width=3)
#     draw.text((x_med + 2, panel_top + 50), f"MED {x_med}", fill="yellow")

#     save_out(out_path, out)
