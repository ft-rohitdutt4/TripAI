from __future__ import annotations

from app.agents.flight.agent import (
    flight_agent_node,
)
from app.agents.flight.executor import (
    flight_tool_executor_node,
)
from app.agents.flight.verifier import (
    flight_verifier_node,
)
from app.agents.flight.ranker import (
    rank_flights,
)

from app.agents.hotel.agent import (
    hotel_agent_node,
)
from app.agents.hotel.executor import (
    hotel_tool_executor_node,
)
from app.agents.hotel.verifier import (
    hotel_verifier_node,
)
from app.agents.hotel.ranker import (
    rank_hotels,
)

from app.agents.itinerary.agent import (
    itinerary_agent_node,
)
from app.agents.itinerary.executor import (
    itinerary_tool_executor_node,
)
from app.agents.itinerary.verifier import (
    itinerary_verifier_node,
)


# ==================================================================
# FLIGHT BRANCH
# ==================================================================


def _is_realtime_flight_branch(
    state,
) -> bool:
    for decision in state.get(
        "flight_tool_decisions",
        [],
    ):
        if (
            isinstance(
                decision,
                dict,
            )
            and decision.get("tool_name")
            == "get_realtime_flights"
        ):
            return True

    decision = state.get(
        "flight_tool_decision"
    )

    return (
        isinstance(
            decision,
            dict,
        )
        and decision.get("tool_name")
        == "get_realtime_flights"
    )


async def run_flight_branch(
    state,
):
    """
    Flight branch:

        Agent
          -> MCP / flight provider
          -> Verifier
    """

    # --------------------------------------------------------------
    # Agent
    # --------------------------------------------------------------

    branch_state = await flight_agent_node(
        state
    )

    # --------------------------------------------------------------
    # Executor
    # --------------------------------------------------------------

    branch_state = (
        await flight_tool_executor_node(
            branch_state
        )
    )

    # --------------------------------------------------------------
    # Verifier
    # --------------------------------------------------------------

    branch_state = (
        await flight_verifier_node(
            branch_state
        )
    )

    branch_state = {
        **branch_state,
        "flight_results": rank_flights(
            branch_state.get(
                "flight_results",
                [],
            ),
            requested_departure_date=(
                branch_state.get(
                    "departure_date"
                )
                if _is_realtime_flight_branch(
                    branch_state
                )
                else None
            ),
        ),
    }

    return {
        "flight_results": (
            branch_state.get(
                "flight_results",
                [],
            )
        ),

        "flight_legs": (
            branch_state.get(
                "flight_legs",
                [],
            )
        ),

        "current_flight_leg": (
            branch_state.get(
                "current_flight_leg"
            )
        ),

        "flight_leg_results": (
            branch_state.get(
                "flight_leg_results",
                {},
            )
        ),

        "flight_leg_verification": (
            branch_state.get(
                "flight_leg_verification",
                {},
            )
        ),

        "flight_leg_verification_errors": (
            branch_state.get(
                "flight_leg_verification_errors",
                {},
            )
        ),

        "flight_tool_decision": (
            branch_state.get(
                "flight_tool_decision"
            )
        ),

        "flight_tool_decisions": (
            branch_state.get(
                "flight_tool_decisions",
                [],
            )
        ),

        "flight_tool_calls": (
            branch_state.get(
                "flight_tool_calls",
                [],
            )
        ),

        "flight_verification_passed": (
            branch_state.get(
                "flight_verification_passed",
                False,
            )
        ),

        "flight_verification_errors": (
            branch_state.get(
                "flight_verification_errors",
                [],
            )
        ),

        "flight_verification_reason": (
            branch_state.get(
                "flight_verification_reason",
                "",
            )
        ),

        "flight_execution_error": (
            branch_state.get(
                "flight_execution_error"
            )
        ),

        "flight_iteration": (
            branch_state.get(
                "flight_iteration",
                0,
            )
        ),
    }

# ==================================================================
# HOTEL BRANCH
# ==================================================================


