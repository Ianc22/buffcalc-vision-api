# visions_geom/results/comparison.py

from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List, Optional

from visions_geom.debug.context import DebugContext
from visions_geom.debug.draw.registry import generate_debug_assets
from visions_geom.debug.helpers.image import convert_pil_to_url
from visions_geom.geometry.phases import BrightnessSample, ComparisonSubtypeResult
from visions_geom.results.geometry import GeometryResult, ImageGeometry, PhaseResult


@dataclass
class DebugMeta:
    slice_images: Dict[str, str]   # base64 URLs
    debug_image_keys: List[str]
    manifest: Dict[str, Any]
    summary: Dict[str, Any]

@dataclass
class ComparisonGeometryResult:
    # # Core geometry (vertical structure)
    # geometry: dict | None

    # Segmentation (horizontal structure)
    segmentation: dict | None = None   # { "seg_bounds": [...], "segments": [...] }

    # Tab selection result
    tab_selection: dict | None = None  # { "selected_idx": int, "yellow_scores": [...], "confidence": float }

    # Brightness/yellow sample (optional)
    brightness: BrightnessSample | None = None

    # Subtype classification
    comparison_subtype: ComparisonSubtypeResult | None = None

    # low-level geometry engine output
    geom_result: GeometryResult | None = None 
    # # Extracted from GeometryResult
    # stats: dict | None = None
    # phase_results: List[PhaseResult] = field(default_factory=list)
    # geom_conf: float = 1.0
    # signal: list[int] | list[float] | None = None

    # Ephemeral slices (NOT persisted)
    slices: dict = field(default_factory=dict)

    # Debug payload (manifest + assets)
    # debug_payload: Dict[str, Any] | None = None

    @property
    def final_conf(self) -> float:
        base = self.geom_result.confidence if self.geom_result else 1.0
        if not self.comparison_subtype:
            return base
        return min(self.comparison_subtype.subtype_conf, base)

    @property
    def geometry(self) -> ImageGeometry | None:
        return self.geom_result.geom if self.geom_result else None

    @staticmethod
    def empty(
        raw_geom
        # debug_payload=None
    ):
        return ComparisonGeometryResult(
            geom_result=raw_geom,
            slices={},
            # debug_payload=debug_payload,
        )

    def flatten_and_convert(self, prefix, value):
        out = {}

        # Case 1: PIL image
        if hasattr(value, "save"):
            out[prefix] = convert_pil_to_url(value)
            return out

        # Case 2: dict
        if isinstance(value, dict):
            for k, v in value.items():
                out.update(self.flatten_and_convert(f"{prefix}_{k}", v))
            return out

        # Case 3: list/tuple
        if isinstance(value, (list, tuple)):
            for i, v in enumerate(value):
                out.update(self.flatten_and_convert(f"{prefix}_{i}", v))
            return out

        # Case 4: ignore non-image scalars
        return {}

    def get_debug_image_meta(self, debug_ctx: DebugContext) -> DebugMeta:

        assets: Dict = generate_debug_assets(debug_ctx)

        # Flatten and Convert canonical assets to base64 URLs
        safe_assets: dict[str, str] = {}
        for key, value in assets.items():
            safe_assets.update(self.flatten_and_convert(key, value))

        # 1. Region slices (raw geometry crops)
        region_slice_images = {
            f"region_{key}": convert_pil_to_url(img)
            for key, img in self.slices.items()
            if img is not None
        }

        # If brightness failed → return canonical assets + region slices
        # if not self.brightness:
        debug_images = {**region_slice_images, **safe_assets}
        # debug_image_keys = list(debug_images.keys())
        # return DebugMeta(
        #     slice_images=debug_images,
        #     debug_image_keys=debug_image_keys,
        #     manifest=assets.get("manifest"),
        #     summary=assets.get("summary")
        #     )

        # Merge all canonical and ephemeral debug images
        # debug_images = {
        #     # ephemeral slice images
        #     **region_slice_images,
        #     # Already have segments with generated assets - comparison_debug.py:63
        #     **clean_tab_slices,
        #     **suppress_white_tab_slices,
        #     **boost_yellow_pixels_tab_slices,
        #     # canonical debug assets
        #     **safe_assets,
        # }
        # Keys = canonical assets + ephemeral slices
        debug_image_keys = list(debug_images.keys())
        
        return DebugMeta(
            slice_images=debug_images,
            debug_image_keys=debug_image_keys,
            manifest=assets.get("manifest"),
            summary=assets.get("assets").get("summary") if assets.get("assets") else None
        )

    def build_persist_data(self, debug_image_keys=None, manifest=None, summary=None) -> dict:

        g = self.geom_result

        return {
            "comparisonSubtype": (
                self.comparison_subtype.build_persist_data()
                if self.comparison_subtype else None
            ),

            "geometry": self.geometry.build_persist_data(),

            # low-level geometry engine output
            "rawGeometry": g.build_persist_data() if g else None,

            "segmentation": {
                "tabRowBounds": (
                    self.segmentation.get("tab_row_bounds").to_dict()
                    if self.segmentation and self.segmentation.get("tab_row_bounds", [])
                    else None
                ),
                "segBounds": [
                    b.to_dict() for b in self.segmentation.get("seg_bounds", [])
                ] if self.segmentation else None,
            },
            # brightness sample
            "brightness": self.brightness.brightness
                # "segBounds": [b.to_dict() for b in self.brightness.seg_bounds],
                if self.brightness else None,
            "tabSelection": self.tab_selection,
            "finalConfidence": self.final_conf,
            
            # "debugImageKeys": debug_image_keys,
            "debugManifest": manifest,
            "summary": summary
            
        }

    # def build_debug_data(self) -> dict:

    #     debug_meta = self.get_debug_image_meta()

    #     return debug_meta.slice_images
      


    # Already have segments with generated assets - comparison_debug.py:63
    # # 2. Raw tab segments
    # clean_tab_slices = {
    #     f"segmentRaw_{i}": convert_pil_to_url(img)
    #     for i, img in enumerate(self.brightness.segments)
    #     if img is not None
    # }

    # # 3. White-suppressed segments
    # suppress_white_tab_slices = {
    #     f"segmentClean_{i}": convert_pil_to_url(img)
    #     for i, img in enumerate(self.brightness.clean_segments)
    #     if img is not None
    # }

    # # 4. Yellow-boosted segments
    # boost_yellow_pixels_tab_slices = {
    #     f"segmentBoosted_{i}": convert_pil_to_url(img)
    #     for i, img in enumerate(self.brightness.boosted_segments)
    #     if img is not None
    # }



