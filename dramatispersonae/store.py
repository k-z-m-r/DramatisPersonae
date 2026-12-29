"""The in-memory store."""

from itertools import count

_series: dict[int, dict[str, str]] = {}
_series_ids = count(1)


def list_series() -> dict[int, dict[str, str]]:
    """List every series.

    Returns:
        A copy of each series' name and description, by its id.
    """
    return {series_id: dict(values) for series_id, values in _series.items()}


def get_series(series_id: int) -> dict[str, str]:
    """Get one series.

    Args:
        series_id: The series' id.

    Returns:
        A copy of the series' name and description.
    """
    return dict(_series[series_id])


def create_series(values: dict[str, str]) -> int:
    """Add a series.

    Args:
        values: The series' name and description.

    Returns:
        The new series' id.
    """
    series_id = next(_series_ids)
    _series[series_id] = dict(values)

    return series_id


def update_series(series_id: int, values: dict[str, str]) -> None:
    """Replace a series' values.

    Args:
        series_id: The series' id.
        values: The series' new name and description.
    """
    _series[series_id] = dict(values)


def delete_series(series_id: int) -> None:
    """Delete a series.

    Args:
        series_id: The series' id.
    """
    del _series[series_id]
