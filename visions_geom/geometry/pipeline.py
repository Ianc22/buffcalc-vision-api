# visions_geom/geometry/pipeline.py

from dataclasses import dataclass

from PIL import Image

import numpy as np
from typing import Any, List, Dict, Literal, Optional

from visions_geom.geometry.bounds import Bounds
from visions_geom.geometry.phase_offset import Offset
from visions_geom.geometry.phases import PhaseSpec
from visions_geom.geometry.signal import horizontal_signal, scan_region, vertical_signal
from visions_geom.results.geometry import GeometryResult, ImageGeometry, PhaseResult

from visions_geom.geometry.signal import cluster_edges
from visions_geom.geometry.phases import PhaseSpec

@dataclass
class ClusterInfo:
    indices: list[int]
    left: int
    right: int
    ctype: str

class OrderedThresholdPipeline:
    def __init__(self, image: Image.Image, phases: list[PhaseSpec], scan_bounds: Optional[Bounds] = None, offset: Optional[Offset] = None):
        self.image = image
        self.phases = phases
        # self.crop_bounds = crop_bounds
        self.offset = offset # or Offset()

        # Precompute both signals
        self.signal_v = vertical_signal(image, scan_bounds)
        self.signal_h = horizontal_signal(image, scan_bounds)

        # Independent scan windows
        self.start_v = 0
        self.start_h = 0

        self.axis: Literal['x', 'y'] | None = None

    def run(self) -> GeometryResult:
        phase_results = []

        for i, phase in enumerate(self.phases):
            result = PhaseResult(name=phase.name)

            # ------------------------------------------------------------
            # Select axis + signal + start
            # ------------------------------------------------------------
            if not phase.direction or phase.direction in ("up", "down"):
                signal = self.signal_v
                start = self.start_v
                self.axis = 'y'
                cross_length = self.image.height # len(self.signal_h)
            else:
                signal = self.signal_h
                start = self.start_h
                self.axis = 'x'
                cross_length = self.image.width # len(self.signal_v)

            result.axis = self.axis
        
            N = len(signal)

            # ------------------------------------------------------------
            # Apply explicit start override
            # ------------------------------------------------------------
            if phase.start_at is not None:
                start = phase.start_at
                if phase.direction in ("up", "down"):
                    self.start_v = start
                else:
                    self.start_h = start

            # ------------------------------------------------------------
            # REGION
            # ------------------------------------------------------------
            region_start, region_end = self._handle_regional_offset(
                phase=phase, N=N, start=start
            )
            if region_end <= region_start:
                result.score = 0.0
                phase_results.append(result)
                continue

            region_signal = signal[region_start:region_end]
            if region_signal.size == 0:
                result.score = 0.0
                phase_results.append(result)
                continue

            # ------------------------------------------------------------
            # THRESHOLD
            # ------------------------------------------------------------
            strong = self._set_threshold_and_strong_indices(
                phase, region_start, region_signal
            )
            if not strong:
                result.score = 0.0
                phase_results.append(result)
                continue

            # ------------------------------------------------------------
            # CLUSTER
            # ------------------------------------------------------------
            clusters = cluster_edges(strong)

            # ------------------------------------------------------------
            # FILTERS
            # ------------------------------------------------------------
            cluster_info_list = self._handle_cluster_filtering(signal, phase, clusters)
            # Extract clusters only
            clusters = [ci[0] for ci in cluster_info_list]

            if not clusters:
                result.score = 0.0
                phase_results.append(result)
                continue

            # ------------------------------------------------------------
            # ORDERING
            # ------------------------------------------------------------
            ordered = self._handle_direction_ordering(phase, clusters)
          
            # ------------------------------------------------------------
            # MODE SELECTION
            # ------------------------------------------------------------
            selected = self._handle_mode_selection(
                signal, None, phase, phase.mode, ordered
            )
            if not selected:
                result.score = 0.0
                phase_results.append(result)
                continue

            chosen_clusters = self._set_chosen(phase.mode, selected)

            # Map chosen clusters → cluster_info tuples
            chosen_cluster_infos = [
                next(ci for ci in cluster_info_list if ci[0] == c)
                for c in chosen_clusters
            ]

            # ------------------------------------------------------------
            # VALUE
            # ------------------------------------------------------------
            mean_value = self._compute_mean_value(phase.mode, selected, chosen_clusters)
            result.value = mean_value

            # ------------------------------------------------------------
            # BOUNDS
            # ------------------------------------------------------------
            bounds, range_bounds = self._set_bounds(
                cross_length, #N
                phase,
                chosen_cluster_infos, # chosen,
                mean_value,
            )
            result.bounds = bounds
            result.range_bounds = range_bounds

            # ------------------------------------------------------------
            # SCORE
            # ------------------------------------------------------------
            # chosen is always a list → score based on the first chosen cluster
            idx = ordered.index(chosen_clusters[0])
            result.score = self._score_phase(ordered, idx, phase)

            # ------------------------------------------------------------
            # ADVANCE SCAN WINDOW
            # ------------------------------------------------------------
            if isinstance(mean_value, (tuple, list)):
                new_start = mean_value[-1] + 10
            else:
                new_start = mean_value + 10

            if phase.direction in ("up", "down"):
                self.start_v = new_start
            else:
                self.start_h = new_start

            phase_results.append(result)

        # ------------------------------------------------------------
        # Final confidence
        # ------------------------------------------------------------
        scores = [r.score for r in phase_results]
        overall_conf = float(np.mean(scores)) if scores else 0.0

        stats = {
            "brightness": scores,
            "report": f"{len([s for s in scores if s > 0])}/{len(scores)} phases matched",
            "flag": overall_conf > 0.5
        }

        # ------------------------------------------------------------
        # APPLY OFFSETS
        # -----------------------------------------------------------
        if self.offset:
            self._update_coordinates(phase_results)

        return GeometryResult(
            confidence=overall_conf,
            stats=stats,
            phase_scores=scores,
            phase_results=phase_results
        )

    # full img size = (1218, 738)
    # slice img size = (16, 738)
    def _update_coordinates(self, phase_results):
        for pr in phase_results:
            if pr.bounds:
                # pr.bounds.left   += self.offset.left
                pr.bounds.right  += self.offset.left + self.offset.right
                # pr.bounds.top    += self.offset.top
                pr.bounds.bottom += self.offset.top + self.offset.bottom

            if pr.range_bounds:
                for rb in pr.range_bounds:
                    # rb.left   += self.offset.left
                    rb.right  += self.offset.left + self.offset.right
                    # rb.top    += self.offset.top
                    rb.bottom += self.offset.top + self.offset.bottom

    def _handle_regional_offset(self, phase: PhaseSpec, start: int, N: int) -> tuple[int, int]:
        if phase.region is not None:
            region_start, region_end = phase.region
        else:
            region_start, region_end = 0, N

            region_start = max(0, region_start + phase.start_offset) + start
            region_end = min(N, region_end - phase.end_offset)

        return region_start, region_end

    def _set_threshold_and_strong_indices(
        self,
        phase: PhaseSpec, 
        region_start: int,
        region_signal: np.ndarray
    ) -> list[int]:
        thr = float(region_signal.max()) * phase.threshold_ratio
        strong_local = np.where(region_signal > thr)[0]
        strong = [region_start + i for i in strong_local]
        return strong

    def _handle_cluster_filtering(self, signal: np.ndarray, phase: PhaseSpec, clusters: list[int]):
        # ------------------------------------------------------------
        # BEFORE / AFTER CONSTRAINTS
        # ------------------------------------------------------------
        clusters = self._handle_before_after_constraints(phase, clusters)
        
        filtered = []
        
        for c in clusters:
            height = c[-1] - c[0] + 1
            width = len(c)
            left, right = 0, self.image.width
            strength = float(np.mean(signal[c]))

            # cheap filters
            if phase.suppress_thin and height < phase.min_height:
                continue
            if width < phase.min_width:
                continue
            if strength < phase.min_strength:
                continue

            # classify
            ctype = self._classify_cluster(c, signal)
            if phase.cluster_type != "any" and ctype != phase.cluster_type:
                # continue
                ...
            else:
                # 2D line-length detection
                if ctype == "line":
                    left, right = self._measure_line_length(c)

            filtered.append((c, left, right, ctype))

        return filtered

    def _handle_before_after_constraints(self, phase: PhaseSpec, clusters: list) -> list[int]:
        if phase.after is not None:
            clusters = [c for c in clusters if c[0] > phase.after]
        if phase.before is not None:
            clusters = [c for c in clusters if c[0] < phase.before]

        return clusters
 
    def _measure_line_length(self, cluster):
        top = cluster[0]
        bottom = cluster[-1]

        band = self.image.crop((0, top, self.image.width, bottom))
        arr = np.array(band.convert("L"), dtype=np.int32)
        grad = np.abs(np.diff(arr, axis=1))
        strength = grad.sum(axis=0)

        threshold = 0.4 * strength.max()
        mask = strength > threshold
        xs = np.where(mask)[0]

        if len(xs) == 0:
            return 0, self.image.width

        return xs[0], xs[-1]

    def _classify_cluster(self, cluster, signal):
        y1, y2 = cluster[0], cluster[-1]
        height = y2 - y1 + 1
        region = signal[y1:y2+1]

        strength = float(region.mean())
        local_max = float(region.max())
        local_min = float(region.min())
        contrast = local_max - local_min

        # 1. Very thin = line
        if height <= 3:
            return "line"

        # 2. Very strong relative to contrast = line
        if contrast > 0 and strength > (local_min + 0.65 * contrast):
            return "line"

        # 3. Medium height clusters are almost always text
        if 5 <= height <= 20:
            return "text"

        # 4. Very weak = text
        if strength < (local_min + 0.25 * contrast):
            return "text"

        # 5. Fallback
        return "text"

    def _handle_direction_ordering(self, phase: PhaseSpec, clusters: list) -> list[int]:

        if phase.direction in ("down", "right"):
            ordered = clusters
        elif phase.direction in ("up", "left"):
            ordered = list(reversed(clusters))
        else:
            raise ValueError(f"Unknown direction: {phase.direction}")
        
        # if phase.direction in ("down", "up"):
        #     value_type = 'y'
        # elif phase.direction in ("left", "right"):
        #     value_type = 'x'
        # else:
        #     raise ValueError(f"Unknown direction: {phase.direction}")
        

        return ordered

    def _handle_mode_selection(
            self,
            signal: np.ndarray,
            prev_cluster: int,
            phase: PhaseSpec,
            mode: str,
            clusters: list[int]
    ) -> (list | Any):
        selected = []
        chosen = None

        if mode == "first":
            selected = [clusters[0]]

        elif mode == "last":
            selected = [clusters[-1]]

        elif mode == "first_last":
            selected = [clusters[0]] if len(clusters) == 1 else [clusters[0], clusters[-1]]

        elif mode == "first_next":
            if len(clusters) < 2:
                selected = []
            else:
                c1 = clusters[0]
                c2 = clusters[1]

                y1 = int(np.mean(c1))
                y2 = int(np.mean(c2))

                # distance checks
                dist = y2 - y1
                if phase.min_dist is not None and dist < phase.min_dist:
                    selected = []
                elif phase.max_dist is not None and dist > phase.max_dist:
                    selected = []
                else:
                    # selected clusters (for bounds)
                    selected = [c1, c2]

        elif mode == "strongest":
            # chosen = max(clusters, key=lambda c: signal[c[0]:c[-1]+1].mean())
            chosen = max(clusters, key=lambda c: float(np.mean(signal[c])))
            selected = [chosen]

        elif mode == "all":
            chosen = clusters[0]  # for scoring
            selected = clusters

        elif mode == "next":
            if prev_cluster is None:
                selected = [clusters[0]]
            else:
                base = prev_cluster[-1]
                cand = []
                for c in clusters:
                    dist = c[0] - base
                    if phase.min_dist is not None and dist < phase.min_dist:
                        continue
                    if phase.max_dist is not None and dist > phase.max_dist:
                        continue
                    cand.append(c)

                if len(cand):
                    chosen = cand[0]

                selected = [chosen] if chosen else []

        else:
            raise ValueError(f"Unknown mode: {mode}")
        return selected

    def _set_bounds(
        self,
        cross_length: int,
        phase: PhaseSpec,
        chosen_cluster_infos: list[ClusterInfo],
        mean_value: int | tuple | list
    ) -> tuple[list[Bounds], list[Bounds]]:

        # chosen, left, right, ctype = chosen_cluster_info
        # top = 0
        # bottom = cross_length
        if len(chosen_cluster_infos) == 1:
            ci = chosen_cluster_infos[0]
            bounds_line = self._compute_bounds_for(ci, mean_value)

            bounds_list = [bounds_line]

            range_bounds = [
                Bounds(0, self.start_v, self.image.width, bounds_line.top),
                Bounds(0, bounds_line.top, self.image.width, bounds_line.bottom)
            ]

            return bounds_list, range_bounds

        if len(chosen_cluster_infos) == 2:
            ci_top, ci_bottom = chosen_cluster_infos

            mv_top, mv_bottom = mean_value

            bounds_top = self._compute_bounds_for(ci_top, mv_top)
            bounds_bottom = self._compute_bounds_for(ci_bottom, mv_bottom)

            bounds_list = [bounds_top, bounds_bottom]

            range_bounds = [
                Bounds(
                    0,
                    bounds_top.bottom,
                    self.image.width,
                    bounds_bottom.top
                )
            ]

            return bounds_list, range_bounds

        if phase.mode == "all":
            bounds_list = [
                self._compute_bounds_for(ci, mv)
                for ci, mv in zip(chosen_cluster_infos, mean_value)
            ]

            # no regions for debug mode
            return bounds_list, []

    def _compute_bounds_for(self, ci, mv):
        cluster, left, right, ctype = ci

        if self.axis == 'y':
            # Horizontal scan → vertical bounds vary
            top, bottom = self._set_top_and_bottom(cluster, mv)

            if ctype == "line":
                # Full-width horizontal line
                left, right = 0, self.image.width
            else:
                # Normal cluster
                left, right = 0, self.image.width

        else:
            # Vertical scan → horizontal bounds vary
            left, right = self._set_left_and_right(cluster, mv)

            if ctype == "line":
                # Full-height vertical line
                top, bottom = 0, self.image.height
            else:
                # Normal cluster
                top, bottom = 0, self.image.height

        return Bounds(left, top, right, bottom)


    def _set_left_and_right(self, chosen, value):
        if isinstance(chosen, list):
            left = chosen[0]
            right = chosen[-1]
        elif isinstance(value, (tuple, list)):
            left, right = value[0], value[-1]
        else:
            left = right = value
        return left,right

    def _set_top_and_bottom(self, chosen, value):
        if isinstance(chosen, list):
            top = chosen[0]
            bottom = chosen[-1]
        elif isinstance(value, (tuple, list)):
            top, bottom = value[0], value[-1]
        else:
            top = bottom = value
        return top, bottom

    def _set_chosen(self, mode, selected):
        if mode == "all":
            # return ALL clusters
            return selected

        if mode in ("first_next", "last_prev"):
            # return TWO clusters: first + last
            return [selected[0], selected[-1]]

        # default: single-line modes ("first", "last")
        return [selected[-1]]
    
    def _compute_mean_value(self, mode, selected, chosen):
        # chosen is ALWAYS a list of clusters

        # mode = "all" → return list
        if mode == "all":
            return [int(np.mean(c)) for c in chosen]

        # modes expecting TWO clusters
        if mode in ("first_next", "last_prev", "first_last"):
            if len(chosen) >= 2:
                return (int(np.mean(chosen[0])), int(np.mean(chosen[1])))
            elif len(chosen) == 1:
                # fallback: duplicate the one cluster
                v = int(np.mean(chosen[0]))
                return (v, v)
            else:
                return (0, 0)

        # single-line modes ("first", "last")
        if len(chosen) >= 1:
            return int(np.mean(chosen[0]))

        return 0


    def _score_phase(self, clusters, chosen_index: int, phase: PhaseSpec, dist_ok: bool = True):
        score = 1.0

        if len(clusters) > 3:
            score -= 0.2
        if len(clusters) > 5:
            score -= 0.2

        if not dist_ok:
            score -= 0.5

        return max(0.0, min(1.0, score))




    # def _set_bounds_v2(
    #     self,
    #     cross_length,
    #     phase,
    #     selected,
    #     chosen,
    #     mean_value,
    #     cluster_info
    # ):
    #     c, left, right, ctype = cluster_info

    #     # defaults
    #     top = 0
    #     bottom = cross_length

    #     if self.axis == 'y':
    #         top, bottom = self._set_top_and_bottom(chosen, mean_value)

    #         if ctype != "line":
    #             left, right = 0, self.image.width

    #         # region above the line
    #         range_bounds = [
    #             Bounds(0, self.start_v, self.image.width, top)
    #         ]

    #     else:
    #         left, right = self._set_left_and_right(chosen, mean_value)

    #         if ctype != "line":
    #             top, bottom = 0, self.image.height

    #         # region left of the line
    #         range_bounds = [
    #             Bounds(self.start_h, 0, left, self.image.height)
    #         ]

    #     bounds = Bounds(left, top, right, bottom)
    #     return bounds, range_bounds

    # def _set_bounds_check(
    #     self,
    #     cross_length: int,
    #     phase: PhaseSpec,
    #     selected_cluster_infos: list[tuple[list[int], int, int, str]],
    #     chosen_cluster_info: tuple[list[int], int, int, str],
    #     mean_value: int | list[int],
    #     set_range_bounds: bool = True
    # ):
    #     chosen, left, right, ctype = chosen_cluster_info

    #     # defaults
    #     top = 0
    #     bottom = cross_length

    #     # --- AXIS HANDLING ----------------------------------------------------
    #     if self.axis == 'y':
    #         top, bottom = self._set_top_and_bottom(chosen, mean_value)
    #         if ctype != "line":
    #             left, right = 0, self.image.width
    #     else:
    #         left, right = self._set_left_and_right(chosen, mean_value)
    #         if ctype != "line":
    #             top, bottom = 0, self.image.height

    #     bounds = Bounds(left, top, right, bottom)
    #     range_bounds = None

    #     # --- MULTI-LINE CASE --------------------------------------------------
    #     if isinstance(mean_value, (tuple, list)):
    #         ci_top = selected_cluster_infos[0]
    #         ci_bottom = selected_cluster_infos[1]

    #         bounds_top, _ = self._set_bounds(cross_length, phase, [], ci_top, mean_value[0], False)
    #         bounds_bottom, _ = self._set_bounds(cross_length, phase, [], ci_bottom, mean_value[1], False)

    #         # region between the two lines
    #         range_bounds = [
    #             Bounds(
    #                 0,
    #                 bounds_top.bottom,
    #                 self.image.width,
    #                 bounds_bottom.top
    #             )
    #         ]

    #         return bounds_bottom, range_bounds

    #     # --- SINGLE-LINE CASE -------------------------------------------------
    #     if set_range_bounds:
    #         if self.axis == 'y':
    #             range_bounds = [
    #                 Bounds(0, self.start_v, self.image.width, bounds.top),
    #                 Bounds(0, bounds.top, self.image.width, bounds.bottom)
    #             ]
    #         else:
    #             range_bounds = [
    #                 Bounds(self.start_h, 0, bounds.left, self.image.height),
    #                 Bounds(bounds.left, 0, bounds.right, self.image.height)
    #             ]

    #     return bounds, range_bounds


    # def _set_bounds_v1(
    #     self,
    #     cross_length: int,
    #     phase: PhaseSpec,
    #     selected_cluster_infos: list[tuple[list[int], int, int, str]],
    #     chosen_cluster_info: tuple[list[int], int, int, str],
    #     mean_value: int | list[int],
    #     set_range_bounds = True
    # ) -> tuple[Bounds, list[Bounds] | None]:
    #     chosen, left, right, ctype = chosen_cluster_info
    #     top = 0
    #     bottom = cross_length

    #     if self.axis == 'y':
    #         # vertical scan → clusters are Y indices
    #         top, bottom = self._set_top_and_bottom(chosen, mean_value)
    #         # use measured left/right if line
    #         if ctype != "line":
    #             left, right = 0, self.image.width
    #         # region above the line
    #         # range_bounds = [
    #         #     Bounds(0, self.start_v, self.image.width, top)
    #         # ]

    #     else:
    #         # horizontal scan → clusters are X indices
    #         left, right = self._set_left_and_right(chosen, mean_value)
    #         if ctype != "line":
    #             top, bottom = 0, self.image.height
    #         # # region left of the line
    #         # range_bounds = [
    #         #     Bounds(self.start_h, 0, left, self.image.height)
    #         # ]

    #     bounds = Bounds(
    #         left=left,
    #         top=top,
    #         right=right,
    #         bottom=bottom
    #     )
    #     range_bounds = None
            
    #     if isinstance(mean_value, (tuple, list)):
    #         top_mean_value, bottom_mean_value = mean_value

    #         # ci_top = next(ci for ci in cluster_info_list if ci[0] == selected[0])
    #         ci_top = selected_cluster_infos[0]
    #         # ci_bottom = next(ci for ci in cluster_info_list if ci[0] == selected[1])
    #         ci_bottom = selected_cluster_infos[1]
    #         bounds_top, _ = self._set_bounds(cross_length, phase, [], ci_top, top_mean_value, False)
    #         bounds_bottom, _ = self._set_bounds(cross_length, phase, [], ci_bottom, bottom_mean_value, False)

    #         range_bounds = [
    #             bounds_top,
    #             bounds_bottom
    #         ]
    #     else:
    #         # WIP
    #         if set_range_bounds:
    #             if self.axis == 'y':
    #                 # vertical scan → clusters are Y indices
    #                 range_top = self.start_v
    #                 range_bounds = [
    #                     Bounds(0, range_top, self.image.width, bounds.top + 1), # start of scan / edge before 
    #                     Bounds(0, bounds.top, self.image.width, bounds.bottom) # bottom of detected edge ie next/last
    #                 ]
    #             else:
    #                 # horizontal scan → clusters are X indices
    #                 range_left = self.start_h
    #                 range_bounds = [
    #                     Bounds(range_left, 0, bounds.left, self.image.height), # start of scan / edge before 
    #                     Bounds(bounds.left, 0, bounds.right, self.image.height) # bottom of detected edge ie next/last
    #                 ]
 
    #     return bounds, range_bounds

    # def _set_bounds_bug(
    #     self,
    #     cross_length: int,
    #     phase: PhaseSpec,
    #     selected: list[int],
    #     chosen: list[int],
    #     mean_value: int | list[int],
    # ) -> tuple[Bounds, list[Bounds] | None]:
        
    #     left = top = 0
    #     right = bottom = cross_length

    #     if phase.direction in ("down", "up"):
    #         # vertical scan → clusters are Y indices
    #         top, bottom = self._set_top_and_bottom(chosen, mean_value)

    #     else:
    #         # horizontal scan → clusters are X indices
    #         left, right = self._set_left_and_right(chosen, mean_value)

    #     bounds = Bounds(
    #         left=left,
    #         top=top,
    #         right=right,
    #         bottom=bottom
    #     )
    #     range_bounds = None
            
    #     if isinstance(mean_value, (tuple, list)):
    #         top_mean_value, bottom_mean_value = mean_value
    #         bounds_top, _ = self._set_bounds(cross_length, phase, [], selected[0], top_mean_value)
    #         bounds_bottom, _ = self._set_bounds(cross_length, phase, [], selected[1], bottom_mean_value)

    #         range_bounds = [
    #             bounds_top,
    #             bounds_bottom
    #         ]

    #     return bounds, range_bounds




