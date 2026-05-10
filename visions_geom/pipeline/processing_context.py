# tests/processing_context.py

from dataclasses import dataclass, field
import time
from typing import List, Optional, Dict, Any

from visions_geom.geometry.phases import PhaseSpec
from visions_geom.results.comparison import DebugMeta
from web.routes.sse_event_emitter import EventEmitter
from web.routes.sse_manager import StreamManager


@dataclass
class FileEntry:
    sample_idx: int = 0
    base_name: str = ""
    # storage_path: str = ""
    # tmp_path: str = ""
    
    @staticmethod
    def from_dict(d: dict, init_runtime=True):
        """Map FileEntry from UI. / Rehydrate FileEntry from Firestore."""
        fileEntry = FileEntry(
            sample_idx=int(d["sampleId"]),
            base_name=d.get("baseName", ""),
            # entry_idx=d.get("entryIdx", ""),
            # storage_path=d.get("storagePath", ""),
        )
        return fileEntry

@dataclass
class ProcessingContext:
    """
    Immutable run context describing:
    - PhaseSpecs (full geometry DSL)
    - run metadata
    - file list
    - debug flags

    Runtime-only fields (evt, stream, start_perf) are initialized via init_runtime().
    """

    # ------------------------------------------------------------
    # Core geometry configuration (PhaseSpec DSL)
    # ------------------------------------------------------------
    phases: List[PhaseSpec]

    # ------------------------------------------------------------
    # Run metadata
    # ------------------------------------------------------------
    run_id: Optional[str] = None
    run_prefix: str = "unclassified_runs"
    version_id: Optional[str] = None

    # ------------------------------------------------------------
    # File list
    # ------------------------------------------------------------
    file_entries: List[FileEntry] = field(default_factory=list)

    # Index of current file during SSE processing
    # idx: Optional[int] = None
    # Actual sample index/id
    sample_idx: Optional[int] = None

    # ------------------------------------------------------------
    # Optional tuning metadata
    # ------------------------------------------------------------
    auto_tuned: bool = False
    auto_score: Optional[float] = None
    cluster_summary: Optional[str] = None
    signal_stats: Optional[Dict[str, Any]] = None

    # ------------------------------------------------------------
    # Flags
    # ------------------------------------------------------------
    use_ocr_assist: bool = False
    out_path: str = ""
    debug_pipeline: bool = False

    # ------------------------------------------------------------
    # Runtime-only fields
    # ------------------------------------------------------------
    start_perf: float = field(default_factory=time.perf_counter)
    evt: "EventEmitter" = field(init=False)
    stream: StreamManager = field(init=False)

    time_stamp: Optional[str] = None
    processed_count: Optional[int] = None
    debug_meta: Optional[DebugMeta] = None

    # ------------------------------------------------------------
    # Derived properties
    # ------------------------------------------------------------
    @property
    def sample_count(self) -> int:
        return len(self.file_entries)
    
    @property
    def comparison_phases(self) -> List[PhaseSpec]:
        """Return the PhaseSpec list exactly as configured."""
        return self.phases

    @property
    def selected_file(self) -> FileEntry:
        if not self.file_entries:
            return None
        return self.file_entries[self.sample_idx]

    @property
    def image_storage_path(self):
        # return f"{self.run_prefix}/{self.run_id}/{self.idx}/original.png"
        return f"{self.run_id}/{self.sample_idx}/original.png"

    # ------------------------------------------------------------
    # Persistence
    # ------------------------------------------------------------
    def build_persist_data(self) -> dict:
        """Persistable run context (no runtime fields)."""
        return {
            "runId": self.run_id,
            "runPrefix": self.run_prefix,

            "phases": [ps.build_persist_data() for ps in self.phases],

            "autoTuned": self.auto_tuned,
            "autoScore": self.auto_score,
            "clusterSummary": self.cluster_summary,
            "signalStats": self.signal_stats,

            "useOcrAssist": self.use_ocr_assist,
            "debugPipeline": self.debug_pipeline,

            "fileEntries": [
                # {"base_name": fe.base_name}
                {"sampleId": fe.sample_idx, "baseName": fe.base_name, "events": []}
                for fe in self.file_entries
            ],
            "sampleCount": len(self.file_entries),
            "processedCount": self.processed_count,
            "timestamp": self.time_stamp
        }

    def to_dict(self) -> dict:
        """Persistable run context (no runtime fields)."""
        return {
            "run_id": self.run_id,
            "run_prefix": self.run_prefix,

            "phases": [ps.build_persist_data() for ps in self.phases],
            "file_entries": [
                {
                    "sample_idx": fe.sample_idx,
                    "base_name": fe.base_name
                }
                for fe in self.file_entries
            ],

            "debug_pipeline": self.debug_pipeline,

            "auto_tuned": self.auto_tuned,
            "auto_score": self.auto_score,
            "use_ocr_assist": self.use_ocr_assist,

            "cluster_summary": self.cluster_summary,
            "signal_stats": self.signal_stats,
            
            "processed_count": self.processed_count,
            "sample_count": self.sample_count,
            "time_stamp": self.time_stamp
        }

    @staticmethod
    def from_db(d: dict, init_runtime=True):
        """Rehydrate ProcessingContext from Firestore."""
        ctx = ProcessingContext(
            run_id=d["runId"],
            run_prefix=d.get("runPrefix", "unclassified_runs"),

            phases=[PhaseSpec.from_db(ps) for ps in d.get("phases", [])],
            file_entries=[
                FileEntry(
                    sample_idx=int(fe["sampleId"]),
                    base_name=fe["baseName"]
                )
                for fe in d.get("fileEntries", [])
            ],

            debug_pipeline=d.get("debugPipeline", False),

            auto_tuned=d.get("autoTuned", False),
            auto_score=d.get("autoScore"),
            use_ocr_assist=d.get("useOcrAssist", False),

            cluster_summary=d.get("clusterSummary"),
            signal_stats=d.get("signalStats"),

            processed_count=d.get("processedCount", None),
            
            time_stamp= d.get("timeStamp", "")
        )

        if init_runtime:
            ctx.init_runtime()

        return ctx

    @staticmethod
    def from_dict(d: dict, init_runtime=True):
        """Rehydrate ProcessingContext from Firestore."""
        ctx = ProcessingContext(
            run_id=d["run_id"],
            run_prefix=d.get("run_prefix", "unclassified_runs"),

            phases=[PhaseSpec.from_db(ps) for ps in d.get("phases", [])],
            file_entries=[
                FileEntry(
                    sample_idx=int(fe["sample_idx"]),
                    base_name=fe["base_name"]
                )
                for fe in d.get("file_entries", [])
            ],

            debug_pipeline=d.get("debug_pipeline", False),

            auto_tuned=d.get("auto_tuned", False),
            auto_score=d.get("auto_score"),
            use_ocr_assist=d.get("use_ocr_assist", False),

            cluster_summary=d.get("cluster_summary"),
            signal_stats=d.get("signal_stats"),

            processed_count=d.get("processed_count", None),
            
            time_stamp= d.get("time_stamp")

        )

        if init_runtime:
            ctx.init_runtime()

        return ctx

    # ------------------------------------------------------------
    # Override mode
    # ------------------------------------------------------------
    def clone_with(self, **overrides):
        """
        Create a new ProcessingContext with overridden fields.
        Used for override mode (phases, flags, etc.).
        """
        params = self.to_dict()
        params.update(overrides)

        ctx = ProcessingContext.from_dict(params, init_runtime=False)
        ctx.init_runtime()
        return ctx
    
    # def clone_with(self, **overrides):
    #     """
    #     Returns a new ProcessingContext with the given fields overridden.
    #     """
    #     params = self.to_dict()
    #     params.update(overrides)
    #     ctx = ProcessingContext(**params)
    #     ctx.init_runtime()
    #     return ctx

    # ------------------------------------------------------------
    # Runtime initialization
    # ------------------------------------------------------------
    def init_runtime(self):
        self.evt = EventEmitter(self)
        self.stream = StreamManager(self)
        self.start_perf = time.perf_counter()

    def __post_init__(self):
        pass
