# visions/pipeline/summary_pipeline.py

import re

from PIL import Image

from utils.exceptions import BannerEdgeDetectionError, HeaderBottomNotFound, RatioBlockNotFound, TableParsingError, TableTopNotFound
from visions.crop import crop_summary_right
from visions.header_service import extract_header
from visions.postprocess_service import extract_summary
from visions.row_service import merge_blocks_into_rows
from visions.shared.logger import debug_log
from visions.shared.ocr_engine import PaddleOCREngine
from visions.shared.side_block_finder import detect_banner_edges_by_edges, detect_banner_edges_from_ratio, detect_mail_panel_vertical_bounds, detect_ratio_block, estimate_banner_edges_from_ratio_center, find_side_block
from visions.shared.summary_header_finder import detect_header_bottom
from visions.table_service import extract_battle_stats, extract_table


class SummaryPipeline:
    """
    Handles the full battle-report summary extraction:
    OCR → rows → header → table → summary → stats
    """

    def __init__(self, ocr_engine: PaddleOCREngine):
        self.ocr_engine = ocr_engine

    # ---------------------------------------------------------
    # Safe wrapper for fragile parsing stages
    # ---------------------------------------------------------
    def _safe(self, fn, *args):
        try:
            return fn(*args)
        except Exception as e:
            return {"error": f"{fn.__name__} failed: {e}"}

    # ---------------------------------------------------------
    # Fragile stages (private helpers)
    # ---------------------------------------------------------
    def _crop(self, img, blocks):
        try:
            cropped, bounds = crop_summary_right(img, blocks)

            # Validate bounds
            if bounds[2] <= bounds[0] or bounds[3] <= bounds[1]:
                raise ValueError(f"Invalid crop bounds: {bounds}")

            # Validate image object
            if cropped is None or cropped.width == 0 or cropped.height == 0:
                raise ValueError(f"Empty crop produced: {bounds}")

            return cropped, bounds

        except Exception as e:
            return None, {"error": f"crop_failed: {e}"}

    def _merge_rows(self, crop_blocks):
        try:
            return merge_blocks_into_rows(crop_blocks)
        except Exception as e:
            return {"error": f"merge_rows_failed: {e}"}

    def _extract_header(self, rows):
        return extract_header(rows)

    def _extract_table(self, rows):
        return extract_table(rows)

    def _extract_summary(self, table, rows):
        return extract_summary(table, rows)

    def _extract_stats(self, rows, summary):
        return extract_battle_stats(merge_header_blocks(rows), summary)

    # ---------------------------------------------------------
    # Orchestrator
    # ---------------------------------------------------------
    def run(self, img, full_blocks, back_anchor, container_left, summary_view_top):
        """
        Extracts header + table from a summary screenshot.
        full_blocks: OCR blocks from VisionPipeline (full image)
        back_anchor: (y, left_x)
        container_left: left boundary of right column
        container_top: top boundary of scroll container (BACK y)
        """

        try:
            return self._run_internal(img, full_blocks, back_anchor, container_left, summary_view_top)
        except Exception as e:
            debug_log("=== Exception -> SummaryPipeline.run ===", str(e))
            return {
                "type": "summary",
                "error": "pipeline_failed",
                "details": str(e)
            }

    def _run_internal(self, img, full_blocks, back_anchor, mail_panel_left, mail_panel_top):
        debug_log("=== SummaryPipeline START ===")
        debug_log("=== Full Blocks ===", full_blocks)

        back_y, back_left = back_anchor
        debug_log(f"BACK anchor → y={back_y}, left={back_left}")

        w, h = img.size
        debug_log(f"Image width={w}, height={h}")

        # -----------------------------------------
        # 1) Crop right column - Mail Panel (header + table)
        # -----------------------------------------
        debug_log(f"Cropping Mail Panel at x={mail_panel_left}, y={mail_panel_top}")
        mail_panel = img.crop((mail_panel_left, mail_panel_top, w, h))
        mail_panel_blocks = self.ocr_engine.run(mail_panel)["blocks"]
        debug_log(f"Mail Panel OCR → {len(mail_panel_blocks)} blocks")
        debug_log([serialize_block(b) for b in mail_panel_blocks])

        # -----------------------------------------
        # 2) Detect casualty ratio block
        # -----------------------------------------
        debug_log("Locating casualty ratio block…")
        ratio_block = detect_ratio_block(mail_panel_blocks)

        if not ratio_block:
            debug_log("ERROR: No casualty ratio block found.")
            raise RatioBlockNotFound("Could not locate casualty ratio block")

        # -----------------------------------------
        # 3) Banner edges (ratio‑center padding)
        # -----------------------------------------
        try:
            left_edge, right_edge = estimate_banner_edges_from_ratio_center(
                ratio_block,
                mail_panel.width
            )
        except Exception as e:
            raise BannerEdgeDetectionError(f"Failed to derive banner edges: {e}")

        debug_log(f"Banner edges from ratio → left={left_edge}, right={right_edge}")

        # -----------------------------------------
        # 4) Header top + bottom
        # -----------------------------------------
        ratio_y = ratio_block["center_y"]
        header_top = max(0, ratio_y - 60)
        debug_log(f"Header top estimated at y={header_top}")

        debug_log("Detecting header bottom…")
        header_bottom = detect_header_bottom(mail_panel_blocks)
        if header_bottom is None:
            raise HeaderBottomNotFound("Could not detect header bottom boundary")
        debug_log(f"Header bottom → y={header_bottom}")

        # -----------------------------------------
        # 5) OPTIONAL: detect mail panel vertical bounds
        # (Used only for diagnostics or future alignment)
        # -----------------------------------------
        try:
            panel_top, panel_bottom = detect_mail_panel_vertical_bounds(img, mail_panel_left)
            debug_log(f"Mail panel vertical bounds → top={panel_top}, bottom={panel_bottom}")
        except Exception as e:
            debug_log(f"Mail panel vertical bound detection failed: {e}")
            panel_top, panel_bottom = None, None

        # -----------------------------------------
        # 6) Crop middle header region (columns 2–4)
        # -----------------------------------------
        debug_log("Cropping middle header region…")
        header_crop = crop_header_middle(
            mail_panel,
            left_edge,
            right_edge,
            header_bottom
        )

        header_blocks = self.ocr_engine.run(header_crop)["blocks"]
        debug_log(f"Header OCR → {len(header_blocks)} blocks")


        # Normalize centers for clustering
        header_blocks = normalize_block_centers(header_blocks)

        # -----------------------------------------
        # 4) Split into player + enemy clusters
        # -----------------------------------------
        header_w, _ = header_crop.size
        player_rows, enemy_rows = split_player_enemy_blocks(
            header_blocks,
            header_w
        )

        debug_log(f"Player header blocks → {len(player_rows)}")
        debug_log(f"Enemy header blocks → {len(enemy_rows)}")

        # -----------------------------------------
        # 5) Parse headers
        # -----------------------------------------
        player_header = extract_entity_header(player_rows)
        enemy_header = extract_entity_header(enemy_rows)

        debug_log("Player header parsed:", player_header)
        debug_log("Enemy header parsed:", enemy_header)

        # -----------------------------------------
        # 6) Extract casualty ratio from right column OCR
        # -----------------------------------------
        ratio = extract_casualty_ratio(mail_panel_blocks)
        debug_log(f"Casualty ratio detected → {ratio}")

        # -----------------------------------------
        # 7) Compute table top boundary
        # -----------------------------------------
        table_top = find_ratio_bottom(mail_panel_blocks)
        if table_top is None:
            raise TableTopNotFound("Could not locate table top boundary")
        debug_log(f"Table top boundary → {table_top}")

        # -----------------------------------------
        # 8) Crop table region
        # -----------------------------------------
        right_w, right_h = mail_panel.size
        debug_log("Cropping table region…")

        table_crop = mail_panel.crop((
            0,
            table_top,
            right_w,
            right_h
        ))

        table_rows = self.ocr_engine.run(table_crop)["blocks"]
        debug_log(f"Table OCR → {len(table_rows)} blocks")

        # -----------------------------------------
        # 9) Parse table
        # -----------------------------------------
        try:
            merged_table_rows = merge_blocks_into_rows(table_rows)
            table = extract_table(merged_table_rows)
        except Exception as e:
            raise TableParsingError(f"Failed to parse table: {e}")
        debug_log("Table parsed:", table)

        # -----------------------------------------
        # 10) Merge + return
        # -----------------------------------------
        header = {
            **player_header,
            **enemy_header,
            "casualty_ratio": ratio,
        }

        debug_log("=== SummaryPipeline DONE ===")

        return {
            "type": "summary",
            "header": header,
            "table": table,
            "debug": {
                "full_ocr": [serialize_block(b) for b in full_blocks],
                "player_header_blocks": [serialize_block(b) for b in player_rows],
                "enemy_header_blocks": [serialize_block(b) for b in enemy_rows],
                "header_middle_blocks": [serialize_block(b) for b in header_blocks],
                "table_crop_blocks": [serialize_block(b) for b in table_rows],
                "right_blocks": [serialize_block(b) for b in mail_panel_blocks],
            }
        }


