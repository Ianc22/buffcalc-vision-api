# app/overlays/registry.py

from visions_debug.overlays.vertical_edges import (
    draw_vertical_edge_scan,
    draw_vertical_cluster_overlay,
    draw_vertical_all_phases_overlay,
)
from visions_debug.overlays.legacy.tab_strip import (
    draw_tab_strip_overlay,
    draw_tab_brightness_overlay,
)
from visions_debug.overlays.legacy.comparison_full import (
    draw_full_comparison_overlay,
)

OVERLAY_REGISTRY = {
    "vertical_edge_scan": {
        "func": draw_vertical_edge_scan,
        "description": "Top-N strongest vertical edges along a central slice.",
        "required_params": ["num_lines"],
        "optional_params": [],
    },
    "vertical_cluster_overlay": {
        "func": draw_vertical_cluster_overlay,
        "description": "Clustered vertical edges with chosen top/bottom.",
        "required_params": ["clusters"],
        "optional_params": ["chosen_top", "chosen_bottom"],
    },
    "vertical_all_phases": {
        "func": draw_vertical_all_phases_overlay,
        "description": "Phase A/B/C clusters + panel/tab boundaries.",
        "required_params": [
            "clusters_A", "clusters_B", "clusters_C",
            "panel_top", "tab_top", "tab_bottom", "panel_bottom"
        ],
        "optional_params": [],
    },
    "tab_strip_overlay": {
        "func": draw_tab_strip_overlay,
        "description": "Tab strip bounds, refined scan region, tab segments.",
        "required_params": [
            "tab_strip_bounds", "button_bounds",
            "tab_segments_bounds", "selected_idx"
        ],
        "optional_params": ["refined_scan_left", "fallback_used"],
    },
    "tab_brightness_overlay": {
        "func": draw_tab_brightness_overlay,
        "description": "Heatmap overlay for tab brightness.",
        "required_params": [
            "tab_strip_bounds", "seg_bounds",
            "brightness", "selected_idx"
        ],
        "optional_params": [],
    },
    "full_comparison_overlay": {
        "func": draw_full_comparison_overlay,
        "description": "Header, tab strip, panel, button bounds, tab segments.",
        "required_params": [
            "header_bounds", "tab_strip_bounds",
            "panel_bounds", "button_bounds",
            "tab_segments_bounds", "selected_idx"
        ],
        "optional_params": [],
    },
}