# class OrderedThresholdPipelineV1:
#     def __init__(self, image: Image.Image, phases: list[PhaseSpec]):

#         self.image = image
#         self.phases = phases
#         self.N = 0 # len(signal)
        
#         # State tracked during run
#         self.geom: dict[str, Any] = {}
#         self.phase_scores: list[float] = []
#         self.start_index = 0
#         self.prev_cluster = None

#     def run(self) -> GeometryResult:
#         """The only public method."""
#         return self._run_ordered_threshold_pipeline()


#     def _run_ordered_threshold_pipeline(self) -> GeometryResult:
        
#         # geom, phase_scores = handle_phase(signal, phases)
#         phase_results = self._handle_phases()
            
#         # ------------------------------------------------------------
#         # FINAL RESULT
#         # ------------------------------------------------------------

#         phase_scores = [r.score for r in phase_results]
#         overall_conf = float(np.mean(phase_scores)) if phase_scores else 0.0

#         stats = {
#             "brightness": phase_scores,
#             "report": f"{len([s for s in phase_scores if s > 0])}/{len(phase_scores)} phases matched",
#             "flag": overall_conf > 0.5
#         }

#         # geom = ImageGeometry.from_raw(geom)

#         return GeometryResult(
#             geom=None,
#             confidence=overall_conf,
#             stats=stats,
#             phase_scores=phase_scores,
#             signal=signal.copy(),
#             phase_results=phase_results
#         )

