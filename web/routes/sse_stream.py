# web/routes/sse_stream.py
# from __future__ import annotations
# from typing import TYPE_CHECKING

# if TYPE_CHECKING:
#     from visions_geom.pipeline.processing_context import ProcessingContext

from visions_debug.utils.image import encode_png_base64
from visions_geom.debug.context import DebugContext
from visions_geom.pipeline.batch_processing import process_files_sse
from visions_geom.pipeline.processing_context import ProcessingContext
from visions_geom.results.comparison import ComparisonGeometryResult
from ..app_context import repo


# {
#   "runId": "20250225_204301",
#   "runPrefix": "unclassified_runs",

#   "phases": [
#     {
#       "name": "panel_top",
#       "threshold": 0.55,
#       "clusterType": "line",
#       "mode": "first",
#       "minWidth": 6,
#       "minStrength": 5.0,
#       "searchDir": "down"
#     },
#     {
#       "name": "tab_row",
#       "threshold": 0.45,
#       "clusterType": "line",
#       "mode": "first_next",
#       "minWidth": 4,
#       "minStrength": 5.0,
#       "minDist": 20,
#       "maxDist": 80,
#       "searchDir": "down"
#     },
#     {
#       "name": "panel_bottom",
#       "threshold": 0.50,
#       "clusterType": "any",
#       "mode": "last",
#       "minWidth": 6,
#       "minStrength": 5.0,
#       "searchDir": "down"
#     }
#   ],

#   "fileEntries": [
#     { "baseName": "sample_001" },
#     { "baseName": "sample_002" },
#     { "baseName": "sample_003" }
#   ],

#   "useOcrAssist": false,
#   "debugPipeline": true,
#   "outPath": "",

#   "autoTuned": false,
#   "autoScore": null,
#   "clusterSummary": null,
#   "signalStats": null,

#   "sampleCount": 3,
#   "processedCount": 3,

#   "timestamp": "2025-02-25T20:43:01Z"
# }

# {
#   "index": 0,
#   "filename": "sample_001",
#   "originalImage": "unclassified_runs/20250225_204301/0/original.png",

#   "screenType": "comparison",
#   "subtype": "tabs",
#   "finalConf": 0.98,

#   "parsedFields": {
#     "tabCount": 7,
#     "activeTab": "Overview"
#   },

#   "geometry": { ... },
#   "rawGeometry": { ... },
#   "segmentation": { ... },
#   "brightness": { ... },
#   "comparisonSubtype": { ... },

#   "debugImageKeys": [
#     "debug/panel_top.png",
#     "debug/tab_row.png",
#     "debug/panel_bottom.png"
#   ],

#   "timestamp": "2025-02-25T20:43:05Z"
# }

