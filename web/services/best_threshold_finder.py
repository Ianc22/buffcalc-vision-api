# web/services/best_threshold_finder.py
def find_best_threshold(runs):
    """
    Given a list of run documents (each containing samples),
    compute the best threshold based on confidence, variance, and mismatch rate.
    """

    results = []

    for r in runs:
        samples = r["samples"]
        threshold = r["run"]["panel_top_threshold"]

        confidences = [s.get("confidence", 0) for s in samples]

        # --- Metrics ---
        avg_conf = sum(confidences) / len(confidences)
        variance = sum((c - avg_conf) ** 2 for c in confidences) / len(confidences)

        # Optional: mismatch rate (if subtype exists)
        mismatches = sum(
            1 for s in samples
            if s.get("geometry", {}).get("subtype") == "UNKNOWN"
        )
        mismatch_rate = mismatches / len(samples)

        # --- Score ---
        score = (
            avg_conf * 1.0
            - variance * 0.5
            - mismatch_rate * 1.0
        )

        results.append({
            "run_id": r["id"],
            "threshold": threshold,
            "avg_confidence": avg_conf,
            "variance": variance,
            "mismatch_rate": mismatch_rate,
            "score": score
        })

    # Pick best score
    best = max(results, key=lambda x: x["score"])

    return {
        "best": best,
        "all": results
    }