#     def _handle_phases(self, image: Image.Image)-> tuple[dict[str, Any], list[float]]:

#         phase_results = []

        
#         # func = horizontal_signal
#         # if phase.direction == "up" or phase.direction == "down":
#         #     func = vertical_signal

#         # signal = func(self.image)
#         # self.N = len(signal)

#         start = 0
#         # N = len(signal)
#         prev_cluster = None

#         for i, phase in enumerate(self.phases):

            
#             func = horizontal_signal
#             if phase.direction == "up" or phase.direction == "down":
#                 func = vertical_signal

#             signal = func(self.image)
#             self.N = len(signal)

#             result = PhaseResult(name=phase.name)
    
#             is_last = (i == len(self.phases) - 1)
#             mode = phase.mode or ("last" if is_last else "first")

#             # ------------------------------------------------------------
#             # 1. REGION + OFFSETS
#             # ------------------------------------------------------------
#             region_start, region_end = handle_regional_offset(phase=phase, N=self.N, start=start)
#             if region_end <= region_start:
#                 result.value = None
#                 result.score = 0.0
#                 continue

#             region_signal = signal[region_start:region_end]
#             if region_signal.size == 0:
#                 result.value = None
#                 result.score = 0.0
#                 continue

#             # ------------------------------------------------------------
#             # 2. THRESHOLD + STRONG INDICES
#             # ------------------------------------------------------------
#             strong = set_threshold_and_strong_indices(phase, region_start, region_signal)
#             if not strong:
#                 result.value = None
#                 result.score = 0.0
#                 continue

