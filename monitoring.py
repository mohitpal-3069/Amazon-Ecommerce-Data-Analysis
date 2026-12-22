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


def fetch_snapshot(url, token=None):
    """Read one authorized HTTPS CSV. The URL is set by the server operator."""
    import requests
    from urllib.parse import urlsplit
    parts = urlsplit(url)
    if parts.scheme != "https" or not parts.hostname or parts.username is not None:
        raise ValueError("An HTTPS endpoint without embedded credentials is required")
    headers = {"Accept": "text/csv"}
    if token:
        headers["Authorization"] = "Bearer " + token
    with requests.get(url, headers=headers, timeout=(5, 15), stream=True,
                      allow_redirects=False) as response:
        if response.status_code != 200:
            raise ValueError("Price feed unavailable")
        data = bytearray()
        for block in response.iter_content(65536):
            data.extend(block)
            if len(data) > 5_000_000:
                raise ValueError("Snapshot too large")
        return bytes(data)
