"""Compare successive observations per product without treating refreshes as sales."""
import pandas as pd


def compare(snapshot, previous, now):
    current = snapshot.set_index("product_id").copy()
    if previous is None:
        current["previous_INR"] = float("nan")
    else:
        old = previous.reindex(current.index)
        earlier = current.observed_at < old.observed_at
        same = current.observed_at == old.observed_at
        if earlier.any() or (same & current.price.ne(old.price)).any():
            raise ValueError("An observation is older than the last check or changed without a newer timestamp.")
        current["previous_INR"] = old.price.where(~same, old.previous_INR)
    current["since_previous_pct"] = (current.price / current.previous_INR - 1) * 100
    current["stale"] = (now - current.observed_at).dt.total_seconds() >= 86400
    return current
