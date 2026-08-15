from __future__ import annotations

import re
from datetime import date, timedelta
from typing import Any

from langchain_openai import ChatOpenAI

from app.config import get_settings
from app.travel.requirements import (
    normalize_travel_requirements,
)

from app.agents.hotel.schemas import (
    HotelToolDecision,
)

from app.agents.hotel.validators import (
    validate_hotel_tool_name,
)


# ================================================================
# LLM
# ================================================================


def create_hotel_llm() -> ChatOpenAI:
    """
    Create the Groq-backed Hotel Agent LLM.
    """

    settings = get_settings()

    return ChatOpenAI(
        model=settings.groq_model,
        api_key=settings.groq_api_key,
        base_url=settings.groq_base_url,
        temperature=0.0,
    )


# ================================================================
# DATE EXTRACTION
# ================================================================


def _extract_explicit_dates(
    user_query: str,
) -> tuple[str | None, str | None]:
    """
    Extract explicit YYYY-MM-DD dates from the user query.
    """

    dates = re.findall(
        r"\b\d{4}-\d{2}-\d{2}\b",
        user_query,
    )

    if len(dates) >= 2:
        return dates[0], dates[1]

    if len(dates) == 1:
        return dates[0], None

    return None, None


def _extract_nights(
    user_query: str,
) -> int | None:
    """
    Extract a number of nights from phrases such as:

        "for the next 2 nights"
        "next 3 nights"
        "stay for 5 nights"
        "for 2 nights"

    Returns None when no such pattern is found.
    """

    patterns = [
        r"\bnext\s+(\d+)\s+nights?\b",
        r"\bfor\s+the\s+next\s+(\d+)\s+nights?\b",
        r"\bfor\s+(\d+)\s+nights?\b",
        r"\bstay\s+for\s+(\d+)\s+nights?\b",
    ]

    query_lower = user_query.lower()

    for pattern in patterns:

        match = re.search(
            pattern,
            query_lower,
        )

        if match:

            nights = int(
                match.group(1)
            )

            if nights > 0:
                return nights

    return None


def _extract_dates(
    state: dict[str, Any],
) -> tuple[str | None, str | None]:
    """
    Resolve hotel check-in/check-out dates.

    Priority:

        1. Explicit dates already parsed into state.
        2. Explicit YYYY-MM-DD dates in user query.
        3. "next N nights" / "N nights" expressions.

    For "next N nights":

        check-in  = today
        check-out = today + N days
    """

    user_query = state.get(
        "user_query",
        "",
    )

    requirements = state.get(
        "trip_requirements",
        {},
    )

    if isinstance(
        requirements,
        dict,
    ):
        check_in = requirements.get(
            "departure_date"
        )
        check_out = requirements.get(
            "return_date"
        )

        if check_in and check_out:
            return (
                str(check_in),
                str(check_out),
            )

    # --------------------------------------------------------------
    # 1. Prefer parsed state
    # --------------------------------------------------------------

    check_in = state.get(
        "departure_date"
    )

    check_out = state.get(
        "return_date"
    )

    if check_in and check_out:

        return (
            str(check_in),
            str(check_out),
        )

    # --------------------------------------------------------------
    # 2. Explicit dates in query
    # --------------------------------------------------------------

    query_check_in, query_check_out = (
        _extract_explicit_dates(
            user_query
        )
    )

    if query_check_in and query_check_out:

        return (
            query_check_in,
            query_check_out,
        )

    # --------------------------------------------------------------
    # If one explicit date exists and state has return_date
    # --------------------------------------------------------------

    if query_check_in and check_out:

        return (
            query_check_in,
            str(check_out),
        )

    # --------------------------------------------------------------
    # 3. "next N nights"
    # --------------------------------------------------------------

    nights = _extract_nights(
        user_query
    )

    if nights:

        check_in_date = date.today()

        check_out_date = (
            check_in_date
            + timedelta(
                days=nights
            )
        )

        return (
            check_in_date.isoformat(),
            check_out_date.isoformat(),
        )

    return None, None


# ================================================================
# CITY EXTRACTION
# ================================================================


