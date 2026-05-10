# visions/pipeline/comparison_pipeline.py

from PIL import Image

from visions.crop import crop_comparison
from visions.lineup import detect_lineup_from_image
from visions.lineup.skill_extractor import extract_skills_from_image
from visions.shared.logger import debug_log


class ComparisonPipeline:
    """
    Handles lineup/comparison screenshots:
    crop → OCR → lineup detection → skills
    """

    def __init__(self, ocr_engine, hero_hashes, skill_icon_hashes=None, skill_names=None):
        self.ocr_engine = ocr_engine
        self.hero_hashes = hero_hashes
        self.skill_icon_hashes = skill_icon_hashes
        self.skill_names = skill_names

    def run(self, img: Image.Image):
        debug_log("=== ComparisonPipeline START ===")

        # 1) Crop comparison region
        cropped = crop_comparison(img)
        debug_log("Cropped comparison region")

        # 2) OCR
        ocr_pass = self.ocr_engine.run(cropped)
        blocks = ocr_pass["blocks"]
        debug_log(f"OCR → {len(blocks)} blocks")

        # 3) Lineup detection
        lineup, heroes = detect_lineup_from_image(cropped, self.hero_hashes)
        debug_log("Lineup detected:", lineup)

        result = {
            "type": "comparison",
            "blocks": blocks,
            "lineup": lineup,
            "heroes": heroes,
        }

        # 4) Skill extraction (if data loaded)
        if "geometry" in lineup and self.skill_icon_hashes and self.skill_names:
            geom = lineup["geometry"]
            skills = extract_skills_from_image(
                cropped,
                self.ocr_engine,
                geom,
                self.skill_icon_hashes,
                self.skill_names,
            )
            result["skills"] = skills
            debug_log("Skills extracted:", skills)

        debug_log("=== ComparisonPipeline END ===")
        return result
