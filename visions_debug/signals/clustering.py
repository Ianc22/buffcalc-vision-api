# visions_debug/signals/clustering.py

def cluster_indices(indices, max_gap=10):
    if not indices:
        return []

    indices = sorted(indices)
    clusters = []
    current = [indices[0]]

    for i in range(1, len(indices)):
        if indices[i] - indices[i - 1] <= max_gap:
            current.append(indices[i])
        else:
            clusters.append(current)
            current = [indices[i]]

    clusters.append(current)
    return clusters