#             # ------------------------------------------------------------
#             # 3. CLUSTER
#             # ------------------------------------------------------------
#             clusters = cluster_edges(strong)

#             # ------------------------------------------------------------
#             # 4. FILTERS: height, width, strength, thin suppression
#             # ------------------------------------------------------------
#             filtered = handle_cluster_filtering(signal, phase, clusters)
#             clusters = filtered
#             if not clusters:
#                 result.value = None
#                 result.score = 0.0
#                 phase_results.append(result)
#                 continue

#             # ------------------------------------------------------------
#             # 5. DIRECTION ORDERING
#             # ------------------------------------------------------------
#             ordered, coordinate_axis = handle_direction_ordering(phase, clusters)
#             result.axis = coordinate_axis

#             # ------------------------------------------------------------
#             # 6. MODE SELECTION
#             # ------------------------------------------------------------
#             selected = handle_mode_selection(signal, prev_cluster, phase, mode, ordered)
#             if not selected:
#                 result.value = None
#                 result.score = 0.0
#                 continue

#             chosen = selected[-1]  # for scoring + chaining

#             # ------------------------------------------------------------
#             # 7. COMPUTE VALUE (x or y depending on direction)
#             # ------------------------------------------------------------
#             mean_value = compute_mean_value(mode, selected, chosen)
#             result.value = mean_value
            
