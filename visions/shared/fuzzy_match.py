from typing import List, Optional, TypedDict, cast

from rapidfuzz import fuzz, process


class FuzzyMatchResult(TypedDict):
    canonical: str
    score: int


def fuzzy_match(
    ocr_text: str,
    skill_names: List[str],
    min_score: int = 70
) -> Optional[FuzzyMatchResult]:
    """
    Attempts to fuzzy-match OCR text against known skill names.
    Returns a dict with canonical name + score, or None if below threshold.
    """

    if not skill_names:
        return None

    result = process.extractOne(
        ocr_text,
        skill_names,
        scorer=fuzz.WRatio
    )

    # extractOne can return None if list is empty or scorer fails
    if result is None:
        return None

    match, score, _ = result

    if score >= min_score:
        return cast(FuzzyMatchResult, {
            "canonical": match,
            "score": score,
        })


    return None


# TODO:
# 🧠 Bonus tip (optional)
# If you want to be extra strict, you can also enforce lowercase matching:

# ocr_text = ocr_text.lower()
# skill_names = [s.lower() for s in skill_names]
