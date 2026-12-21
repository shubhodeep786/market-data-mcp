"""Decline unless a passage is close enough to the question. Nothing is generated, so nothing is invented."""

# Cosine similarity below which a passage does not count as a source. Calibrated on config/eval/calibration.yml;
# recalibrate if the embedding model or the passage format changes.
MIN_SCORE = 0.56  # halfway between the two groups of calibration scores

DECLINED = "No filing passage supports an answer to this question."


def supported(hits: list, min_score: float = MIN_SCORE) -> list:
    return [hit for hit in hits if hit.score is not None and hit.score >= min_score]