def _extract_city(
    state: dict[str, Any],
) -> str:
    """
    Prefer the central parsed destination in state.
    """

    requirements = state.get(
        "trip_requirements",
        {},
    )

    if isinstance(
        requirements,
        dict,
    ):
        destination = requirements.get(
            "destination"
        )

        if destination:
            return str(
                destination
            )

    destination = state.get(
        "destination"
    )

    if destination:
        return str(
            destination
        )

    return ""


# ================================================================
# HOTEL AGENT
# ================================================================


async def hotel_agent_node(
    state: dict[str, Any],
) -> dict[str, Any]:
    """
    Hotel Agent.

    Responsibilities:

        1. Determine destination city.
        2. Determine hotel stay dates.
        3. Use the live Hotelbeds-backed MCP tool.
        4. Store the structured tool decision in state.
    """

    user_query = state.get(
        "user_query",
        "",
    )

    if not isinstance(
        state.get(
            "trip_requirements"
        ),
        dict,
    ) or not state.get(
        "trip_requirements"
    ):
        requirements = normalize_travel_requirements(
            user_query=user_query,
            required_agents=[
                "hotel"
            ],
        )

        state = {
            **state,
            "trip_requirements": (
                requirements.model_dump(
                    exclude_none=True
                )
            ),
            "destination": (
                state.get(
                    "destination"
                )
                or requirements.destination
            ),
            "departure_date": (
                state.get(
                    "departure_date"
                )
                or requirements.departure_date
            ),
            "return_date": (
                state.get(
                    "return_date"
                )
                or requirements.return_date
            ),
            "travelers": (
                state.get(
                    "travelers"
                )
                or requirements.travelers
            ),
        }

    # --------------------------------------------------------------
    # City
    # --------------------------------------------------------------

    city = _extract_city(
        state
    )

    # --------------------------------------------------------------
    # Dates
    # --------------------------------------------------------------

    check_in, check_out = _extract_dates(
        state
    )

    # --------------------------------------------------------------
    # Validate city
    # --------------------------------------------------------------

    if not city:

        raise ValueError(
            "Hotel search requires a destination city."
        )

    # --------------------------------------------------------------
    # Validate dates
    # --------------------------------------------------------------

    if not check_in or not check_out:

        raise ValueError(
            "Hotel search requires check-in "
            "and check-out dates."
        )

    # --------------------------------------------------------------
    # Travelers
    # --------------------------------------------------------------

    travelers = state.get(
        "travelers",
        1,
    )

    if not travelers:

        travelers = 1

    # --------------------------------------------------------------
    # Live Hotelbeds-backed MCP tool
    # --------------------------------------------------------------

    decision = HotelToolDecision(
        tool_name="search_hotels_live",

        arguments={
            "city": city,
            "check_in": check_in,
            "check_out": check_out,
            "adults": int(
                travelers
            ),
            "rooms": int(
                (
                    state.get(
                        "trip_requirements",
                        {},
                    )
                    or {}
                ).get(
                    "rooms",
                    1,
                )
            ),
        },

        reasoning_summary=(
            "Use the live Hotelbeds-backed hotel search "
            "to find available hotels for the requested "
            f"destination ({city}) and stay dates "
            f"({check_in} to {check_out})."
        ),
    )

    # --------------------------------------------------------------
    # Validate tool name
    # --------------------------------------------------------------

    validate_hotel_tool_name(
        decision.tool_name
    )

    # --------------------------------------------------------------
    # Convert arguments
    # --------------------------------------------------------------

    arguments = (
        decision.arguments.model_dump()
    )

    # --------------------------------------------------------------
    # Tool call
    # --------------------------------------------------------------

    tool_call = {
        "agent": "hotel",
        "tool": decision.tool_name,
        "arguments": arguments,
        "reasoning_summary": (
            decision.reasoning_summary
        ),
    }

    # --------------------------------------------------------------
    # Return updated state
    # --------------------------------------------------------------

    return {
        **state,

        "current_agent": "hotel",

        "next_step": "hotel_tool",

        "hotel_tool_decision": {
            "tool_name": decision.tool_name,
            "arguments": arguments,
            "reasoning_summary": (
                decision.reasoning_summary
            ),
        },

        "hotel_tool_calls": [
            *state.get(
                "hotel_tool_calls",
                [],
            ),
            tool_call,
        ],

        "tool_calls": [
            *state.get(
                "tool_calls",
                [],
            ),
            tool_call,
        ],
    }
