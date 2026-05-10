# app/dependencies/engines.py

from visions.pipeline.vision_pipeline import VisionPipeline
from visions.shared.skill_service import SkillService

# Create the global VisionPipeline instance
pipeline = VisionPipeline(portraits_dir="/app/portraits")

# Skill service stays the same
skill_service = SkillService()