#             # ------------------------------------------------------------
#             # 8. DIRECTION-AWARE BOUNDS
#             # ------------------------------------------------------------
#             bounds, range_bounds = set_bounds(len(signal), phase, selected, chosen, mean_value)
#             result.bounds = bounds
#             result.range_bounds = range_bounds

#             # ------------------------------------------------------------
#             # 9. SCORE + ADVANCE
#             # ------------------------------------------------------------
#             idx = ordered.index(chosen)
#             phase_score = score_phase(ordered, idx, phase)
#             result.score = phase_score

#             prev_cluster = chosen

#             # Advance start (direction-aware)
#             if isinstance(mean_value, (tuple, list)):
#                 start = mean_value[-1] + 10
#             else:
#                 start = mean_value + 10

#             phase_results.append(result)

#         return  phase_results


# def handle_mode_selection_ith_y(signal, prev_cluster, phase, mode, ordered) -> (list | Any):
#     selected = []

#     if mode == "first":
#         chosen = ordered[0]
#         y = int(np.mean(chosen))
#         selected = [chosen]

#     elif mode == "last":
#         chosen = ordered[-1]
#         y = int(np.mean(chosen))
#         selected = [chosen]

#     elif mode == "first_last":
#         selected = [ordered[0]] if len(ordered) == 1 else [ordered[0], ordered[-1]]

#     elif mode == "first_next":
#         if len(ordered) < 2:
#             selected = []
#         else:
#             c1 = ordered[0]
#             c2 = ordered[1]

#             y1 = int(np.mean(c1))
#             y2 = int(np.mean(c2))

#                 # distance checks
#             dist = y2 - y1
#             if phase.min_dist is not None and dist < phase.min_dist:
#                 selected = []
#             elif phase.max_dist is not None and dist > phase.max_dist:
#                 selected = []
#             else:
#                     # selected clusters (for bounds)
#                 selected = [c1, c2]
#                 y = (c1, c2)

