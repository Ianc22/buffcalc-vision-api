# visions_geom/geometry/phases.py

from dataclasses import dataclass, field
from PIL import Image
from typing import Tuple, Optional, Dict, Any, List

from visions_geom.geometry.bounds import Bounds
from visions_geom.types.comparison_subtype import ComparisonSubtype

@dataclass
class PhaseSpec:
    name: str
    threshold_ratio: float = 0.35

    # Cluster classification
    cluster_type: str = "line"   # "line", "text", "any"

    # Selection mode
    mode: str = "first"          # "first", "last", "first_last", "next", "strongest", "all"

    # Distance constraints
    min_dist: Optional[int] = None
    max_dist: Optional[int] = None

    # Cluster filters
    min_width: int = 2
    min_strength: float = 0.0
    min_height: int = 1
    suppress_thin: bool = False

    # Direction of scan
    direction: str = "down"      # "down", "up", "left", "right"

    #TODO:
    start_at: int = 0

    # Spatial constraints (unified)
    start_offset: int = 0        # skip N pixels at start of scan window
    end_offset: int = 0          # skip N pixels at end of scan window
    after: Optional[int] = None  # only accept clusters starting AFTER this index
    before: Optional[int] = None # only accept clusters starting BEFORE this index

    # Explicit region override (highest priority)
    region: Optional[Tuple[int, int]] = None

    # Optional geometry storage (debug)
    geom: dict[str, Bounds | int] = None

    @staticmethod
    def from_db(d: dict, init_runtime=True):
        """Map PhaseSpec from UI. / Rehydrate PhaseSpec from Firestore."""
        phaseSpec = PhaseSpec(

            name=d["name"],
            threshold_ratio=d.get("threshold"),

            cluster_type=d.get("clusterType", "line"),

            mode=d.get("mode", "first"),

            min_dist=d.get("minDist"),
            max_dist=d.get("maxDist"),

            min_width=d.get("minWidth", 2),
            min_strength=d.get("minStrength", 0.0),

            region=d.get("region", None),

            direction=d.get("direction", "down"),

            min_height=d.get("minHeight", 1),
            suppress_thin=d.get("suppressThin", False),
            start_offset=d.get("startOffset", 0),
            end_offset=d.get("endOffset", 0),
            after=d.get("after", None),
            before=d.get("before", None),

        )

        return phaseSpec

    def build_persist_data(self) -> dict:
        return {
            "name": self.name,
            "threshold": self.threshold_ratio,
            "clusterType": self.cluster_type,
            "mode": self.mode,
            "minDist": self.min_dist,
            "maxDist": self.max_dist,
            "minWidth": self.min_width,
            "minStrength": self.min_strength,
            "region": self.region,
            "direction": self.direction,

            "minHeight": self.min_height,
            "suppressThin": self.suppress_thin,
            "startOffset": self.start_offset,
            "endOffset": self.end_offset,
            "after": self.after,
            "before": self.before,
        }
    

@dataclass
class ComparisonSubtypeResult:
    subtype: ComparisonSubtype | None = None
    mode_used: str = ""
    subtype_conf: float = 0.0
    yellow_scores: List[float] = field(default_factory=list)
    brightness_scores: List[float] = field(default_factory=list)
    selected_idx: Optional[int] = None

    def build_persist_data(self) -> dict:
        return {
            "subType": self.subtype,
            "modeUsed": self.mode_used,
            "subtypeConf": self.subtype_conf,
            "yellowScores": self.yellow_scores,
            "brightnessScores": self.brightness_scores,
            "selectedIdx": self.selected_idx,
        }

@dataclass
class BrightnessSample:
    # Per-segment brightness values (after boosting)
    brightness: List[float] = field(default_factory=list)

    # Cleaned versions of each segment (white suppressed)
    # segments: List[Image.Image] = field(default_factory=list)
    clean_segments: List[Image.Image] = field(default_factory=list)

    # Yellow-boosted versions of each segment
    boosted_segments: List[Image.Image] = field(default_factory=list)
