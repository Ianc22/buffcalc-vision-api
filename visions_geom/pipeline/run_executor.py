# visions_geom/pipeline/run_executor.py

from typing import Optional

import logging

from visions_geom.debug.draw.registry import generate_debug_assets
from visions_geom.pipeline.batch_processing import process_files_sse
from visions_geom.pipeline.processing_context import ProcessingContext
from visions_geom.results.comparison import ComparisonGeometryResult
from visions_geom.debug.context import DebugContext
# from visions_geom.debug.assets import generate_debug_assets
from visions_geom.pipeline.comparison_pipeline import ComparisonPipeline
# from visions_geom.storage.loaders import load_from_storage, load_original_image
from db.repositories.vision_repository import VisionRepository
from visions_geom.types.screen_type import ScreenType
# from visions_geom.types import ScreenType

class RunExecutor:
    """
    Orchestrates all run modes using the unified versioned pipeline:

    - New run:
        processedCount is None, idx is None, version_id is None
        → process_files_sse
        → save base samples

    - Versioned run (override / versionId):
        processedCount is not None, idx is not None, ctx.version_id set
        → process_files_sse
        → save sample versions under /samples/{id}/versions/{versionId}
        → ctx overrides (phases, flags) stored in /runs/{runId}/versions/{versionId}

    - Replay / assets-only:
        → load geometry from samples or sample versions
        → regenerate debug assets
        → no DB writes
    """

    def __init__(self, ctx: ProcessingContext, repo: VisionRepository):
        self.ctx = ctx
        self.repo = repo

    # ------------------------------------------------------------
    # SSE entrypoint
    # ------------------------------------------------------------
    def event_stream(
        self,
        override_phases: Optional[list] = None,
        assets_only: bool = False,
    ):
        """
        Unified entrypoint:

        - assets_only = True:
            → regenerate assets from stored geometry

        - override_phases provided:
            → clone ctx with phases override
            → expect ctx.version_id to be set by caller (or created upstream)
            → run full pipeline (versioned run)

        - ctx.version_id set:
            → versioned run (phases already loaded/merged)

        - ctx.processedCount is None:
            → new run

        - else:
            → replay (no geometry recompute)
        """

        try:
            ctx = self.ctx
            
            # 0. Assets-only: no geometry recompute, just regen from stored metadata
            if assets_only:
                yield from self._stream_assets_only(ctx)
                return

            # 1. Apply override phases if provided (versioned run)
            if override_phases:
                ctx = ctx.clone_with(phases=override_phases)
                self.ctx = ctx  # keep in sync

            # 2. Determine mode
            is_new_run = ctx.processed_count is None
            has_version = bool(getattr(ctx, "version_id", None))

            # yield ctx.evt("run_id")
            yield ctx.evt("run_loaded")
            yield ctx.evt.start("run")

            if is_new_run or has_version:
                # New run or versioned run both go through the same pipeline;
                # persistence logic (base vs versioned samples) is handled in persist_to_repo
                gen = self._stream_run(ctx)
            else:
                # Replay: no geometry recompute, just regenerate assets from stored geometry
                gen = self._stream_replay(ctx)

            payload = yield from ctx.stream.wrap(gen)
            yield ctx.evt.end("run", payload)

        except GeneratorExit as e:
            logging.info('GeneratorExit',e)

        except Exception as e:
            yield ctx.evt("run_error", {"error": str(e)})

    # ------------------------------------------------------------
    # New / Versioned run (full pipeline)
    # ------------------------------------------------------------
    def _stream_run(self, ctx: ProcessingContext):
        """
        New run or versioned run:
        - Run full classification pipeline on all samples
        - Persist geometry + metadata via process_files_sse/persist_to_repo
        - Emit SSE events
        """
        yield ctx.evt("first_run_start", {"runId": ctx.run_id})

        gen = process_files_sse(ctx)
        result = yield from ctx.stream.wrap(gen, "first_run")

        yield ctx.evt("first_run_complete", result)
        return result

    # ------------------------------------------------------------
    # Replay (no recompute, just regenerate assets)
    # ------------------------------------------------------------
    def _stream_replay(self, ctx: ProcessingContext):
        """
        Replay mode:
        - Load stored geometry (base or versioned sample)
        - Regenerate debug assets
        - Emit SSE events
        """
        version_id = getattr(ctx, "version_id", None)

        yield ctx.evt("replay_start", {"versionId": version_id})

        sample_doc = self.repo.samples.get_sample(
            ctx.run_id,
            ctx.sample_idx,
            version_id,
        )
        if not sample_doc:
            yield ctx.evt("replay_error", {"error": "sample not found"})
            return {"error": "sample not found"}

        stored_geom = sample_doc.get("geometry")
        if not stored_geom:
            yield ctx.evt("replay_error", {"error": "sample has no geometry"})
            return {"error": "sample has no geometry"}

        geom_result = ComparisonGeometryResult.from_stored(stored_geom)

        debug_ctx = DebugContext(
            # TODO:
            # original_img=load_original_image(ctx),
            geom_result=geom_result,
        )

        debug_assets = generate_debug_assets(debug_ctx, ScreenType.COMPARISON)

        payload = {
            "versionId": version_id,
            "assets": debug_assets,
        }

        yield ctx.evt("replay_complete", payload)
        return payload

    # ------------------------------------------------------------
    # Assets-only (no SSE run lifecycle, just regeneration)
    # ------------------------------------------------------------
    def _stream_assets_only(self, ctx: ProcessingContext):
        """
        Assets-only mode:
        - Load stored geometry (base or versioned sample)
        - Regenerate debug assets
        - Yield a single event with assets
        """
        version_id = getattr(ctx, "version_id", None)

        sample_doc = self.repo.samples.get_sample(
            ctx.run_id,
            ctx.sample_idx,
            version_id,
        )
        if not sample_doc:
            yield ctx.evt("assets_error", {"error": "sample not found"})
            return

        stored_geom = sample_doc.get("geometry")
        if not stored_geom:
            yield ctx.evt("assets_error", {"error": "sample has no geometry"})
            return

        geom_result = ComparisonGeometryResult.from_stored(stored_geom)

        debug_ctx = DebugContext(
            original_img=load_original_image(ctx),
            geom_result=geom_result,
        )

        debug_assets = generate_debug_assets(debug_ctx, ScreenType.COMPARISON)

        payload = {
            "runId": ctx.run_id,
            "sampleIndex": ctx.sample_idx,
            "versionId": version_id,
            "assets": debug_assets,
        }

        yield ctx.evt("assets_ready", payload)
        return payload
