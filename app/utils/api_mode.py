from __future__ import annotations

from app.config import get_settings


API_ONLY_MARKERS = (
    "api only",
    "api-only",
    "only live api",
    "only live apis",
    "using only live api",
    "using only live apis",
    "no mock",
    "no mocks",
    "no fallback",
    "no fallback data",
    "not mock",
)


def is_api_only_request(
    user_query: str,
) -> bool:
    """
    Determine whether the current run should reject mock-backed tools.
    """

    if get_settings().tripai_api_only:
        return True

    query = user_query.lower()

    return any(
        marker in query
        for marker in API_ONLY_MARKERS
    )
