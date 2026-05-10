# visions_debug/payload.py

from dataclasses import dataclass, field
from typing import Any, Dict, List
from PIL import Image

@dataclass
class DebugPayload:
    geometry: Dict[str, Any] = field(default_factory=dict)
    confidence: Dict[str, Any] = field(default_factory=dict)
    expected: Dict[str, Any] = field(default_factory=dict)
    detected: Dict[str, Any] = field(default_factory=dict)
    signals: Dict[str, Any] = field(default_factory=dict)
    ocr: Dict[str, Any] = field(default_factory=dict)

    # Overlays stored as PIL Images
    overlays: Dict[str, Image.Image] = field(default_factory=dict)

    def to_json(self, inline: bool = False):
        """
        Convert payload to JSON‑serialisable dict.
        If inline=True, convert overlays to base64 PNGs.
        """
        from visions_debug.utils.image import encode_png_base64

        data = {
            "geometry": self.geometry,
            "confidence": self.confidence,
            "expected": self.expected,
            "detected": self.detected,
            "signals": self.signals,
            "ocr": self.ocr,
            "overlays": {},
        }

        if inline:
            for key, img in self.overlays.items():
                data["overlays"][key] = (
                    "data:image/png;base64," + encode_png_base64(img)
                )
        else:
            # Return overlay keys only
            data["overlays"] = list(self.overlays.keys())

        return data
