# utils/colors.py

# visions_debug/utils/colors.py

"""
Centralised color definitions for all visions-debug overlays.

This keeps overlays visually consistent and makes it easy to
adjust the entire theme from one place.
"""

# --- Base RGB colors ---
RED        = (255, 0, 0)
GREEN      = (0, 255, 0)
BLUE       = (0, 0, 255)
YELLOW     = (255, 255, 0)
CYAN       = (0, 255, 255)
MAGENTA    = (255, 0, 255)
ORANGE     = (255, 165, 0)
PURPLE     = (160, 32, 240)
PINK       = (255, 105, 180)
WHITE      = (255, 255, 255)
BLACK      = (0, 0, 0)

# --- Semi-transparent variants (RGBA) ---
def rgba(color, alpha=80):
    """Convert an RGB tuple to RGBA with the given alpha."""
    return (*color, alpha)

TRANSLUCENT_RED     = rgba(RED)
TRANSLUCENT_GREEN   = rgba(GREEN)
TRANSLUCENT_BLUE    = rgba(BLUE)
TRANSLUCENT_YELLOW  = rgba(YELLOW)
TRANSLUCENT_CYAN    = rgba(CYAN)
TRANSLUCENT_MAGENTA = rgba(MAGENTA)
TRANSLUCENT_ORANGE  = rgba(ORANGE)
TRANSLUCENT_PURPLE  = rgba(PURPLE)
TRANSLUCENT_PINK    = rgba(PINK)

# --- Overlay semantic colors ---
EXPECTED_PANEL_TOP     = TRANSLUCENT_GREEN
EXPECTED_TAB_ROW       = TRANSLUCENT_BLUE
EXPECTED_PANEL_BOTTOM  = TRANSLUCENT_RED

DETECTED_PANEL_TOP     = GREEN
DETECTED_TAB_ROW       = BLUE
DETECTED_PANEL_BOTTOM  = RED

OCR_BOX                = ORANGE
PEAK_LINE              = MAGENTA
MULTI_COLUMN_CLUSTER   = [PURPLE, BLUE, GREEN, ORANGE, PINK, RED]
STRONG_EDGE            = ORANGE
MEDIAN_EDGE            = YELLOW
CHOSEN_EDGE            = WHITE
SCAN_REGION            = CYAN
ANCHOR_LINE            = RED
