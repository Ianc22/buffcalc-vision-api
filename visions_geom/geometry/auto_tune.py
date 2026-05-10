# visions_geom/geometry/auto_tune.py

# from visions_geom.geometry.legacy.panel_and_tabs import detect_geometry_raw


from visions_geom.geometry.panel_and_tabs import detect_geometry_raw


TOP_THR = [0.4, 0.5, 0.6, 0.7]
TAB_THR = [0.3, 0.4, 0.45, 0.5]
BOTTOM_THR = [0.2, 0.25, 0.3]

def score_phase(clusters, expected_min, expected_max=None):
    n = len(clusters)

    # Penalize wrong number of clusters
    if n < expected_min:
        return -1000
    if expected_max and n > expected_max:
        return -500

    # Reward cluster strength and size
    score = 0
    for c in clusters:
        size = len(c)
        score += size * 2  # bigger cluster = stronger edge

    return score

def score_geometry(summary_A, summary_B, summary_C):
    score = 0
    score += score_phase(summary_A, expected_min=1, expected_max=1)
    score += score_phase(summary_B, expected_min=2)
    score += score_phase(summary_C, expected_min=1, expected_max=1)
    return score
        

def auto_tune_thresholds(img):
    best_score = -1e9
    best = None

    for top in TOP_THR:
        for tab in TAB_THR:
            for bottom in BOTTOM_THR:

                geom, summaries = detect_geometry_raw(
                    img,
                    top_thr=top,
                    tab_thr=tab,
                    bottom_thr=bottom,
                    out_path=None,
                    fname=None
                )

                summary_A, summary_B, summary_C = summaries

                score = score_geometry(summary_A, summary_B, summary_C)

                if score > best_score:
                    best_score = score
                    best = (top, tab, bottom)

    return best