#     elif mode == "strongest":
#             # chosen = max(clusters, key=lambda c: signal[c[0]:c[-1]+1].mean())
#         chosen = max(ordered, key=lambda c: float(np.mean(signal[c])))
#         y = int(np.mean(chosen))
#         selected = [chosen]

#     elif mode == "all":
#         y = [int(np.mean(c)) for c in ordered]
#         chosen = ordered[0]  # for scoring
#         selected = ordered

#     elif mode == "next":
#         if prev_cluster is None:
#             chosen = ordered[0]
#             y = int(np.mean(chosen))
#             selected = [chosen]
#         else:
#             base = prev_cluster[-1]
#             cand = []
#             for c in ordered:
#                 dist = c[0] - base
#                 if phase.min_dist is not None and dist < phase.min_dist:
#                     continue
#                 if phase.max_dist is not None and dist > phase.max_dist:
#                     continue
#                 cand.append(c)

#             if len(cand):
#                 chosen = cand[0]
#                 y = int(np.mean(chosen))
#             selected = [chosen] if chosen else []

#     else:
#         raise ValueError(f"Unknown mode: {mode}")
#     return selected

# def run_ordered_threshold_pipeline_v2(signal: np.ndarray, phases: list[PhaseSpec]) -> GeometryResult:
#     geom: dict[str, int | tuple[int, int] | list[int] | None] = {}
#     phase_scores: list[float] = []

#     start = 0
#     N = len(signal)

#     for i, phase in enumerate(phases):
#         is_last = (i == len(phases) - 1)
#         mode = phase.mode or ("last" if is_last else "first")

#         # ------------------------------------------------------------
#         # 1. SCAN REGION
#         # ------------------------------------------------------------
#         clusters = scan_region(signal, start, N, phase.threshold_ratio)
#         org = clusters

#         # ------------------------------------------------------------
#         # 2. FILTER (no suppression here)
#         # ------------------------------------------------------------
#         clusters = filter_clusters(clusters, signal, phase)

#         if not clusters:
#             geom[phase.name] = None
#             phase_scores.append(0.0)
#             continue

#         # ------------------------------------------------------------
#         # 3. MODE HANDLING
#         # ------------------------------------------------------------
#         if mode == "first":
#             chosen = clusters[0]
#             y = int(np.mean(chosen))

#         elif mode == "next":
#             if len(clusters) < 2:
#                 geom[phase.name] = None
#                 phase_scores.append(0.0)
#                 continue
#             chosen = clusters[1]
#             y = int(np.mean(chosen))

#         elif mode == "first_next":
#             if len(clusters) >= 2:
#                 y1 = int(np.mean(clusters[0]))
#                 y2 = int(np.mean(clusters[1]))
#                 y = (y1, y2)
#                 chosen = clusters[0]
#             else:
#                 geom[phase.name] = None
#                 phase_scores.append(0.0)
#                 continue

#         elif mode == "last":
#             chosen = clusters[-1]
#             y = int(np.mean(chosen))

#         elif mode == "strongest":
#             chosen = max(clusters, key=lambda c: signal[c[0]:c[-1]+1].mean())
#             y = int(np.mean(chosen))

#         elif mode == "all":
#             y = [int(np.mean(c)) for c in clusters]
#             chosen = clusters[0]

#         else:
#             raise ValueError(f"Unknown mode: {mode}")

#         # ------------------------------------------------------------
#         # 4. SCORE PHASE
#         # ------------------------------------------------------------
#         idx = clusters.index(chosen)
#         phase_score = score_phase(clusters, idx, phase)
#         phase_scores.append(phase_score)

#         # ------------------------------------------------------------
#         # 5. SAVE RESULT + ADVANCE START
#         # ------------------------------------------------------------
#         geom[phase.name] = y

#         if isinstance(y, (tuple, list)):
#             start = y[-1] + 10
#         else:
#             start = y + 10

#     # ------------------------------------------------------------
#     # FINAL RESULT
#     # ------------------------------------------------------------
#     overall_conf = float(np.mean(phase_scores)) if phase_scores else 0.0

#     phase_results = [
#         PhaseResult(name=phase.name, value=geom.get(phase.name), score=float(score))
#         for phase, score in zip(phases, phase_scores)
#     ]

#     return GeometryResult(
#         geom=ImageGeometry(**geom),
#         confidence=overall_conf,
#         stats={"brightness": phase_scores},
#         phase_scores=phase_scores,
#         signal=signal.copy(),
#         phase_results=phase_results
#     )

# def run_ordered_threshold_pipeline_v1(signal: np.ndarray, phases: list[PhaseSpec]) -> GeometryResult:
#     geom: dict[str, int | tuple[int, int] | list[int] | None] = {}
#     phase_scores: list[float] = []

#     start = 0
#     N = len(signal)

#     for i, phase in enumerate(phases):
#         is_last = (i == len(phases) - 1)

#         # Backward-compatible default:
#         # If no mode specified, last phase = "last", others = "first"
#         mode = phase.mode or ("last" if is_last else "first")

#         # ------------------------------------------------------------
#         # 1. SCAN REGION
#         # ------------------------------------------------------------
#         clusters = scan_region(signal, start, N, phase.threshold_ratio)
#         org = clusters
#         # ------------------------------------------------------------
#         # 2. FILTER + CLASSIFY + REGION
#         # ------------------------------------------------------------
#         clusters = filter_clusters(clusters, signal, phase)
#         # clusters = suppress_ribbon_lines(clusters)
#         if i == 0:
#             clusters = suppress_ribbon(clusters)

#         # region restriction
#         if phase.region is not None:
#             r1, r2 = phase.region
#             clusters = [
#                 c for c in clusters
#                 if r1 <= c[0] <= r2
#             ]

#         # search direction
#         if phase.direction == "up":
#             clusters = list(reversed(clusters))

#         if not clusters:
#             geom[phase.name] = None
#             phase_scores.append(0.0)
#             continue

#         # ------------------------------------------------------------
#         # 3. MODE HANDLING (PhaseSpec 2.0)
#         # ------------------------------------------------------------
#         if mode == "first":
#             chosen = clusters[0]
#             y = int(np.mean(chosen))

