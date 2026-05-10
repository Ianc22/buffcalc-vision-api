# visions/pipeline/vision_pipeline.py

# -----------------------------
# Third‑party
# -----------------------------
from typing import Optional

import numpy as np
from PIL import Image

# -----------------------------
# Application: classification
# -----------------------------
from visions.anchors import block_left, find_back_anchor_y
from visions.classify import classify_screenshot
from visions.config import VisionConfig

# -----------------------------
# Application: vision context
# -----------------------------
from visions.context import VisionContext
from visions.pipeline.comparison_pipeline import ComparisonPipeline
from visions.pipeline.mailbox_pipeline import MailboxPipeline

# -----------------------------
# Application: pipelines
# -----------------------------
from visions.pipeline.summary_pipeline import SummaryPipeline

# -----------------------------
# Application: shared utilities
# -----------------------------
from visions.pipeline.mail_pipeline import classify_mail_panel, process_mail_screenshot
from visions.shared.logger import debug_log
from visions.shared.ocr_engine import PaddleOCREngine


class VisionPipeline:
    """
    High‑level entry point for all BuffCalc Vision operations.
    Automatically detects screenshot type and routes to the correct extractor.
    Owns OCR engine + pipelines.
    Uses VisionContext only for shared data (hero hashes, skill data, config).
    """
    def __init__(self, portraits_dir: str, config: Optional[VisionConfig] = None):
        # Shared data container
        self.ctx = VisionContext(portraits_dir, config)

        # Active services
        self.ocr_engine = PaddleOCREngine()

        # # Pipelines
        # self.summary = SummaryPipeline(self.ocr_engine)
        self.comparison = ComparisonPipeline(
            self.ocr_engine,
            self.ctx.hero_hashes,
            None,   # skill_icon_hashes (loaded later)
            None    # skill_names (loaded later)
        )
        self.mailbox = MailboxPipeline()

    async def load_skill_data(self, conn):
        """
        Loads skill names + icon hashes into context,
        then updates pipelines that depend on them.
        """
        await self.ctx.load_skill_data(conn)

        # Wire skill data into comparison pipeline
        self.comparison.skill_names = self.ctx.skill_names
        self.comparison.skill_icon_hashes = self.ctx.skill_icon_hashes

        debug_log("VisionPipeline: skill data loaded and pipelines updated")

    # ---------------------------------------------------------
    # Public API
    # ---------------------------------------------------------

    def process(self, img: Image.Image):
        """
        Detect screenshot type, extract global anchors, and route to the correct pipeline.
        """

        # 1) Full OCR
        try:
            ocr_pass = self.ocr_engine.run(img)
        except Exception as e:
            return {"type": "error", "error": f"ocr_failed: {e}"}

        blocks = ocr_pass["blocks"]

        # 2) Classify screenshot (now returns a dataclass)
        # result = classify_screenshot(img, blocks)
        result = classify_mail_panel(img, blocks)
        debug_log(f"VisionPipeline.process → kind={result.type}")

        # 3) Route
        if result.type == "comparison":
            return self.comparison.run(img)

        if result.type == "summary":
            # debug_log(f"Container → top={result.container_top}, left={result.container_left}")
            return process_mail_screenshot(img)
            # return self.summary.run(
            #     img=img,
            #     full_blocks=blocks,
            #     summary_view_top=result.container_top,
            #     container_left=result.container_left,
            #     back_anchor=find_back_anchor_y(blocks, return_left=True),
            # )

        # if kind == "summary":
            #     # Detect anchors
            #     back_y, back_left = find_back_anchor_y(blocks, return_left=True)
            #     container_top, container_left = detect_container_bounds(blocks)

            #     debug_log(f"BACK anchor → y={back_y}, left={back_left}")
            #     debug_log(f"Container → top={container_top}, left={container_left}")

            #     return self.summary.run(
            #         img=img,
            #         full_blocks=blocks,
            #         back_anchor=(back_y, back_left),
            #         container_top=container_top,
            #         container_left=container_left,
            #     )

        if result.type == "mailbox":
            return self.mailbox.run()

        return {"type": "unknown", "reason": "could_not_classify"}





def detect_container_bounds(blocks):
    """
    Returns (container_top_y, container_left_x).
    Uses BACK anchor as the top of the scroll container.
    Uses the leftmost block in the right column as container_left.
    """
    back_y, back_left = find_back_anchor_y(blocks, return_left=True)
    if back_y is None:
        return None, None

    # container top = BACK anchor
    container_top = back_y

    # container left = left edge of right column
    # find any block right of midpoint
    xs = [b["center_x"] for b in blocks]
    mid = (min(xs) + max(xs)) / 2

    right_blocks = [b for b in blocks if b["center_x"] >= mid]
    if not right_blocks:
        return container_top, None

    container_left = min(block_left(b) for b in right_blocks)

    return container_top, container_left


    # # ---------------------------------------------------------
    # # Summary / battle report processing
    # # ---------------------------------------------------------

    # def _process_summary(self, img: Image.Image):
    #     """
    #     Process a battle report summary mail:
    #     1) OCR full image
    #     2) detect summary top using BACK/header/summary fallbacks
    #     3) crop right column
    #     4) OCR cropped region
    #     5) row merging
    #     6) header + table + summary + stats
    #     """
    #     return self.summary_pipeline.run(img)

    # def _process_comparison(self, img: Image.Image):
    #     """
    #     Process a comparison screen.
    #     For now we just OCR the cropped region and return blocks;
    #     later this can call a dedicated comparison parser.
    #     """
    #     return self.comparison_pipeline.run(img)

    # def _process_mailbox(self):
    #     return self.mailbox_pipeline.run()

    # ---------------------------------------------------------
    # Lineup / comparison processing
    # ---------------------------------------------------------

    # def _process_lineup(self, img: Image.Image):
    #     """
    #     Legacy lineup entry point (kept for compatibility if you still call it directly).
    #     """
    #     lineup, heroes = detect_lineup_from_image(img, self.hero_hashes)

    #     if "geometry" not in lineup:
    #         debug_log("❌ lineup missing geometry:", lineup)
    #         return {
    #             "type": "comparison_lineup",
    #             "error": "missing_geometry",
    #             "lineup_raw": lineup
    #         }

    #     geom = lineup["geometry"]

    #     skills = extract_skills_from_image(
    #         img,
    #         self.ocr_engine,
    #         geom["portrait_bottom"],
    #         geom["left"],
    #         geom["right"],
    #         self.skill_icon_hashes,
    #         self.skill_names
    #     )

    #     return {
    #         "type": "lineup",
    #         "lineup": lineup,
    #         "heroes": heroes,
    #         "skills": skills,
    #     }

    # ---------------------------------------------------------
    # Load skill icon hashes from DB (legacy)
    # ---------------------------------------------------------

    # def _load_skill_icon_hashes(self):
    #     conn = get_db()
    #     cursor = conn.cursor()

    #     cursor.execute("SELECT name, phash FROM icon_hashes WHERE icon_type='skill'")
    #     rows = cursor.fetchall()

    #     hashes = {}
    #     for name, phash_hex in rows:
    #         hashes[name] = imagehash.hex_to_hash(phash_hex)

    #     cursor.close()
    #     conn.close()
    #     return hashes
