from __future__ import annotations


ALLOWED_ITINERARY_TOOLS = {
    "tavily_search",
    "tavily_extract",
    "tavily_research",
}


def validate_itinerary_tool_name(
    tool_name: str,
) -> None:
    """
    Ensure the Itinerary Agent can only call
    approved Tavily tools.
    """

    if tool_name not in ALLOWED_ITINERARY_TOOLS:
        raise ValueError(
            f"Invalid itinerary tool: {tool_name}"
        )