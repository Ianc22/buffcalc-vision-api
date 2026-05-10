# visions/config.py

from dataclasses import dataclass


@dataclass
class VisionConfig:
    """
    Tunable thresholds, toggles, and behavior flags for the vision system.
    """

    # Debugging
    debug_mode: bool = False
    save_debug_overlays: bool = False

    # OCR
    min_ocr_confidence: float = 0.55
    merge_line_gap_px: int = 6

    # Classification thresholds
    summary_keyword_threshold: float = 0.65
    comparison_keyword_threshold: float = 0.60

    # Geometry
    right_column_padding: int = 12
    portrait_aspect_ratio: float = 0.78
    anchor_search_height_px: int = 200

    # Fuzzy matching
    fuzzy_match_threshold: float = 0.72

    # Skill extraction
    skill_icon_match_threshold: float = 0.85
