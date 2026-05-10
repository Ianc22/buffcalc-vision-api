# visions_geom/types/comparison_subtype.py

from enum import Enum



class ComparisonSubtype(str, Enum):
    LINEUP = "lineup"
    DETAILS = "details"
    STATS = "stats"
    BUFFS = "buffs"


COMPARISON_SUBTYPES = [
    ComparisonSubtype.LINEUP,
    ComparisonSubtype.DETAILS,
    ComparisonSubtype.STATS,
    ComparisonSubtype.BUFFS,
]
