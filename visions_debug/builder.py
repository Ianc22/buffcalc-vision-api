# visions_debug/builder.py

from typing import Any, Dict, List
from PIL import Image

from visions_debug.payload import DebugPayload
from visions_debug.utils.image import encode_png_base64

# Overlay modules
from visions_debug.overlays.legacy.expected_ranges import draw_expected_ranges
from visions_debug.overlays.legacy.ocr_boxes import draw_ocr_boxes
from visions_debug.overlays.legacy.peaks import draw_peaks
from visions_debug.overlays.vertical_signal import draw_vertical_signal
from visions_debug.overlays.legacy.multi_column import draw_vertical_edges_in_scan_region

# Signal modules
from visions_debug.signals.vertical_signal import compute_vertical_signal
from visions_debug.signals.peak_detection import detect_peaks
from visions_debug.signals.clustering import cluster_indices


class DebugBuilder:
    """
    A pluggable builder for assembling a full DebugPayload.
    """

    def __init__(self, img: Image.Image, ctx: Any):
        self.img = img
        self.ctx = ctx
        self.payload = DebugPayload()
        self.geom = None

    # ------------------------------------------------------------
    # Core geometry
    # ------------------------------------------------------------
    def add_geometry(self, geom: Dict[str, Any]):
        self.geom = geom
        self.payload.geometry = geom.get("geometry", {})
        self.payload.confidence = {"value": geom.get("confidence")}
        self.payload.detected = {
            "panel_top": geom.get("panel_top"),
            "tab_row": geom.get("tab_row"),
            "panel_bottom": geom.get("panel_bottom"),
        }
        return self

    # ------------------------------------------------------------
    # Expected ranges
    # ------------------------------------------------------------
    def add_expected_ranges(self, window: int = 10):
        h = self.img.height
        expected = {
            "panel_top": int(self.ctx.panel_top_thr * h),
            "tab_row": int(self.ctx.tab_thr * h),
            "panel_bottom": int(self.ctx.bottom_thr * h),
        }
        self.payload.expected = expected

        overlay = draw_expected_ranges(self.img, self.ctx, self.geom, window=window)
        self.payload.overlays["expected_ranges"] = overlay
        return self

    # ------------------------------------------------------------
    # Vertical signal + peaks
    # ------------------------------------------------------------
    def add_vertical_signal(self):
        signal = compute_vertical_signal(self.img)
        self.payload.signals["vertical"] = signal

        overlay = draw_vertical_signal(signal)
        self.payload.overlays["vertical_signal"] = overlay
        return self

    def add_peaks(self, top_n: int = 5):
        signal = self.payload.signals.get("vertical")
        if signal:
            peaks = detect_peaks(signal, top_n=top_n)
            self.payload.signals["peaks"] = peaks

            overlay = draw_peaks(self.img, peaks)
            self.payload.overlays["peaks"] = overlay
        return self

    # ------------------------------------------------------------
    # OCR boxes
    # ------------------------------------------------------------
    def add_ocr_boxes(self, blocks: List[Dict[str, Any]]):
        self.payload.ocr["blocks"] = blocks
        overlay = draw_ocr_boxes(self.img, blocks)
        self.payload.overlays["ocr_boxes"] = overlay
        return self

    # ------------------------------------------------------------
    # Multi‑column vertical scan
    # ------------------------------------------------------------
    def add_multi_column_scan(self, panel_top: int, panel_bottom: int, scan_left: int):
        signal = self.payload.signals.get("vertical")
        if not signal:
            signal = compute_vertical_signal(self.img)

        peaks = detect_peaks(signal, top_n=12)
        clusters = cluster_indices(peaks)

        overlay = draw_vertical_edges_in_scan_region(
            self.img,
            panel_top=panel_top,
            panel_bottom=panel_bottom,
            scan_left=scan_left,
            num_lines=12,
            max_gap=10
        )

        self.payload.overlays["multi_column"] = overlay
        return self

    # ------------------------------------------------------------
    # Finalise
    # ------------------------------------------------------------
    def build(self) -> DebugPayload:
        return self.payload
