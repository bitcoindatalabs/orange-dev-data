"""
source_weights.py — Dynamic audience-breadth weights across discussion venues.

Smaller emerging forums (e.g. b-NoC) are weighted relative to Delving Bitcoin
by unique active contributors in the same window or era:

    w_source = min(1.0, unique_users(source) / unique_users('delving'))

Core established venues ('delving', 'mailing_list') remain anchored at 1.0 so
historical baselines never shift; emerging venues automatically scale toward 1.0
as their contributor base grows.

Factual raw counts (profile stats, directory counts, thread message counts,
per-venue tabs) are NEVER multiplied by these weights; weights apply ONLY to
cross-venue rankings and composite influence scores.
"""

from typing import Dict

ESTABLISHED_SOURCES = frozenset({"delving", "mailing_list"})
ANCHOR_SOURCE = "delving"
MIN_POSITIVE_WEIGHT = 0.01


def compute_source_weights(
    df,
    user_col: str = "canonical_id",
    source_col: str = "source",
) -> Dict[str, float]:
    """Compute per-source audience-breadth weights in [MIN_POSITIVE_WEIGHT, 1.0]."""
    weights: Dict[str, float] = {src: 1.0 for src in ESTABLISHED_SOURCES}
    if df is None or len(df) == 0 or source_col not in df.columns:
        return weights

    col = user_col if user_col in df.columns else "author_name"
    users_by_source = (
        df.dropna(subset=[col, source_col])
        .groupby(source_col)[col]
        .nunique()
        .to_dict()
    )
    anchor_users = users_by_source.get(ANCHOR_SOURCE, 0)

    for src, n_users in users_by_source.items():
        if src in ESTABLISHED_SOURCES:
            weights[src] = 1.0
        elif anchor_users > 0 and n_users > 0:
            ratio = min(1.0, float(n_users) / float(anchor_users))
            weights[src] = round(max(MIN_POSITIVE_WEIGHT, ratio), 4)
        else:
            weights[src] = 1.0

    return weights
