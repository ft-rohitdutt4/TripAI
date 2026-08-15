from __future__ import annotations

import pytest

from app.graph.nodes import (
    run_flight_branch,
    run_hotel_branch,
    run_itinerary_branch,
)


# ==================================================================
# FLIGHT FAILURE
# ==================================================================


@pytest.mark.asyncio
async def test_flight_branch_failure_is_captured(
    monkeypatch,
):
    """
    Flight provider failure should be converted into
    flight_execution_error instead of crashing.
    """

    async def fake_flight_agent(
        state,
    ):
        return {
            **state,

            "flight_tool_decision": {
                "tool_name": "search_flights",
                "arguments": {
                    "origin": "DEL",
                    "destination": "TYO",
                    "departure_date": "2026-09-15",
                },
            },

            "flight_tool_decisions": [
                {
                    "leg_id": "outbound",
                    "direction": "outbound",
                    "tool_name": "search_flights",
                    "arguments": {
                        "origin": "DEL",
                        "destination": "TYO",
                        "departure_date": "2026-09-15",
                    },
                }
            ],

            "flight_tool_calls": [],
        }

    async def fake_flight_executor(
        state,
    ):
        return {
            **state,

            "flight_results": [],

            "flight_leg_results": {
                "outbound": [],
            },

            "flight_execution_error": {
                "provider": "flight",
                "code": "TOOL_EXECUTION_ERROR",
                "message": "Simulated flight provider failure.",
                "retryable": True,
                "leg_id": "outbound",
            },
        }

    async def fake_flight_verifier(
        state,
    ):
        return {
            **state,

            "flight_verification_passed": False,

            "flight_verification_errors": [
                "No flight results were returned for the outbound leg."
            ],

            "flight_verification_reason": (
                "Flight verification failed."
            ),

            "flight_leg_verification": {
                "outbound": False,
            },

            "flight_leg_verification_errors": {
                "outbound": [
                    "No flight results were returned for the outbound leg."
                ],
            },
        }

    monkeypatch.setattr(
        "app.graph.nodes.flight_agent_node",
        fake_flight_agent,
    )

    monkeypatch.setattr(
        "app.graph.nodes.flight_tool_executor_node",
        fake_flight_executor,
    )

    monkeypatch.setattr(
        "app.graph.nodes.flight_verifier_node",
        fake_flight_verifier,
    )

    state = {
        "user_query": (
            "Travel from Delhi to Tokyo "
            "from 2026-09-15 to 2026-09-20."
        ),
        "flight_results": [],
        "flight_tool_calls": [],
        "tool_calls": [],
    }

    result = await run_flight_branch(
        state
    )

    assert result[
        "flight_results"
    ] == []

    assert result[
        "flight_execution_error"
    ] is not None

    assert (
        result[
            "flight_execution_error"
        ]["code"]
        == "TOOL_EXECUTION_ERROR"
    )

    assert (
        result[
            "flight_verification_passed"
        ]
        is False
    )


# ==================================================================
# HOTEL FAILURE
# ==================================================================


@pytest.mark.asyncio
async def test_hotel_branch_failure_is_captured(
    monkeypatch,
):
    """
    Hotel provider failure should be captured in
    hotel_execution_error.
    """

    async def fake_hotel_agent(
        state,
    ):
        return {
            **state,

            "hotel_tool_decision": {
                "tool_name": "search_hotels_live",
                "arguments": {
                    "city": "Tokyo",
                    "check_in": "2026-09-15",
                    "check_out": "2026-09-20",
                    "adults": 1,
                    "rooms": 1,
                },
            },

            "hotel_tool_calls": [],
        }

    async def fake_hotel_executor(
        state,
    ):
        return {
            **state,

            "hotel_results": [],

            "hotel_execution_error": {
                "provider": "hotelbeds",
                "code": "TOOL_EXECUTION_ERROR",
                "message": (
                    "Simulated Hotelbeds failure."
                ),
                "retryable": True,
            },
        }

    async def fake_hotel_verifier(
        state,
    ):
        return {
            **state,

            "hotel_verification_passed": False,

            "hotel_verification_errors": [
                "No hotel results were returned."
            ],

            "hotel_verification_reason": (
                "Hotel verification failed."
            ),
        }

    monkeypatch.setattr(
        "app.graph.nodes.hotel_agent_node",
        fake_hotel_agent,
    )

    monkeypatch.setattr(
        "app.graph.nodes.hotel_tool_executor_node",
        fake_hotel_executor,
    )

    monkeypatch.setattr(
        "app.graph.nodes.hotel_verifier_node",
        fake_hotel_verifier,
    )

    state = {
        "user_query": (
            "Find hotels in Tokyo "
            "from 2026-09-15 to 2026-09-20."
        ),
        "hotel_results": [],
        "hotel_tool_calls": [],
        "tool_calls": [],
    }

    result = await run_hotel_branch(
        state
    )

    assert result[
        "hotel_results"
    ] == []

    assert result[
        "hotel_execution_error"
    ] is not None

    assert (
        result[
            "hotel_execution_error"
        ]["code"]
        == "TOOL_EXECUTION_ERROR"
    )

    assert (
        result[
            "hotel_verification_passed"
        ]
        is False
    )


# ==================================================================
# ITINERARY / TAVILY FAILURE
# ==================================================================


@pytest.mark.asyncio
async def test_itinerary_branch_failure_is_captured(
    monkeypatch,
):
    """
    Tavily failure should be captured in
    itinerary_execution_error.
    """

    async def fake_itinerary_agent(
        state,
    ):
        return {
            **state,

            "itinerary_tool_decision": {
                "tool_name": "tavily_search",
                "arguments": {
                    "query": (
                        "Tokyo itinerary attractions "
                        "culture food transportation"
                    ),
                    "topic": "general",
                },
            },

            "itinerary_tool_calls": [],
        }

    async def fake_itinerary_executor(
        state,
    ):
        return {
            **state,

            "itinerary_results": [],

            "itinerary_execution_error": {
                "provider": "tavily",
                "code": "TOOL_EXECUTION_ERROR",
                "message": (
                    "Simulated Tavily failure."
                ),
                "retryable": True,
            },
        }

    async def fake_itinerary_verifier(
        state,
    ):
        return {
            **state,

            "itinerary_verification_passed": False,

            "itinerary_verification_errors": [
                "No itinerary research results were returned."
            ],

            "itinerary_verification_reason": (
                "Itinerary verification failed."
            ),
        }

    monkeypatch.setattr(
        "app.graph.nodes.itinerary_agent_node",
        fake_itinerary_agent,
    )

    monkeypatch.setattr(
        "app.graph.nodes.itinerary_tool_executor_node",
        fake_itinerary_executor,
    )

    monkeypatch.setattr(
        "app.graph.nodes.itinerary_verifier_node",
        fake_itinerary_verifier,
    )

    state = {
        "user_query": (
            "Create a Tokyo itinerary "
            "for 2026-09-15 to 2026-09-20."
        ),
        "itinerary_results": [],
        "itinerary_tool_calls": [],
        "tool_calls": [],
    }

    result = await run_itinerary_branch(
        state
    )

    assert result[
        "itinerary_results"
    ] == []

    assert result[
        "itinerary_execution_error"
    ] is not None

    assert (
        result[
            "itinerary_execution_error"
        ]["code"]
        == "TOOL_EXECUTION_ERROR"
    )

    assert (
        result[
            "itinerary_verification_passed"
        ]
        is False
    )