async def run_hotel_branch(
    state,
):
    """
    Hotel branch:

        Agent
          ↓
        MCP / Hotelbeds
          ↓
        Verifier
    """

    branch_state = await hotel_agent_node(
        state
    )

    branch_state = (
        await hotel_tool_executor_node(
            branch_state
        )
    )

    branch_state = (
        await hotel_verifier_node(
            branch_state
        )
    )

    branch_state = {
        **branch_state,
        "hotel_results": rank_hotels(
            branch_state.get(
                "hotel_results",
                [],
            )
        ),
    }

    return {
        "hotel_results": branch_state.get(
            "hotel_results",
            [],
        ),

        "hotel_tool_decision": (
            branch_state.get(
                "hotel_tool_decision"
            )
        ),

        "hotel_tool_calls": (
            branch_state.get(
                "hotel_tool_calls",
                [],
            )
        ),

        "hotel_verification_passed": (
            branch_state.get(
                "hotel_verification_passed",
                False,
            )
        ),

        "hotel_verification_errors": (
            branch_state.get(
                "hotel_verification_errors",
                [],
            )
        ),

        "hotel_verification_reason": (
            branch_state.get(
                "hotel_verification_reason",
                "",
            )
        ),

        "hotel_execution_error": (
            branch_state.get(
                "hotel_execution_error"
            )
        ),

        "hotel_iteration": (
            branch_state.get(
                "hotel_iteration",
                0,
            )
        ),
    }


# ==================================================================
# ITINERARY BRANCH
# ==================================================================


async def run_itinerary_branch(
    state,
):
    """
    Itinerary branch:

        Agent
          ↓
        Tavily MCP
          ↓
        Verifier
    """

    branch_state = await itinerary_agent_node(
        state
    )

    branch_state = (
        await itinerary_tool_executor_node(
            branch_state
        )
    )

    branch_state = (
        await itinerary_verifier_node(
            branch_state
        )
    )

    if (
        not branch_state.get(
            "itinerary_verification_passed",
            False,
        )
        and branch_state.get(
            "itinerary_iteration",
            0,
        )
        < branch_state.get(
            "max_iterations",
            3,
        )
    ):
        retry_decision = _build_itinerary_retry_decision(
            branch_state
        )

        retry_state = {
            **branch_state,
            "itinerary_tool_decision": retry_decision,
            "itinerary_tool_decisions": [
                retry_decision
            ],
            "itinerary_tool_calls": [
                *branch_state.get(
                    "itinerary_tool_calls",
                    [],
                ),
                {
                    "agent": "itinerary",
                    "tool": retry_decision[
                        "tool_name"
                    ],
                    "category": retry_decision[
                        "category"
                    ],
                    "arguments": retry_decision[
                        "arguments"
                    ],
                    "reasoning_summary": retry_decision[
                        "reasoning_summary"
                    ],
                },
            ],
            "itinerary_iteration": (
                branch_state.get(
                    "itinerary_iteration",
                    0,
                )
                + 1
            ),
        }

        retry_state = (
            await itinerary_tool_executor_node(
                retry_state
            )
        )

        branch_state = {
            **retry_state,
            "itinerary_results": [
                *branch_state.get(
                    "itinerary_results",
                    [],
                ),
                *retry_state.get(
                    "itinerary_results",
                    [],
                ),
            ],
        }

        branch_state = (
            await itinerary_verifier_node(
                branch_state
            )
        )

    return {
        "itinerary_results": (
            branch_state.get(
                "itinerary_results",
                [],
            )
        ),

        "itinerary_tool_decision": (
            branch_state.get(
                "itinerary_tool_decision"
            )
        ),

        "itinerary_tool_decisions": (
            branch_state.get(
                "itinerary_tool_decisions",
                [],
            )
        ),

        "itinerary_research_plan": (
            branch_state.get(
                "itinerary_research_plan",
                [],
            )
        ),

        "itinerary_tool_calls": (
            branch_state.get(
                "itinerary_tool_calls",
                [],
            )
        ),

        "itinerary_verification_passed": (
            branch_state.get(
                "itinerary_verification_passed",
                False,
            )
        ),

        "itinerary_verification_errors": (
            branch_state.get(
                "itinerary_verification_errors",
                [],
            )
        ),

        "itinerary_verification_reason": (
            branch_state.get(
                "itinerary_verification_reason",
                "",
            )
        ),

        "itinerary_verification_details": (
            branch_state.get(
                "itinerary_verification_details",
                {},
            )
        ),

        "itinerary_execution_error": (
            branch_state.get(
                "itinerary_execution_error"
            )
        ),

        "itinerary_iteration": (
            branch_state.get(
                "itinerary_iteration",
                0,
            )
        ),
    }


