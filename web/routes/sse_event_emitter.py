# web\routes\sse_event_emitter.py
from __future__ import annotations
from typing import TYPE_CHECKING
from datetime import datetime, timezone
import time
import json

if TYPE_CHECKING:
    from visions_geom.pipeline.processing_context import ProcessingContext

class EventEmitter:
    def __init__(self, ctx: ProcessingContext):
        self.ctx = ctx

    def __call__(self, event_name: str, data=None):
        return sse_event(event_name, data, ctx=self.ctx)

    # --- Optional syntactic sugar ---
    def start(self, phase: str, data=None):
        return self(f"{phase}_start", data)

    def end(self, phase: str, data=None):
        return self(f"{phase}_end", data)

    def phase(self, phase: str, data=None):
        return self(f"phase_{phase}", data)

def sse_event(event_name, data=None, ctx: ProcessingContext=None):
    try:
        payload = data.copy() if isinstance(data, dict) else {}
        
        payload["event"] = event_name
        
        # Timing metadata
        payload["ts"] = datetime.now(timezone.utc).isoformat()
        payload["tMs"] = int((time.perf_counter() - ctx.start_perf) * 1000) if ctx else None

        if ctx is not None:
            payload["runId"] = ctx.run_id
            if ctx.sample_idx is not None:
                payload["sampleId"] = ctx.sample_idx
                payload["filename"] = ctx.selected_file.base_name
            
        # Build SSE frame
        frame = f"data: {json.dumps(payload)}\n\n"
        encoded = frame.encode("utf-8")
        return encoded
    except Exception:
        frame = f"data: {json.dumps({"error": "unable to parse sse_event"})}\n\n"

        return frame.encode("utf-8")
