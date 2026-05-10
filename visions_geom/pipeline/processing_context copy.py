# tests/processing_context.py

from dataclasses import dataclass, field
import time
from typing import List, Optional, Dict, Any
# from google.cloud.firestore import Client as FirestoreClient
from datetime import datetime, timezone

from visions_geom.geometry.phases import PhaseSpec
from web.routes.sse_event_emitter import EventEmitter
from web.routes.sse_manager import StreamManager

# from visions_geom.geometry.phase_spec import PhaseSpec
# firestore = FirestoreClient()

@dataclass
class FileEntry:
    tmp_path: str = ""
    base_name: str = ""

@dataclass
class ProcessingContext:
    # def __init__(use_ocr_assist: bool = False):
    #     self.use_ocr_assist = use_ocr_assist

    @property
    def comparison_phases(self):
        return [
            # ------------------------------------------------------------
            # 1. PANEL TOP
            # ------------------------------------------------------------
            PhaseSpec(
                name="panel_top",
                threshold_ratio=self.panel_top_thr,
                cluster_type="line",      # crisp UI line
                mode="first",
                min_width=6,
                min_strength=5.0,
                direction="down"
            ),

            # ------------------------------------------------------------
            # 2. TAB ROW (top + bottom red lines)
            # ------------------------------------------------------------
            PhaseSpec(
                name="tab_row",
                threshold_ratio=self.tab_thr,
                cluster_type="line",      # both edges are crisp UI lines
                mode="first_next",        # returns (top_edge, bottom_edge)
                min_width=4,
                min_strength=5.0,
                min_dist=20,
                max_dist=80,
                direction="down"
            ),

            # ------------------------------------------------------------
            # 3. PANEL BOTTOM
            # ------------------------------------------------------------
            PhaseSpec(
                name="panel_bottom",
                threshold_ratio=self.bottom_thr,
                cluster_type="any",       # faded edge, not a crisp line
                mode="last",              # same behaviour as before
                min_width=6,
                min_strength=5.0,
                direction="down"
            ),
        ]

    @property
    def selected_file(self):
        if not self.file_entries:
            return None
        return self.file_entries[self.idx]

    @property
    def image_storage_path(self):
        return  f"{self.run_prefix}/{self.run_id}/{self.idx}/original.png"

    panel_top_thr: float
    tab_thr: float
    bottom_thr: float

    # repo: Optional[Any] = None
    run_id: Optional[str] = None
    file_entries: Optional[List[FileEntry]] = field(default_factory=list)

    auto_tuned: bool = False
    auto_score: Optional[float] = None
    cluster_summary: Optional[str] = None
    signal_stats: Optional[Dict[str, Any]] = None

    # save_mode: str = "storage"   # "none", "local", "storage", "full"
    run_prefix: str = "unclassified_runs"
    use_ocr_assist: bool = False
    out_path: str = ""
    debug_pipeline: bool = True

    idx: int = 0

    # Runtime-only fields
    start_perf: float = field(default_factory=time.perf_counter)
    evt: "EventEmitter" = field(init=False)
    stream: StreamManager = field(init=False)

    @staticmethod
    def from_dict(d, init_runtime=True):
        ctx = ProcessingContext(
            panel_top_thr=d["panel_top_thr"],
            tab_thr=d["tab_thr"],
            bottom_thr=d["bottom_thr"],

            run_id=d["run_id"],
            run_prefix=d.get("run_prefix", "unclassified_runs"),

            auto_tuned=d.get("auto_tuned", False),
            auto_score=d.get("auto_score"),
            cluster_summary=d.get("cluster_summary"),
            signal_stats=d.get("signal_stats"),

            use_ocr_assist=d.get("use_ocr_assist", False),
            out_path=d.get("out_path", ""),
            debug_pipeline=d.get("debug_pipeline", True),

            file_entries=[
                FileEntry(base_name=fe["base_name"])
                for fe in d.get("file_entries", [])
            ],
        )

        if init_runtime:
            ctx.init_runtime()
            
        return ctx

    def to_dict(self):
        return {
            "panel_top_thr": self.panel_top_thr,
            "tab_thr": self.tab_thr,
            "bottom_thr": self.bottom_thr,

            "run_id": self.run_id,
            "run_prefix": self.run_prefix,

            "auto_tuned": self.auto_tuned,
            "auto_score": self.auto_score,
            "cluster_summary": self.cluster_summary,
            "signal_stats": self.signal_stats,

            "use_ocr_assist": self.use_ocr_assist,
            "out_path": self.out_path,
            "debug_pipeline": self.debug_pipeline,

            # Only store base_name, not tmp_path
            "file_entries": [
                {"base_name": fe.base_name}
                for fe in self.file_entries
            ],
        }

    def clone_with(self, **overrides):
        """
        Returns a new ProcessingContext with the given fields overridden.
        """
        params = self.to_dict()
        params.update(overrides)
        ctx = ProcessingContext(**params)
        ctx.init_runtime()
        return ctx
    
    def init_runtime(self):
        self.evt = EventEmitter(self)
        self.stream = StreamManager(self)
        self.start_perf = time.perf_counter()


    def __post_init__(self):
        pass  # no automatic runtime init
