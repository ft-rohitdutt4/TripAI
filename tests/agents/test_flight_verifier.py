import pytest

from app.agents.flight.verifier import (
    flight_verifier_node,
)


@pytest.mark.asyncio
async def test_flight_verifier_success():

    state = {
        "user_query": (
            "Find flights from Delhi to Mumbai "
            "on 2026-09-15."
        ),

        "flight_results": [
            {
                "flight_id": "AI101",
                "airline": "Air India",
                "origin": "DEL",
                "destination": "BOM",
                "departure_date": "2026-09-15",
                "departure_time": "06:30",
                "arrival_time": "08:45",
                "duration_minutes": 135,
                "price": 6500,
                "currency": "INR",
                "stops": 0,
            }
        ],

        "flight_iteration": 0,

        "max_iterations": 3,
    }

    result = await flight_verifier_node(
        state
    )

    print(
        "\nVerification:"
    )

    print(
        result[
            "flight_verification_passed"
        ]
    )

    print(
        result[
            "flight_verification_reason"
        ]
    )

    assert result[
        "flight_verification_passed"
    ] is True


@pytest.mark.asyncio
async def test_realtime_flight_verifier_rejects_wrong_provider_date():
    state = {
        "user_query": (
            "Show live realtime flights from Delhi "
            "to Mumbai today."
        ),
        "required_agents": [
            "flight",
        ],
        "trip_requirements": {
            "origin": "Delhi",
            "destination": "Mumbai",
            "origin_iata": "DEL",
            "destination_iata": "BOM",
            "departure_date": "2026-08-13",
            "realtime_flights": True,
            "needs_flights": True,
        },
        "flight_tool_decision": {
            "tool_name": "get_realtime_flights",
            "arguments": {
                "departure_airport": "DEL",
                "arrival_airport": "BOM",
            },
        },
        "flight_results": [
            {
                "flight_id": "6E449",
                "airline": "IndiGo",
                "origin": "DEL",
                "destination": "BOM",
                "flight_date": "2026-08-14",
                "departure_time": "2026-08-14T05:00:00+00:00",
                "arrival_time": "2026-08-14T07:15:00+00:00",
            }
        ],
    }

    result = await flight_verifier_node(
        state
    )

    assert result[
        "flight_verification_passed"
    ] is False
    assert any(
        "2026-08-13" in error
        and "2026-08-14" in error
        for error in result[
            "flight_verification_errors"
        ]
    )


@pytest.mark.asyncio
async def test_realtime_flight_verifier_accepts_matching_provider_date():
    state = {
        "user_query": (
            "Show live realtime flights from Delhi "
            "to Mumbai today."
        ),
        "required_agents": [
            "flight",
        ],
        "trip_requirements": {
            "origin": "Delhi",
            "destination": "Mumbai",
            "origin_iata": "DEL",
            "destination_iata": "BOM",
            "departure_date": "2026-08-13",
            "realtime_flights": True,
            "needs_flights": True,
        },
        "flight_tool_decision": {
            "tool_name": "get_realtime_flights",
            "arguments": {
                "departure_airport": "DEL",
                "arrival_airport": "BOM",
            },
        },
        "flight_results": [
            {
                "flight_id": "6E449",
                "airline": "IndiGo",
                "origin": "DEL",
                "destination": "BOM",
                "flight_date": "2026-08-13",
                "departure_time": "2026-08-13T05:00:00+00:00",
                "arrival_time": "2026-08-13T07:15:00+00:00",
            }
        ],
    }

    result = await flight_verifier_node(
        state
    )

    assert result[
        "flight_verification_passed"
    ] is True