def serialize_block(b):
    # PaddleOCR tuple format
    if isinstance(b, tuple) and len(b) == 2:
        box, (text, conf) = b
        return {
            "text": text,
            "confidence": conf,
            "quad": box,
        }
    return b


def get_crop_bottom(crop_img: Image.Image):
    return crop_img.size[1]


def find_ratio_bottom(blocks):
    for b in blocks:
        text = b.get("text") or ""
        if not text:
            continue
        if re.search(r"\b\d+:\d+\+?\b", text):
            # Use bbox bottom if available, else quad
            if "bbox" in b:
                return b["bbox"][3]
            quad = b.get("quad") or []
            ys = [p[1] for p in quad]
            return max(ys) if ys else 0
    return 0


def extract_casualty_ratio(blocks):
    for b in blocks:
        text = b.get("text") or ""
        if not text:
            continue
        m = re.search(r"\b\d+:\d+\+?\b", text)
        if m:
            return m.group(0)
    return None


def merge_header_blocks(blocks):
    return [{"blocks": blocks}]


def extract_entity_header(rows):
    grouped = group_blocks_by_row(rows)
    return extract_header(grouped)


def normalize_block(b):
    # PaddleOCR tuple format
    if isinstance(b, tuple) and len(b) == 2:
        box, (text, conf) = b
        ys = [p[1] for p in box]
        center_y = sum(ys) / len(ys)
        return {
            "text": text,
            "confidence": conf,
            "center_y": center_y,
            "quad": box,
        }
    return b