# If you want, next we can:

# review ParsedScreenshotResult

# review DebugInfo

# review persist_storage_and_repo

# review save_local_debug

# review the Firestore schema

# or walk through a full end‑to‑end example of what gets saved and what gets regenerated

    # def to_regen_payload(parsed, idx):
    #     return {
             


    #         "index": idx,

    #         "subtype": parsed.subtype,
    #     "confidence": parsed.confidence,


    #         # geometry + stats
    #         "geometry": regen_payload["geometry"],
    #         "phase_results": regen_payload["phase_results"],
    #         "stats": regen_payload["stats"],
    #         # "slices": regen_payload["slices"],
    #         "seg_bounds": regen_payload["seg_bounds"],
    #         "brightness": regen_payload["brightness"],

    #         # debug metadata
    #         "debug_image_keys": regen_payload["debug_image_keys"],
    #         "debug_manifest": regen_payload["debug_manifest"],

    #         # screenshot metadata
    #         "original_image": image_storage_path,
    #         "filename": base_name,
    #         "output_dir": getattr(ctx, "out_path", None),

    #         # pipeline metadata
    #         "auto_tuned": ctx.auto_tuned,
    #         "auto_score": ctx.auto_score,
    #         "cluster_summary": ctx.cluster_summary,
    #         "signal_stats": ctx.signal_stats,
    #         "timestamp": datetime.now(timezone.utc).isoformat(),









    #         # "geometry": self.geometry,
    #             # "slices": self.slices,
    #         # "seg_bounds": self.seg_bounds,
    #         # "brightness": self.brightness,

    #         # "stats": self.stats,
    #         # "phase_results": self.phase_results,
    #         # "subtype": self.subtype,
    #     "subtype_conf": self.subtype_conf,
    #     "geom_conf": self.geom_conf,
    #         # "debug_manifest": self.debug_payload.get("manifest") if self.debug_payload else None,
    #         # "debug_image_keys": self.debug_image_keys,
    #     }
    

    # def regenerate_from_firestore(sample_doc):
    # original_img = load_image(sample_doc["original_image"])

    # debug_ctx = DebugContext(
    #     original_img=original_img,
    #     geom=sample_doc["geometry"],
    #     tab_row_img=sample_doc["slices"].get("tab_row"),
    #     sample=BrightnessSample(
    #         seg_bounds=sample_doc["seg_bounds"],
    #         brightness=sample_doc["brightness"],
    #         # segments, clean_segments, boosted_segments can be reconstructed if needed
    #     ),
    #     comparison_subtype=ComparisonSubtypeResult(
    #         subtype=ComparisonSubtype(sample_doc["subtype"]),
    #         subtype_conf=sample_doc["subtype_conf"],
    #         geom_conf=sample_doc["geom_conf"],
    #     ),
    #     final_conf=min(sample_doc["subtype_conf"], sample_doc["geom_conf"]),
    # )

    # return generate_debug_assets(debug_ctx, ScreenType.COMPARISON)
