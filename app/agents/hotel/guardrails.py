from __future__ import annotations


ALLOWED_HOTEL_TOOLS = {
    "search_hotels",
    "search_hotels_live",
    "get_hotel_details",
    "compare_hotels",
}


def validate_hotel_tool_name(
    tool_name: str,
) -> None:
    """
    Ensure the Hotel Agent can only execute
    explicitly approved MCP tools.
    """

    if tool_name not in ALLOWED_HOTEL_TOOLS:
        raise ValueError(
            f"Unauthorized hotel tool: "
            f"{tool_name!r}. "
            f"Allowed tools: "
            f"{sorted(ALLOWED_HOTEL_TOOLS)}"
        )