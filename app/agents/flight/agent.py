from __future__ import annotations

import re
from typing import Any

from app.agents.flight.prompts import (
    FLIGHT_AGENT_SYSTEM_PROMPT,
)

from app.agents.flight.schemas import (
    FlightToolDecision,
)

from app.agents.flight.validators import (
    validate_flight_tool_decision,
)

from app.config import get_settings
from app.graph.state import TravelState

from langchain_openai import ChatOpenAI


# ==================================================================
# LLM
# ==================================================================


def create_flight_llm() -> ChatOpenAI:
    """
    Create the Groq-backed Flight Agent LLM.
    """

    settings = get_settings()

    return ChatOpenAI(
        model=settings.groq_model,
        api_key=settings.groq_api_key,
        base_url=settings.groq_base_url,
        temperature=0.0,
    )


# ==================================================================
# CITY CODES
# ==================================================================


def _iata_or_none(
    value: Any,
) -> str | None:
    if not value:
        return None

    text = str(value).strip().upper()

    if re.fullmatch(
        r"[A-Z]{3}",
        text,
    ):
        return text

    return None


# ==================================================================
# FUTURE FLIGHT LEGS
# ==================================================================


def _build_flight_legs(
    state: TravelState,
    selected_arguments: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """
    Build outbound and return legs for future-trip searches.

    Realtime searches never call this function.
    """

    selected_arguments = selected_arguments or {}

    origin = _iata_or_none(
        selected_arguments.get(
            "origin"
        )
    )

    destination = _iata_or_none(
        selected_arguments.get(
            "destination"
        )
    )

    departure_date = state.get(
        "departure_date"
    )

    return_date = state.get(
        "return_date"
    )

    requirements = state.get(
        "trip_requirements",
        {},
    )

    if isinstance(
        requirements,
        dict,
    ):

        if not origin:
            origin = _iata_or_none(
                requirements.get(
                    "origin_iata"
                )
                or requirements.get(
                    "origin_code"
                )
            )

        if not destination:
            destination = _iata_or_none(
                requirements.get(
                    "destination_iata"
                )
                or requirements.get(
                    "destination_code"
                )
            )

        if not departure_date:
            departure_date = requirements.get(
                "departure_date"
            )

        if not return_date:
            return_date = requirements.get(
                "return_date"
            )

    if not origin:
        origin = _iata_or_none(
            state.get(
                "origin"
            )
        )

    if not destination:
        destination = _iata_or_none(
            state.get(
                "destination"
            )
        )

    dates = re.findall(
        r"\b\d{4}-\d{2}-\d{2}\b",
        state.get(
            "user_query",
            "",
        ),
    )

    if not departure_date:
        departure_date = (
            selected_arguments.get(
                "departure_date"
            )
            or (
                dates[0]
                if dates
                else None
            )
        )

    if not return_date:
        return_date = (
            dates[1]
            if len(dates) >= 2
            else None
        )

    if not origin:
        raise ValueError(
            "Flight search requires an origin."
        )

    if not destination:
        raise ValueError(
            "Flight search requires a destination."
        )

    if not departure_date:
        raise ValueError(
            "Flight search requires a departure date."
        )

    legs: list[
        dict[str, Any]
    ] = [
        {
            "leg_id": "outbound",
            "direction": "outbound",
            "origin": origin,
            "destination": destination,
            "travel_date": departure_date,
        }
    ]

    if return_date:

        legs.append(
            {
                "leg_id": "return",
                "direction": "return",
                "origin": destination,
                "destination": origin,
                "travel_date": return_date,
            }
        )

    return legs


# ==================================================================
# FUTURE SEARCH PROMPT
# ==================================================================


def _build_search_prompt(
    leg: dict[str, Any],
) -> str:
    """
    Build a focused prompt for one future-trip flight leg.
    """

    return f"""
{FLIGHT_AGENT_SYSTEM_PROMPT}

You are the Flight Agent in the TripAI system.

You are handling ONE future-trip flight-search leg.

LEG INFORMATION
---------------

leg_id:
{leg["leg_id"]}

direction:
{leg["direction"]}

origin:
{leg["origin"]}

destination:
{leg["destination"]}

travel_date:
{leg["travel_date"]}

SUPPORTED PROJECT CODES
-----------------------

Delhi = DEL
Mumbai = BOM
Bangalore = BLR
Bengaluru = BLR
Tokyo = TYO

RULES
-----

1. Use search_flights.

2. Preserve the supplied leg_id.

3. Preserve the supplied direction.

4. Use exactly the supplied origin.

5. Use exactly the supplied destination.

6. Use exactly the supplied travel date.

7. Do not invent another airport code.

8. Do not ask a clarification question.

9. Return only structured output.
"""


# ==================================================================
# GENERAL TOOL SELECTION PROMPT
# ==================================================================


def _build_general_prompt() -> str:
    """
    Determine whether the Flight operation is:
        - future search
        - realtime search
        - details
        - comparison
    """

    return f"""
{FLIGHT_AGENT_SYSTEM_PROMPT}

You are the Flight Agent in the TripAI system.

Select exactly ONE Flight MCP tool.

SUPPORTED PROJECT CODES
-----------------------

Delhi = DEL
Mumbai = BOM
Bangalore = BLR
Bengaluru = BLR
Tokyo = TYO


TOOLS
-----

search_flights
--------------

Use for future/planned travel searches with
a route and travel date.

Arguments:

{{
    "origin": "DEL",
    "destination": "TYO",
    "departure_date": "YYYY-MM-DD"
}}


get_realtime_flights
--------------------

Use for:
- current flights
- realtime flights
- live flights
- today's flights
- flights operating now
- current flight status
- current departures or arrivals

Arguments:

{{
    "departure_airport": "DEL",
    "arrival_airport": "BOM",
    "limit": 10
}}

IMPORTANT:

For "today", "current", "live", or "right now":

DO NOT invent a flight_date.

The application will resolve the realtime request.

For realtime:
- leg_id = "realtime"
- direction = "realtime"


get_flight_details
------------------

Use for one known flight ID.

Example:

"Give me details of flight AI101."

Arguments:

{{
    "flight_id": "AI101"
}}


compare_flights
---------------

Use when comparing known flight IDs.

Example:

"Compare flights AI101 and 6E201."

Arguments:

{{
    "flight_ids": [
        "AI101",
        "6E201"
    ]
}}


RULES
-----

1. Always select exactly one tool.

2. Future route/date search:
   use search_flights.

3. Current/realtime/today request:
   use get_realtime_flights.

4. Never use search_flights for a realtime request.

5. Do not require route/date for get_flight_details.

6. Do not require route/date for compare_flights.

7. Delhi = DEL.

8. Mumbai = BOM.

9. Bangalore/Bengaluru = BLR.

10. Tokyo = TYO.

11. Realtime must use:
    leg_id = "realtime"
    direction = "realtime".

12. For "today/current/live", do not invent flight_date.

13. Return only structured output.
"""


# ==================================================================
# FLIGHT AGENT
# ==================================================================


async def flight_agent_node(
    state: TravelState,
) -> TravelState:
    """
    Select the appropriate Flight MCP operation.

    Future:
        search_flights

    Realtime:
        get_realtime_flights

    Details:
        get_flight_details

    Comparison:
        compare_flights
    """

    llm = create_flight_llm()

    structured_llm = (
        llm.with_structured_output(
            FlightToolDecision
        )
    )

    user_query = state.get(
        "user_query",
        "",
    )

    # ==============================================================
    # STEP 1 — OPERATION SELECTION
    # ==============================================================

    initial_decision: FlightToolDecision = (
        await structured_llm.ainvoke(
            [
                (
                    "system",
                    _build_general_prompt(),
                ),
                (
                    "human",
                    user_query,
                ),
            ]
        )
    )

    validate_flight_tool_decision(
        initial_decision
    )

    # ==============================================================
    # FUTURE SEARCH
    # ==============================================================

    if (
        initial_decision.tool_name
        == "search_flights"
    ):

        legs = _build_flight_legs(
            state,
            initial_decision.arguments.model_dump(
                exclude_none=True
            ),
        )

        decisions: list[
            dict[str, Any]
        ] = []

        tool_calls: list[
            dict[str, Any]
        ] = []

        for leg in legs:

            decision: FlightToolDecision = (
                await structured_llm.ainvoke(
                    [
                        (
                            "system",
                            _build_search_prompt(
                                leg
                            ),
                        ),
                        (
                            "human",
                            user_query,
                        ),
                    ]
                )
            )

            validate_flight_tool_decision(
                decision
            )

            arguments = {
                "origin": leg[
                    "origin"
                ],
                "destination": leg[
                    "destination"
                ],
                "departure_date": leg[
                    "travel_date"
                ],
            }

            decision_dict = {
                "leg_id": leg[
                    "leg_id"
                ],
                "direction": leg[
                    "direction"
                ],
                "tool_name": (
                    decision.tool_name
                ),
                "arguments": arguments,
                "reasoning_summary": (
                    decision.reasoning_summary
                ),
            }

            decisions.append(
                decision_dict
            )

            tool_calls.append(
                {
                    "agent": "flight",
                    "leg_id": leg[
                        "leg_id"
                    ],
                    "direction": leg[
                        "direction"
                    ],
                    "tool": (
                        decision.tool_name
                    ),
                    "arguments": arguments,
                    "reasoning_summary": (
                        decision.reasoning_summary
                    ),
                }
            )

        first_decision = decisions[0]

        return {
            **state,

            "current_agent": "flight",

            "next_step": "flight_tool",

            "flight_legs": legs,

            "flight_tool_decision": (
                first_decision
            ),

            "flight_tool_decisions": (
                decisions
            ),

            "flight_tool_calls": [
                *state.get(
                    "flight_tool_calls",
                    [],
                ),
                *tool_calls,
            ],

            "tool_calls": [
                *state.get(
                    "tool_calls",
                    [],
                ),
                *tool_calls,
            ],

            "flight_leg_results": {},

            "flight_leg_verification": {},

            "flight_leg_verification_errors": {},
        }

    # ==============================================================
    # REALTIME SEARCH
    # ==============================================================

    if (
        initial_decision.tool_name
        == "get_realtime_flights"
    ):

        arguments = (
            initial_decision.arguments.model_dump(
                exclude_none=True
            )
        )

        # ----------------------------------------------------------
        # Do not send a guessed date for "today/current/live".
        # ----------------------------------------------------------

        realtime_markers = (
            "today",
            "current",
            "currently",
            "right now",
            "live",
            "realtime",
            "real-time",
        )

        query_lower = (
            user_query.lower()
        )

        if any(
            marker in query_lower
            for marker in realtime_markers
        ):

            arguments.pop(
                "flight_date",
                None
            )

        # ----------------------------------------------------------
        # Ensure realtime metadata is deterministic.
        # ----------------------------------------------------------

        arguments.setdefault(
            "limit",
            10,
        )

        tool_call = {
            "agent": "flight",
            "leg_id": "realtime",
            "direction": "realtime",
            "tool": "get_realtime_flights",
            "arguments": arguments,
            "reasoning_summary": (
                initial_decision.reasoning_summary
            ),
        }

        decision_dict = {
            "leg_id": "realtime",
            "direction": "realtime",
            "tool_name": (
                initial_decision.tool_name
            ),
            "arguments": arguments,
            "reasoning_summary": (
                initial_decision.reasoning_summary
            ),
        }

        return {
            **state,

            "current_agent": "flight",

            "next_step": "flight_tool",

            "flight_legs": [],

            "flight_tool_decision": (
                decision_dict
            ),

            "flight_tool_decisions": [
                decision_dict
            ],

            "flight_tool_calls": [
                *state.get(
                    "flight_tool_calls",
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

            "flight_leg_results": {},

            "flight_leg_verification": {},

            "flight_leg_verification_errors": {},
        }

    # ==============================================================
    # DETAILS / COMPARE
    # ==============================================================

    arguments = (
        initial_decision.arguments.model_dump()
    )

    tool_call = {
        "agent": "flight",
        "tool": (
            initial_decision.tool_name
        ),
        "arguments": arguments,
        "reasoning_summary": (
            initial_decision.reasoning_summary
        ),
    }

    decision_dict = {
        "tool_name": (
            initial_decision.tool_name
        ),
        "arguments": arguments,
        "reasoning_summary": (
            initial_decision.reasoning_summary
        ),
    }

    return {
        **state,

        "current_agent": "flight",

        "next_step": "flight_tool",

        "flight_tool_decision": (
            decision_dict
        ),

        "flight_tool_decisions": [
            decision_dict
        ],

        "flight_tool_calls": [
            *state.get(
                "flight_tool_calls",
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

        "flight_legs": [],

        "flight_leg_results": {},

        "flight_leg_verification": {},

        "flight_leg_verification_errors": {},
    }