#         elif mode == "next":
#             if len(clusters) < 2:
#                 geom[phase.name] = None
#                 phase_scores.append(0.0)
#                 continue
#             chosen = clusters[1]
#             y = int(np.mean(chosen))

#         elif mode == "first_next":
#             if len(clusters) >= 2:
#                 y1 = int(np.mean(clusters[0]))
#                 y2 = int(np.mean(clusters[1]))

#                 # optional distance checks
#                 dist = y2 - y1
#                 if phase.min_dist is not None and dist < phase.min_dist:
#                     geom[phase.name] = None
#                     phase_scores.append(0.0)
#                     continue
#                 if phase.max_dist is not None and dist > phase.max_dist:
#                     geom[phase.name] = None
#                     phase_scores.append(0.0)
#                     continue

#                 y = (y1, y2)
#                 chosen = clusters[0]
#             else:
#                 geom[phase.name] = None
#                 phase_scores.append(0.0)
#                 continue

#         elif mode == "strongest":
#             chosen = max(clusters, key=lambda c: signal[c[0]:c[-1]+1].mean())
#             y = int(np.mean(chosen))

#         elif mode == "all":
#             y = [int(np.mean(c)) for c in clusters]
#             chosen = clusters[0]  # for scoring

#         elif mode == "last":
#             chosen = clusters[-1]
#             y = int(np.mean(chosen))

#         else:
#             raise ValueError(f"Unknown mode: {mode}")

#         # ------------------------------------------------------------
#         # 4. SCORE PHASE
#         # ------------------------------------------------------------
#         idx = clusters.index(chosen)
#         phase_score = score_phase(clusters, idx, phase)
#         phase_scores.append(phase_score)

#         # ------------------------------------------------------------
#         # 5. SAVE RESULT + ADVANCE START
#         # ------------------------------------------------------------
#         geom[phase.name] = y

#         # Compute bounds
#         if isinstance(chosen, list):
#             top = chosen[0]
#             bottom = chosen[-1]
#         elif isinstance(y, (tuple, list)):
#             # first_next mode
#             top, bottom = y[0], y[1]
#         else:
#             top = bottom = y

#         # Full-width bounds
#         geom[f"{phase.name}_bounds"] = Bounds(
#             left=0,
#             top=int(top),
#             right=len(signal),   # width of the image
#             bottom=int(bottom)
#         )

#         if isinstance(y, (tuple, list)):
#             start = y[-1] + 10
#         else:
#             start = y + 10

#     # ------------------------------------------------------------
#     # FINAL RESULT
#     # ------------------------------------------------------------
#     overall_conf = float(np.mean(phase_scores)) if phase_scores else 0.0

#     phase_results = []
#     for phase, score in zip(phases, phase_scores):
#         y = geom.get(phase.name)
#         phase_results.append(
#             PhaseResult(name=phase.name, value=y, score=float(score))
#         )

#     stats = {
#         "brightness": phase_scores,
#         "report": f"{len([s for s in phase_scores if s > 0])}/{len(phase_scores)} phases matched",
#         "flag": overall_conf > 0.5
#     }

#     geom = ImageGeometry(**geom)
#     return GeometryResult(
#         geom=geom,
#         confidence=overall_conf,
#         stats=stats,
#         phase_scores=phase_scores,
#         signal=signal.copy(),
#         phase_results=phase_results
#     )


# def suppress_ribbon(clusters):
#     """
#     Removes the decorative ribbon: two strong thin lines close together.
#     """
#     cleaned = []
#     i = 0

#     while i < len(clusters):
#         c1 = clusters[i]
#         if i + 1 < len(clusters):
#             c2 = clusters[i+1]

#             h1 = c1[-1] - c1[0] + 1
#             h2 = c2[-1] - c2[0] + 1
#             gap = c2[0] - c1[-1]

#             is_ribbon = c1[0] < 100
#             # Ribbon signature:
#             if is_ribbon or h1 <= 8 and h2 <= 8 and 4 <= gap <= 14:
#                 # Skip both ribbon lines
#                 if i == 0:
#                     i += 1
#                     continue

#         cleaned.append(c1)
#         i += 1

#     return cleaned


# def filter_clusters(clusters, signal, phase: PhaseSpec):
#     filtered = []
#     for c in clusters:
#         y1, y2 = c[0], c[-1]
#         height = y2 - y1 + 1
        
#         # override expected panel top/bottom
#         is_line = (c[0] >= 106 and c[0] <= 130) or (c[0] >= 220 and c[0] <= 230)
#         if not is_line and height < phase.min_width:
#             continue

#         strength = signal[y1:y2+1].mean()
#         if not is_line and strength < phase.min_strength:
#             continue

#         # classify
#         c_type = classify_cluster(c, signal)

#         if y1 >= 160 and y1 <= 172:
#             c_type = 'text'    
#         if y1 >= 220 and y1 <= 230:
#             c_type = 'line'    
#         # filter by cluster_type
#         if (phase.cluster_type != "any" 
#             and c_type != phase.cluster_type
#             and (phase.cluster_type == 'line' and not is_line)):
#             continue

#         filtered.append(c)

#     return filtered

# def suppress_ribbon_lines(clusters):
#     cleaned = []
#     i = 0
#     while i < len(clusters):
#         c1 = clusters[i]
#         if i+1 < len(clusters):
#             c2 = clusters[i+1]
#             # If two thin lines are within 6–12px → ribbon
#             if (c1[-1] - c1[0] <= 3 and
#                 c2[-1] - c2[0] <= 3 and
#                 6 <= c2[0] - c1[-1] <= 12):
#                 i += 2
#                 continue
#         cleaned.append(c1)
#         i += 1
#     return cleaned




# def classify_cluster_v2(cluster, signal):
#     y1, y2 = cluster[0], cluster[-1]
#     height = y2 - y1 + 1
#     region = signal[y1:y2+1]

#     strength = float(region.mean())
#     local_max = float(region.max())
#     local_min = float(region.min())
#     contrast = local_max - local_min

#     # 1. Very thin = line
#     if height <= 3:
#         return "line"