# ==================================================================
# AGGREGATOR
# ==================================================================

async def aggregate_agent_results(
    state,
):
    """
    Aggregate all specialist-agent results into the state
    structure expected by the graph and tests.
    """

    tool_calls = []

    tool_calls.extend(
        state.get(
            "flight_tool_calls",
            [],
        )
    )

    tool_calls.extend(
        state.get(
            "hotel_tool_calls",
            [],
        )
    )

    tool_calls.extend(
        state.get(
            "itinerary_tool_calls",
            [],
        )
    )

    branch_errors = []

    for key in (
        "flight_execution_error",
        "hotel_execution_error",
        "itinerary_execution_error",
    ):
        error = state.get(key)

        if error:
            branch_errors.append(error)

    # --------------------------------------------------------------
    # Keep the existing graph/test contract:
    #
    # aggregated_results["flight"]
    # aggregated_results["hotel"]
    # aggregated_results["itinerary"]
    # --------------------------------------------------------------

    aggregated_results = {
        "flight": state.get(
            "flight_results",
            [],
        ),
        "hotel": state.get(
            "hotel_results",
            [],
        ),
        "itinerary": state.get(
            "itinerary_results",
            [],
        ),
        "tool_calls": tool_calls,
        "branch_errors": branch_errors,
    }

    return {
        "aggregated_results": aggregated_results,
        "tool_calls": tool_calls,
        "branch_errors": branch_errors,
    }


def _build_itinerary_retry_decision(
    state,
) -> dict:
    details = state.get(
        "itinerary_verification_details",
        {},
    )

    requirements = state.get(
        "trip_requirements",
        {},
    )

    destination = (
        state.get(
            "destination"
        )
        or (
            requirements.get(
                "destination"
            )
            if isinstance(
                requirements,
                dict,
            )
            else None
        )
        or "the requested destination"
    )

    requested_days = (
        details.get(
            "requested_day_count"
        )
        or (
            requirements.get(
                "itinerary_days"
            )
            or requirements.get(
                "duration_days"
            )
            if isinstance(
                requirements,
                dict,
            )
            else None
        )
    )

    supported_days = details.get(
        "supported_day_count",
        0,
    )

    errors = details.get(
        "verification_errors",
        [],
    )

    query = (
        f"Research only {destination} itinerary information. "
        f"Previous verification failed with: {errors}. "
        "Find additional destination-specific, named, distinct "
        "places and experiences that can support a grounded "
        "day-by-day itinerary. "
    )

    if requested_days:
        query += (
            f"The itinerary needs {requested_days} days and "
            f"currently only {supported_days} days appear "
            "supported. "
        )

    query += (
        "Prioritize missing coverage across neighborhoods, "
        "major attractions, culture/history, museums or indoor "
        "options, food areas, parks/markets/viewpoints, unique "
        "local activities, and relevant half-day experiences. "
        "Exclude flights, airlines, airports, hotels, hotel "
        "availability, hotel prices, and hotel recommendations. "
        "Do not include places outside the requested destination "
        "unless they are explicitly framed as nearby day trips."
    )

    return {
        "tool_name": "tavily_search",
        "category": "semantic_retry",
        "arguments": {
            "query": query,
            "topic": "general",
        },
        "reasoning_summary": (
            "Retry Tavily with a stricter destination-specific "
            "query based on itinerary verification errors."
        ),
    }
