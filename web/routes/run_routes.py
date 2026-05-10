from dataclasses import asdict
import json
from flask import Blueprint, request, jsonify
from flask import Response, stream_with_context

from visions_debug.utils.image import encode_png_base64
from visions_geom.geometry.phases import PhaseSpec
from visions_geom.pipeline.processing_context import FileEntry, ProcessingContext
from visions_geom.pipeline.run_executor import RunExecutor
# from web.routes.sse_stream import event_stream

from ..app_context import repo, construct_ctx

from visions_geom.pipeline.batch_processing import ( 
    # process_files,
    # process_files_sse,
    upload_files,
    validate_file_entries,
)

run_bp = Blueprint("run", __name__)

# ------------------------------------------------------------
# SERVICE HEALTH CHECK
# ------------------------------------------------------------
def check_services():
    try:
        repo.runs.col.limit(1).get()
        repo.storage.bucket.exists()
        return True
    except Exception:
        return False


# ------------------------------------------------------------
# RUN SINGLE OR BATCH
# ------------------------------------------------------------

@run_bp.post("/run")
def run_scan():
    try:
        ctx = construct_ctx(request)

        if not ctx.run_id:
            return jsonify({"status": "error", "message": "No runId provided"}), 400

        file_entries = validate_file_entries(ctx)

        if not file_entries:
            return jsonify({"status": "error", "message": "No file metadata provided"}), 400

        res = repo.runs.create_run(ctx.run_id, {
            **ctx.build_persist_data(),
            "status": "queued"
        })
        
        return jsonify({    
            "status": "complete",
            "runId": ctx.run_id
        }), 200

    except Exception as e:
        return jsonify({"status": "error", "error": str(e)}), 500
    
def run_scan_upload():
    try:
        if not check_services():
            return jsonify({
                "status": "error",
                "message": "Backend services unavailable (Firestore/Storage)"
            }), 503

        ctx = construct_ctx(request)

        if not ctx.file_entries:
            return jsonify({
                "status": "error",
                "message": "No files uploaded"
            }), 400

        # 1. Create run doc BEFORE uploading files
        repo.runs.create_run(ctx.run_id, {
            **ctx.to_dict(),
            "sampleCount": None,
            "processedCount": 0,
        })

        # 2. Upload files
        payload = upload_files(ctx)

        # 3. Update sample count
        repo.runs.update_run(ctx.run_id, {
            "sampleCount": len(ctx.file_entries)
        })

        return {
            "status": "complete",
            "payload": payload
        }, 200

    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "payload": None
        }, 500


    # # Convert ParsedComparisonResult to dict for JSON
    # payload = [asdict(r["parsed"]) for r in debug_samples]
    # return jsonify({
    #     "run_id": run_id,
    #     "status": "complete",
    #     "count": len(debug_samples),
    #     "payload": payload
    # })

@run_bp.get("/runs/<run_id>/stream")
def run_scan_stream(run_id):
    try:
        if not check_services():
            return jsonify({
                "status": "error",
                "message": "Backend services unavailable (Firestore/Storage)"
            }), 503

        version_id = request.args.get("versionId")
        run_doc = repo.runs.get(run_id, version_id)

        if not run_doc:
            return jsonify({
                "status": "error",
                "message": f"Run {run_id} not found"
            }), 404

        ctx = ProcessingContext.from_db(run_doc)
        ctx.version_id = version_id

        # Override phases
        override_json = request.args.get("overridePhases")
        override_phases = None
        if override_json:
            override_raw = json.loads(override_json)
            override_phases = [PhaseSpec.from_db(p) for p in override_raw]

        # Assets-only mode
        assets_only = request.args.get("regen") is not None

        executor = RunExecutor(ctx=ctx, repo=repo)

        return Response(
            stream_with_context(
                executor.event_stream(
                    override_phases=override_phases,
                    assets_only=assets_only
                )
            ),
            mimetype="text/event-stream"
        )

    except Exception as e:
        return Response(
            f"event: run_error\ndata: {json.dumps({'error': str(e)})}\n\n",
            mimetype="text/event-stream",
            status=500
        )

# ------------------------------------------------------------
# RUN DETAILS
# ------------------------------------------------------------
@run_bp.get("/run/<run_id>")
def run_details(run_id):
    run_doc = repo.runs.get_run(run_id)
    if not run_doc:
        return jsonify({"error": "run not found"}), 404

    samples = repo.samples.list_samples(run_id)

    return jsonify({
        "run": run_doc,
        "samples": samples
    })


# ------------------------------------------------------------
# RECENT RUNS
# ------------------------------------------------------------
@run_bp.get("/recent")
def recent_runs():
    return jsonify(repo.runs.list_recent())


@run_bp.get("/run/<run_id>/sample/<index>/assets")
def regenerate_assets(run_id, index):
    try:
        # Validate index
        try:
            index = int(index)
        except ValueError:
            return jsonify({"error": "sample_index must be an integer"}), 400

        # Fetch run metadata
        run_meta = repo.runs.get_run(run_id)
        if not run_meta:
            return jsonify({"error": f"run '{run_id}' not found"}), 404

        # Fetch sample metadata
        sample_meta = repo.samples.get_sample(run_id, index)
        if not sample_meta:
            return jsonify({"error": f"sample {index} not found in run '{run_id}'"}), 404

        # Validate original image URL
        original_url = sample_meta.get("original")
        if not original_url:
            return jsonify({"error": "sample has no original image URL"}), 400

        # Perform regeneration
        from visions_geom.debug.regenerate import regenerate_from_metadata
        assets = regenerate_from_metadata(run_meta, sample_meta)

        # If regeneration returned an error dict
        if isinstance(assets, dict) and "error" in assets:
            return jsonify(assets), 400

        # Encode PIL images
        encoded = {
            key: "data:image/png;base64," + encode_png_base64(img)
            for key, img in assets.items()
        }

        return jsonify({
            "run_id": run_id,
            "sample_index": index,
            "assets": encoded
        })

    except Exception as e:
        # Catch-all for unexpected errors
        return jsonify({
            "error": "regeneration_failed",
            "details": str(e)
        }), 500

@run_bp.delete("/run/<run_id>")
def delete_run(run_id):
    try:
        # 1. Fetch the doc first to get the 'run_prefix'
        run_doc = repo.runs.get_base_doc(run_id) 
        if not run_doc:
            return jsonify({"status": "error", "message": "Run not found"}), 404
        
        prefix = run_doc.get("run_prefix", "unclassified_runs")

        # 2. Delete the Firestore record
        repo.runs.delete(run_id)

        # 3. Delete the Storage assets
        repo.storage.delete_run_folder(prefix, run_id)

        return jsonify({"status": "success", "message": f"Run {run_id} deleted"}), 200

    except Exception as e:
        return jsonify({"status": "error", "error": str(e)}), 500
