# visions_geom/results/geometry.py

from dataclasses import dataclass, field
from typing import Dict, Any, List, Literal, Optional, Tuple
import numpy as np

from visions_geom.geometry.bounds import Bounds

@dataclass
class ImageGeometry:
    """
    Dynamic geometry container.
    Stores arbitrary geometry keys and *_bounds keys.
    """
    data: Dict[str, Any]

    @staticmethod
    def from_raw(d: Dict[str, Any]) -> "ImageGeometry":
        # Convert any *_bounds dicts into Bounds objects
        converted = {}
        for k, v in d.items():
            if k.endswith("_bounds") and isinstance(v, dict):
                converted[k] = Bounds(**v)
            else:
                converted[k] = v
        return ImageGeometry(data=converted)

    def to_dict(self) -> dict:
        out = {}
        for k, v in self.data.items():
            if isinstance(v, Bounds):
                out[k] = v.to_dict()
            else:
                out[k] = v
        return out

    def build_persist_data(self) -> dict:
        """
        Convert to Firestore‑friendly dict.
        Uses camelCase for keys.
        """
        out = {}
        for k, v in self.data.items():
            camel = self._to_camel(k)
            if isinstance(v, Bounds):
                out[camel] = v.to_dict()
            else:
                out[camel] = v
        return out

    @staticmethod
    def _to_camel(s: str) -> str:
        parts = s.split("_")
        return parts[0] + "".join(p.capitalize() for p in parts[1:])

@dataclass
class PhaseResult:
    name: str
    value: Optional[int | Tuple[int, int]] | None = None
    score: Optional[float] = 0.0
    bounds: Optional[Bounds | None] = None
    range_bounds: Optional[List[Bounds]] | None = field(default_factory=list)
    axis: Optional[Literal['x', 'y']] | None = None

    @property
    def region_bounds(self):
        return self.range_bounds[0] if self.range_bounds else None
    
    def _extract_regions(self, geom_result):
        regions = {}

        def get(name):
            for r in geom_result.phase_results:
                if r.name == name:
                    return r
            return None

        header = get("header")
        tab_row = get("tab_row")
        content = get("content")

        if not header or not tab_row or not content:
            return None

        regions["header"] = header.extract_region(self.img)
        regions["tab_row"] = tab_row.extract_region(self.img)
        regions["content"] = content.extract_region(self.img)

        return regions

    def to_dict(self):
        return {
            "name": self.name,
            "value": self.value,
            "score": self.score,
            "axis": self.axis,
            "bounds": [b.to_dict() for b in self.bounds] if self.bounds else [],
            "rangeBounds": [rb.to_dict() for rb in self.range_bounds] if self.range_bounds else [],
        }


@dataclass
class GeometryResult:
    confidence: float
    stats: Dict[str, Any] | None = None
    phase_scores: List[float] = field(default_factory=list)
    phase_results: List[PhaseResult] = field(default_factory=list)
    geom: Optional[ImageGeometry] | None = None

    def get_phase(self, name):
        for r in self.phase_results:
            if r.name == name:
                return r
        return None

    def build_persist_data(self) -> dict:
        return {
            "confidence": self.confidence,
            "stats": self.stats,
            "phaseScores": self.phase_scores,
            "phaseResults": [p.to_dict() for p in self.phase_results],
        }

    def to_dict(self) -> dict:
        return {
            "confidence": self.confidence,
            "stats": self.stats,
            "phase_scores": self.phase_scores,
            "phase_results": [p.to_dict() for p in self.phase_results],
        }