def group_blocks_by_row(blocks, y_threshold=25):
    norm = [normalize_block(b) for b in blocks]
    rows = []
    for b in sorted(norm, key=lambda x: x["center_y"]):
        if not rows:
            rows.append([b])
            continue
        last_row = rows[-1]
        if abs(b["center_y"] - last_row[-1]["center_y"]) <= y_threshold:
            last_row.append(b)
        else:
            rows.append([b])
    return [{"blocks": row} for row in rows]



def crop_header_middle(img, left_edge, right_edge, header_bottom_y):
    return img.crop((left_edge, 0, right_edge, header_bottom_y))


def normalize_block_centers(blocks):
    out = []
    for b in blocks:
        quad = b.get("quad")
        if not quad:
            out.append(b)
            continue
        xs = [p[0] for p in quad]
        ys = [p[1] for p in quad]
        b2 = dict(b)
        b2["center_x"] = sum(xs) / 4
        b2["center_y"] = sum(ys) / 4
        out.append(b2)
    return out


def split_player_enemy_blocks(blocks, header_width):
    """
    Splits blocks into player-side and enemy-side clusters
    based on X position inside the middle header crop.
    """

    mid = header_width / 2.0

    player_blocks = [b for b in blocks if b.get("center_x", 0) < mid]
    enemy_blocks = [b for b in blocks if b.get("center_x", 0) >= mid]

    return player_blocks, enemy_blocks


def crop_header_region(img, blocks, side):
    block = find_side_block(blocks, side=side)
    if not block:
        debug_log(f"crop_header_region: no block found for side={side}")
        return img.crop((0, 0, 1, 1))  # tiny fallback

    cx = block["center_x"]
    cy = block["center_y"]

    CROP_W = 400
    CROP_H = 140

    w, h = img.size

    left = max(0, int(cx - CROP_W // 2))
    top = max(0, int(cy - CROP_H // 2))
    right = min(w, int(cx + CROP_W // 2))
    bottom = min(h, int(cy + CROP_H // 2))

    debug_log(f"crop_header_region[{side}] → {(left, top, right, bottom)}")
    return img.crop((left, top, right, bottom))
