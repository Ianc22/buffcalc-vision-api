from flask import Request
import os
from datetime import datetime, timezone
from google.cloud.firestore import Client as FirestoreClient
from google.cloud.storage import Client as StorageClient

from db.repositories.vision_repository import VisionRepository
from visions_geom.geometry.phases import PhaseSpec
from visions_geom.pipeline.processing_context import FileEntry, ProcessingContext

os.environ.setdefault("FIRESTORE_EMULATOR_HOST", "localhost:8080")
os.environ.setdefault("STORAGE_EMULATOR_HOST", "http://localhost:9199")
os.environ.setdefault("GCLOUD_PROJECT", "aoem-buffcalc")
os.environ.setdefault("GOOGLE_CLOUD_PROJECT", "aoem-buffcalc")
# --- Project root ---
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

TEST_OUTPUT_ROOT = os.path.join(ROOT, "tests/output")
GEOMETRY_TEST_OUTPUT = os.path.join(TEST_OUTPUT_ROOT, "geometry_test")
HORIZONTAL_TEST_OUTPUT = os.path.join(TEST_OUTPUT_ROOT, "horizontal_test")
SCREENSHOT_DIR = os.path.join(ROOT, "screenshots")

firestore = FirestoreClient(project="aoem-buffcalc")
storage = StorageClient(project="aoem-buffcalc")
repo = VisionRepository(firestore, storage, "buffcalc-geometry-tests")

def construct_ctx(request: Request):
    time_stamp = datetime.now(timezone.utc)
    data = request.json
    run_id = data.get('runId')
    # run_id = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
   
    # ------------------------------------------------------------
    # 1. Load PhaseSpecs from client OR use defaults
    # ------------------------------------------------------------
    phases_json = data.get("phases")
    phases = from_db(phases_json)

    # ------------------------------------------------------------
    # 2. Load FileEntries
    # ------------------------------------------------------------
    file_entries_json = data.get('fileEntries', [])
    file_entries = from_dict(file_entries_json)

    # ------------------------------------------------------------
    # 3. Load metadata
    # ------------------------------------------------------------
    prefix = data.get("prefix", "unclassified_runs")
    debug_pipeline = data.get("debug_pipeline", False)
    use_ocr_assist = data.get("use_ocr_assist", False)

    # ------------------------------------------------------------
    # 4. Construct ProcessingContext
    # ------------------------------------------------------------
    ctx = ProcessingContext(
        run_id=run_id,
        phases=phases,
        file_entries=file_entries,
        run_prefix=prefix,
        use_ocr_assist=use_ocr_assist,
        debug_pipeline=debug_pipeline,
        time_stamp=time_stamp
    )

    # ctx.init_runtime()
    return ctx

def from_db(phases_json):
    return [PhaseSpec.from_db(p) for p in phases_json]

def from_dict(file_entries_json):
    return [FileEntry.from_dict(p) for p in file_entries_json]

# ------------------------------------------------------------
# Legacy - 2. Load uploaded files
# ------------------------------------------------------------
# uploaded_files = request.files.getlist("files")
# file_entries = []

# for f in uploaded_files:
#     with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as tmp:
#         f.save(tmp.name)
#         file_entries.append(FileEntry(
#             tmp_path=tmp.name,
#             base_name=os.path.splitext(f.filename)[0]
#         ))

# def comparison_phases(
#           panel_top_thr,
#           tab_thr,
#           bottom_thr
#           ):
#         return [
#             # ------------------------------------------------------------
#             # 1. PANEL TOP
#             # ------------------------------------------------------------
#             PhaseSpec(
#                 name="panel_top",
#                 threshold=panel_top_thr,
#                 cluster_type="line",      # crisp UI line
#                 mode="first",
#                 min_width=6,
#                 min_strength=5.0,
#                 search_dir="down"
#             ),

#             # ------------------------------------------------------------
#             # 2. TAB ROW (top + bottom red lines)
#             # ------------------------------------------------------------
#             PhaseSpec(
#                 name="tab_row",
#                 threshold=tab_thr,
#                 cluster_type="line",      # both edges are crisp UI lines
#                 mode="first_next",        # returns (top_edge, bottom_edge)
#                 min_width=4,
#                 min_strength=5.0,
#                 min_dist=20,
#                 max_dist=80,
#                 search_dir="down"
#             ),

#             # ------------------------------------------------------------
#             # 3. PANEL BOTTOM
#             # ------------------------------------------------------------
#             PhaseSpec(
#                 name="panel_bottom",
#                 threshold=bottom_thr,
#                 cluster_type="any",       # faded edge, not a crisp line
#                 mode="last",              # same behaviour as before
#                 min_width=6,
#                 min_strength=5.0,
#                 search_dir="down"
#             ),
#         ]
