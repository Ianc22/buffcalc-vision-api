# visions_debug/overlays/geometry.py

from PIL import Image
from visions_debug.overlays.vertical_edges import (
    draw_all_phases_overlay,
    draw_phase_overlay,
    draw_vertical_cluster_overlay,
    draw_vertical_all_phases_overlay,
    save_vertical_montage,
)
from visions_debug.overlays.vertical_signal import draw_vertical_signal
from visions_geom.results.geometry import GeometryResult

def draw_geometry_overlay(img: Image.Image, geom_result: GeometryResult):
    """
    Creates geometry debug overlays using the new GeometryResult structure:
      - phase_results (list of PhaseResult)
    """

    phase_results = geom_result.phase_results
    overlays = {}

    # 1. Draw overlay for each phase result
    for pr in phase_results:
        overlays[f"phase_{pr.name}"] = draw_phase_overlay(img, pr)

    # 2. Draw combined overlay
    overlays["all_phases"] = draw_all_phases_overlay(img, phase_results)

    # 3. Montage
    overlays["montage"] = save_vertical_montage(
        *[overlays[k] for k in overlays if k.startswith("phase_")],
        overlays.get("all_phases"),
    )

    return overlays

# def draw_geometry_overlay_v1(img: Image.Image, geom_result: GeometryResult):
#     """
#     Creates geometry debug overlays using the new GeometryResult structure:
#       - phase_results (list of PhaseResult)
#       - geom (final boundaries)
#       - signal (vertical signal)
#     """

#     geom = geom_result.geom.to_dict()
#     signal = geom_result.signal
#     phase_results = geom_result.phase_results

#     overlays = {}

#     # 1. Draw overlay for each phase result
#     for pr in phase_results:
#         overlays[f"phase_{pr.name}"] = draw_phase_overlay(img, pr)

#     # 2. Draw combined overlay
#     overlays["all_phases"] = draw_all_phases_overlay(img, phase_results, geom)

#     # 3. Draw signal plot
#     if signal is not None:
#         overlays["signal"] = draw_vertical_signal(signal)

#     # 4. Montage
#     overlays["montage"] = save_vertical_montage(
#         *[overlays[k] for k in overlays if k.startswith("phase_")],
#         overlays.get("all_phases"),
#         overlays.get("signal")
#     )

#     return overlays


def draw_geometry_overlayOld(img, geom_result):
    """
    Creates a full geometry debug overlay using:
      - phase clusters
      - chosen boundaries
      - vertical signal
      - montage of all phases

    Returns a dict of PIL images:
      {
        "phase_A": ...,
        "phase_B": ...,
        "phase_C": ...,
        "all_phases": ...,
        "signal": ...,
        "montage": ...
      }
    """
    geom = geom_result.geom.to_dict()
    clusters = geom_result.clusters
    signal = geom_result.signal

    # Extract clusters per phase
    clusters_A = clusters.get("A", [])
    clusters_B = clusters.get("B", [])
    clusters_C = clusters.get("C", [])

    # Extract final boundaries
    panel_top = geom.get("panel_top")
    tab_top = geom.get("tab_top")
    tab_bottom = geom.get("tab_bottom")
    panel_bottom = geom.get("panel_bottom")

    # Per-phase overlays
    img_A = draw_vertical_cluster_overlay(img, clusters_A, chosen_top=panel_top)
    img_B = draw_vertical_cluster_overlay(img, clusters_B, chosen_top=tab_top)
    img_C = draw_vertical_cluster_overlay(img, clusters_C, chosen_top=tab_bottom)

    # Combined overlay
    img_all = draw_vertical_all_phases_overlay(
        img,
        clusters_A,
        clusters_B,
        clusters_C,
        panel_top,
        tab_top,
        tab_bottom,
        panel_bottom,
    )

    # Signal plot
    img_signal = draw_vertical_signal(signal)

    # Montage
    montage = save_vertical_montage(img_A, img_B, img_C, img_all, img_signal)

    return {
        "phase_A": img_A,
        "phase_B": img_B,
        "phase_C": img_C,
        "all_phases": img_all,
        "signal": img_signal,
        "montage": montage,
    }
