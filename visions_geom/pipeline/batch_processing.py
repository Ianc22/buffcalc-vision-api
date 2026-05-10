
# visions_geom/pipeline/batch_processing.py

from dataclasses import asdict
from io import BytesIO
import os
from typing import List
from PIL import Image
from datetime import datetime, timezone

from visions_geom.debug.context import DebugContext
# from visions_geom.debug.draw.registry import generate_debug_assets
from visions_geom.pipeline.processing_context import FileEntry, ProcessingContext
from visions_geom.debug.montage_components import build_components_dict


from visions_geom.debug.montage import build_montage
# from visions_geom.geometry.auto_tune import auto_tune_thresholds
from visions_geom.classifier.classify_by_geometry import classify_screen
from visions_geom.results.classification import ClassifyScreenshotResult
from visions_geom.results.comparison import DebugMeta
from visions_geom.results.debug_info import DebugInfo
from visions_geom.results.parsed import ParsedScreenshotResult
from web.app_context import GEOMETRY_TEST_OUTPUT as OUTPUT_ROOT, repo
# from web.routes.sse_manager import stream_with_final

VALID_EXT = {".jpg", ".jpeg", ".png"}

def process_files_sse(ctx: ProcessingContext):

    processed_count = 0

    for idx, entry in enumerate(ctx.file_entries):
        try:
            # ctx.idx = idx
            ctx.sample_idx = entry.sample_idx

            yield ctx.evt("sample_start", {
                "entryIdx": idx,
            })

            path = ctx.image_storage_path 
            screenshot = load_from_storage(path)

            # STREAM ALL EVENTS FROM THE GENERATOR
            gen = classify_screen(ctx, screenshot)
            classified: ClassifyScreenshotResult = (
                yield from ctx.stream.wrap(gen, "classify_screen")
            )
            
            if ctx.debug_pipeline:
                yield ctx.evt("step_debug_ready")
                handle_debug(ctx, classified, screenshot)

            screenshot.close()

            gen = persist_to_repo(ctx, classified, entry.base_name)
            yield from ctx.stream.wrap(gen)

            processed_count += 1

            yield ctx.evt("sample_complete", {
                "images": ctx.debug_meta.slice_images if ctx.debug_meta else None,
                "debugManifest": ctx.debug_meta.manifest if ctx.debug_meta else None,
                "summary": ctx.debug_meta.summary if ctx.debug_meta else None,
            })

        except Exception as e:
            yield ctx.evt("sample_error", {
                "filename": entry.base_name,
                "error": str(e),
            })
            # TODO:
            # update_run_doc(ctx, processed_count, "error")

    update_run_doc(ctx, processed_count, "complete")

    yield finalise_stream(ctx, processed_count)

def finalise_stream(ctx: ProcessingContext, processed_count: int):
    return {
        "_final": True,
        "runId": ctx.run_id,
        "sampleCount": ctx.sample_count,
        "processedCount": processed_count,
    }

def update_run_doc(ctx: ProcessingContext, processed_count: int, status: str):
    repo.runs.update_run(ctx.run_id,
        {
            "sampleCount": ctx.sample_count,
            "processedCount": processed_count,
            "status": status
        }
    )

def handle_debug(
        ctx: ProcessingContext, 
        classified: ClassifyScreenshotResult,
        screenshot: Image.Image
    ) -> DebugMeta:
    if classified and classified.geom:
        geom = classified.geom
            
        debug_ctx = DebugContext(
            original_img=screenshot,
            screen_type=classified.screen_type,
            geom_result=geom,
        )
        
        ctx.debug_meta = geom.get_debug_image_meta(debug_ctx)
        # geom.get_debug_image_meta(debug_ctx)
        # return geom.debug_meta.slice_images

def load_from_storage(path: str, return_blob=False):
    return repo.storage.download_with_retry(path, return_blob)

