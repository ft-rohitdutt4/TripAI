from __future__ import annotations

from app.agents.itinerary.schemas import (
    ItineraryToolDecision,
    TavilyExtractArguments,
    TavilyResearchArguments,
    TavilySearchArguments,
)


def validate_itinerary_tool_decision(
    decision: ItineraryToolDecision,
) -> None:
    """
    Validate that the selected Tavily tool receives
    exactly the argument structure it expects.
    """

    tool_name = decision.tool_name
    arguments = decision.arguments

    # ==============================================================
    # tavily_search
    # ==============================================================

    if tool_name == "tavily_search":

        if not isinstance(
            arguments,
            TavilySearchArguments,
        ):
            raise ValueError(
                "tavily_search requires "
                "TavilySearchArguments."
            )

        if not arguments.query.strip():
            raise ValueError(
                "tavily_search requires a non-empty query."
            )

        return

    # ==============================================================
    # tavily_extract
    # ==============================================================

    if tool_name == "tavily_extract":

        if not isinstance(
            arguments,
            TavilyExtractArguments,
        ):
            raise ValueError(
                "tavily_extract requires "
                "TavilyExtractArguments."
            )

        if not arguments.urls:
            raise ValueError(
                "tavily_extract requires at least "
                "one URL."
            )

        return

    # ==============================================================
    # tavily_research
    # ==============================================================

    if tool_name == "tavily_research":

        if not isinstance(
            arguments,
            TavilyResearchArguments,
        ):
            raise ValueError(
                "tavily_research requires "
                "TavilyResearchArguments."
            )

        if not arguments.input.strip():
            raise ValueError(
                "tavily_research requires a "
                "non-empty input."
            )

        return

    raise ValueError(
        f"Unsupported itinerary tool: {tool_name}"
    )