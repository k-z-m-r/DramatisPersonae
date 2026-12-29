"""The in-memory store."""

_series: dict[int, dict[str, str]] = {}


def list_series() -> dict[int, dict[str, str]]:
    """List every series.

    Returns:
        A copy of each series' name and description, by its id.
    """
    return {series_id: dict(values) for series_id, values in _series.items()}