def validate_file_entries(ctx: ProcessingContext):
    errors = []
    file_entries = []

    for idx, entry in enumerate(ctx.file_entries):
        ctx.sample_idx = sample_idx = entry.sample_idx
        base_name = entry.base_name
        storage_path = ctx.image_storage_path
        
        entry_details = {
            "index": idx,
            "base_name": base_name,
            "sample_idx": sample_idx,
            "storage_path": storage_path
        }

        try:
            blob = load_from_storage(storage_path, True)

            if not blob:
                entry_details["type"] = "File Does Not Exist"
                errors.append(entry_details)
            else:
                org_file_name = blob.metadata["originalName"]
                names_differ = org_file_name != base_name
                if names_differ:
                    entry_details["type"] = "File Name Does Not Match"
                    entry_details["org_file_name"] = org_file_name
                    errors.append(entry_details)
                else:
                    file_entries.append(
                        FileEntry(
                            sample_idx=sample_idx,
                            base_name=base_name,
                        ))

        except Exception as e:
            entry_details["error"] = str(e)
            errors.append(entry)

    # TODO: handle errors[]
    
    return file_entries


def upload_files(ctx: ProcessingContext):
    errors = []

    for idx, entry in enumerate(ctx.file_entries):
        tmp_path = entry.tmp_path
        base_name = entry.base_name

        try:
            screenshot = Image.open(tmp_path)
            ctx.sample_idx = idx

            persist_storage(ctx, screenshot)

        except Exception as e:
            errors.append({
                "index": idx,
                "filename": base_name,
                "error": str(e)
            })

    payload = {
        "runId": ctx.run_id,
        "count": len(ctx.file_entries)
    }

    if errors:
        payload["errors"] = errors

    return payload


def persist_to_repo(
    ctx: ProcessingContext,
    classified: ClassifyScreenshotResult,
    base_name: str
):
    if not repo.samples or not ctx.run_id:
        return  # fine — generator ends immediately

    yield ctx.evt("step_write_firestore")

    doc_data = {
        "index": ctx.sample_idx,
        "screenType": classified.screen_type,
        "subtype": classified.geom.comparison_subtype.subtype,
        "finalConf": classified.geom.final_conf,
        # "parsedFields": classified.parsed_fields,
        "originalImage": ctx.image_storage_path,
        "filename": base_name,
        # TODO: ctx.time_stamp | 
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }

    if ctx.debug_pipeline:
        geom = classified.geom if classified and classified.geom else None
        if geom:
            debug_data = geom.build_persist_data(
                debug_image_keys=ctx.debug_meta.debug_image_keys,
                manifest=ctx.debug_meta.manifest,
                summary=ctx.debug_meta.summary
            )
            doc_data.update(debug_data)

        doc_data.update({
            "autoTuned": ctx.auto_tuned,
            "autoScore": ctx.auto_score,
            "clusterSummary": ctx.cluster_summary,
            "signalStats": ctx.signal_stats,
        })

    write_result = repo.samples.log_sample(ctx.run_id, ctx.sample_idx, doc_data, ctx.version_id)

    # If you want to return something:
    return write_result.update_time

def persist_storage(ctx: ProcessingContext, screenshot: Image.Image):
 
    # image_storage_path = None
    # Upload original screenshot to Storage
    if repo.storage and ctx.run_id:
        # yield ctx.evt("step_upload_original", {
        #     "runId": ctx.run_id,
        #     "index": idx
        # })

        repo.storage.upload_pil_image(
            # prefix=ctx.run_prefix,
            run_id=ctx.run_id,
            sample_id=str(ctx.sample_idx),
            pil_img=screenshot,
            kind="original"
        )

    # # Always log metadata
    # gen = persist_to_repo(ctx, idx, parsed, image_storage_path, base_name)

    # yield from ctx.stream.wrap(gen)

    return None


