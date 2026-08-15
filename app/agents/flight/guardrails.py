from __future__ import annotations

from typing import Final


# ------------------------------------------------------------------
# Flight Agent allowlist
# ------------------------------------------------------------------

ALLOWED_FLIGHT_TOOLS: Final[
    frozenset[str]
] = frozenset(
    {
        "search_flights",
        "get_realtime_flights",
        "get_flight_details",
        "compare_flights",
    }
)


def validate_flight_tool_name(
    tool_name: str,
) -> None:
    """
    Validate that the Flight Agent is allowed
    to use the selected MCP tool.
    """

    if tool_name not in ALLOWED_FLIGHT_TOOLS:

        raise ValueError(
            f"Unauthorized flight tool: "
            f"{tool_name!r}. "
            f"Allowed tools: "
            f"{sorted(ALLOWED_FLIGHT_TOOLS)}"
        )