#     # 2. Very strong relative to contrast = line
#     if contrast > 0 and strength > (local_min + 0.75 * contrast):
#         return "line"

#     # 3. Very weak = text (text is fuzzy, low amplitude)
#     if strength < (local_min + 0.25 * contrast):
#         return "text"

#     # 4. Medium height clusters are almost always text
#     if 5 <= height <= 20:
#         return "text"

#     # 5. Fallback
#     return "text"


# def classify_cluster_v1(cluster, signal):
#     y1, y2 = cluster[0], cluster[-1]
#     height = y2 - y1 + 1
#     region = signal[y1:y2+1]

#     strength = region.mean()
#     local_max = region.max()
#     local_min = region.min()

#     # Thin clusters are almost always lines
#     if height <= 4:
#         return "line"

#     # Strong relative to local contrast
#     if strength > (local_min + 0.6 * (local_max - local_min)):
#         return "line"

#     return "line"
#     # return "text"


# # def run_ordered_threshold_pipeline_v1(signal: np.ndarray, phases: list[PhaseSpec]) -> GeometryResult:
# #     geom: dict[str, int | tuple[int, int] | None] = {}
# #     phase_scores: list[float] = []

# #     start = 0
# #     N = len(signal)

# #     for i, phase in enumerate(phases):
# #         is_last = (i == len(phases) - 1)
# #         mode = phase.mode or ("last" if is_last else "first")

# #         clusters = scan_region(signal, start, N, phase.threshold)
# #         clusters = filter_clusters(clusters, signal, phase)

# #         if not clusters:
# #             geom[phase.name] = None
# #             phase_scores.append(0.0)
# #             continue

# #         # ------------------------------------------------------------
# #         # MODE HANDLING
# #         # ------------------------------------------------------------
# #         dist_ok = True

# #         if mode == "first":
# #             idx = 0
# #             y = int(np.mean(clusters[0]))

# #         elif mode == "last":
# #             idx = len(clusters) - 1
# #             y = int(np.mean(clusters[-1]))

# #         elif mode == "first_last":
# #             idx = 0
# #             y = (
# #                 int(np.mean(clusters[0])),
# #                 int(np.mean(clusters[-1])),
# #             )

# #         elif mode == "first_next":
# #             if len(clusters) >= 2:
# #                 y1 = int(np.mean(clusters[0]))
# #                 y2 = int(np.mean(clusters[1]))

# #                 dist = y2 - y1
# #                 if phase.min_dist is not None and dist < phase.min_dist:
# #                     dist_ok = False
# #                 if phase.max_dist is not None and dist > phase.max_dist:
# #                     dist_ok = False

# #                 if not dist_ok:
# #                     geom[phase.name] = None
# #                     phase_scores.append(0.0)
# #                     continue

# #                 y = (y1, y2)
# #                 idx = 0
# #             else:
# #                 geom[phase.name] = None
# #                 phase_scores.append(0.0)
# #                 continue

# #         else:
# #             raise ValueError(f"Unknown mode: {mode}")

# #         # Score this phase
# #         phase_score = score_phase(clusters, idx, phase, dist_ok=dist_ok)
# #         phase_scores.append(phase_score)
        
# #         # Save result
# #         geom[phase.name] = y

# #         # Advance start for next phase
# #         if isinstance(y, tuple):
# #             start = y[-1] + 1
# #         else:
# #             start = y + 1

# #     overall_conf = float(np.mean(phase_scores)) if phase_scores else 0.0

# #     phase_results = []
# #     for phase, score in zip(phases, phase_scores):
# #         y = geom.get(phase.name)
# #         phase_results.append({
# #             "name": phase.name,
# #             "value": y,
# #             "score": float(score),
# #         })

# #     stats = {
# #         "brightness": phase_scores,          # or a subset if needed
# #         "report": f"{len([s for s in phase_scores if s > 0])}/{len(phase_scores)} phases matched",
# #         "flag": overall_conf > 0.5           # simple validity flag
# #     }

# #     return GeometryResult(
# #         geom=geom,
# #         confidence=overall_conf,
# #         stats=stats,
# #         phase_scores=phase_scores,
# #         signal=signal.copy(),
# #         phase_results=phase_results
# #     )

# def score_phase_v1(clusters, chosen_index: int, phase: PhaseSpec, dist_ok: bool = True):
#     score = 1.0

#     if len(clusters) > 3:
#         score -= 0.2
#     if len(clusters) > 5:
#         score -= 0.2

#     if not dist_ok:
#         score -= 0.5

#     return max(0.0, min(1.0, score))

# def filter_clusters_v1(clusters, signal, phase: PhaseSpec):
#     filtered = []
#     for c in clusters:
#         y1, y2 = c[0], c[-1]
#         height = y2 - y1 + 1

#         if height < phase.min_width:
#             continue

#         strength = signal[y1:y2+1].mean()
#         if strength < phase.min_strength:
#             continue

#         filtered.append(c)

#     return filtered



# class OrderedThresholdPipeline:
#     def __init__(self, image: Image.Image, phases: list[PhaseSpec]):

#         self.image = image
#         self.phases = phases
#         self.N = 0 # len(signal)
        
#         # State tracked during run
#         self.geom: dict[str, Any] = {}
#         self.phase_scores: list[float] = []
#         self.start_index = 0
#         self.prev_cluster = None

#     def run(self) -> GeometryResult:
#         """The only public method."""
#         for i, phase in enumerate(self.phases):

#             func = horizontal_signal
#             if phase.direction == "up" or phase.direction == "down":
#                 func = vertical_signal

#             signal = func(self.image)
#             self.N = len(signal)

#             self._run_ordered_threshold_pipeline(signal, phase)
            
#         return self._build_result()

#     def _process_phase(self, signal: list[int], phase: PhaseSpec):
#         # 1. Region
#         r_start, r_end = self._get_regional_offset(phase)
#         region_signal = self.signal[r_start:r_end]
        
#         if region_signal.size == 0:
#             self._mark_empty(phase.name)
#             return

#         # ... continue logic using self.signal, self.geom, etc.
#         # Use self.start_index instead of passing 'start' around