def save_local_debug(ctx: ProcessingContext, screenshot, screen_result: ParsedScreenshotResult):
    """
    Saves all local debug artifacts when save_mode == 'local'.
    Includes:
      - original screenshot
      - slices
      - montage
      - (future) debug overlays
    """

    inner = screen_result.result
    fname = ctx.run_id
    base = ctx.file_entries

    # Ensure output directory exists
    ctx.out_path = os.path.join(OUTPUT_ROOT, "web", fname)
    os.makedirs(ctx.out_path, exist_ok=True)

    # 1. Save screenshot
    screenshot.save(os.path.join(ctx.out_path, f"{base}.png"))

    # 2. Save slices (comparison only)
    if inner and inner.slices:
        for name, img in inner.slices.items():
            img.save(os.path.join(ctx.out_path, f"{fname}_{name}.png"))

    # 3. Build montage
    components = build_components_dict(
        results_dir=ctx.out_path,
        fname=fname,
        classification_result=screen_result,
        screenshot=screenshot
    )
    montage_path = os.path.join(ctx.out_path, f"{fname}_montage.png")
    build_montage(montage_path, components)

    # 4. Save debug overlays (future)
    # if hasattr(screenshot, "debug_images"):
    #     for key, img in screenshot.debug_images.items():
    #         if img is not None:
    #             img.save(os.path.join(ctx.out_path, f"{fname}_{key}.png"))

    return ctx.out_path

def run_classification_batch(ctx: ProcessingContext):
    results = []
    batch_files = repo.storage.get_batch_files(ctx.run_prefix)

    for index, file_path in enumerate(batch_files):
        base_name = os.path.splitext(os.path.basename(file_path))[0]

        ctx_file = ctx.clone_with(
            file_entries=[FileEntry(base_name=base_name)],
            idx=0
        )

        result = process_files_sse(ctx_file)
        results.append(result)

    return results

def run_threshold_sweep(ctx: ProcessingContext, sweep_values):
    """
    Runs multiple batch runs, each with a different threshold.
    Returns a list of run IDs.
    """
    run_ids = []

    for value in sweep_values:
        ctx_sweep = ctx.clone_with(
            panel_top_thr=value,
            run_id=datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        )

        repo.runs.create_run(ctx_sweep.run_id, {
            **ctx_sweep.to_dict(),
            "sampleCount": 0,
            "sweepValue": value
        })

        results = run_classification_batch(ctx_sweep)

        repo.runs.update_run(ctx_sweep.run_id, {
            "sampleCount": len(results)
        })

        run_ids.append(ctx_sweep.run_id)

    return run_ids


# def process_files(ctx: ProcessingContext):

#     debug_samples = []
#     errors = []

#     for idx, entry in enumerate(ctx.file_entries):
#         tmp_path = entry["tmp_path"]
#         base_name = entry["base_name"]

#         try:
#             screenshot = Image.open(tmp_path)
#             ctx.idx = idx

#             parsed = classify_screen(ctx, screenshot)

#             persist_storage_and_repo(ctx, screenshot, base_name, idx, parsed)

#             if ctx.debug_pipeline:
#                 debug_samples.append({
#                     "index": idx,
#                     "images": parsed.geom.build_debug_data()
#                 })

#             # if ctx.save_mode == "local":
#             #     save_local_debug(ctx, screenshot, parsed)

#         except Exception as e:
#             errors.append({
#                 "index": idx,
#                 "filename": base_name,
#                 "error": str(e)
#             })

#     repo.runs.update_run(ctx.run_id, {"sampleCount": len(debug_samples)})

#     payload = {
#         "runId": ctx.run_id,
#         "count": len(debug_samples)
#     }

#     if ctx.debug_pipeline:
#         # # Convert ParsedComparisonResult to dict for JSON
#         # payload = [asdict(r["parsed"]) for r in debug_samples]
#         # payload["debugSamples"] = [asdict(r for r in debug_samples)]
#         payload["debugSamples"] = debug_samples

#     if errors:
#         payload["errors"] = errors
    
#     return payload