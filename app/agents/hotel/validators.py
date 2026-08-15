from __future__ import annotations


ALLOWED_HOTEL_TOOLS = {
    "search_hotels_live",
    "search_hotels",
    "get_hotel_details",
    "compare_hotels",
}


def validate_hotel_tool_name(
    tool_name: str,
) -> None:
    """
    Ensure the Hotel Agent can only call
    approved Hotel MCP tools.
    """

    if tool_name not in ALLOWED_HOTEL_TOOLS:
        raise ValueError(
            f"Invalid hotel tool: {tool_name}"
        )