import pytest

from app.graph.graph import build_graph

from app.observability.tracing import (
    build_tripai_trace_config,
)


graph = build_graph()


@pytest.mark.asyncio
async def test_full_trip():

    initial_state = {
        "user_query": (
            "I want to travel from Delhi to Tokyo "
            "from 2026-09-15 to 2026-09-20. "
            "Find flights, hotels and create an itinerary."
        ),

        "tool_calls": [],

        "flight_results": [],

        "hotel_results": [],

        "itinerary_results": [],

        "errors": [],

        "max_iterations": 3,

        "flight_iteration": 0,

        "hotel_iteration": 0,

        "itinerary_iteration": 0,
    }

    trace_config = build_tripai_trace_config(
    user_query=initial_state["user_query"],
    environment="test",
    )

    result = await graph.ainvoke(
    initial_state,
    config=trace_config,
    )

    print("\n")
    print("=" * 70)
    print("FINAL TRIPAI RESULT")
    print("=" * 70)

    print("\nRequired Agents:")
    print(
        result.get(
            "required_agents"
        )
    )

    print("\nFlight Verification:")
    print(
        result.get(
            "flight_verification_passed"
        )
    )

    print("\nHotel Verification:")
    print(
        result.get(
            "hotel_verification_passed"
        )
    )

    print("\nItinerary Verification:")
    print(
        result.get(
            "itinerary_verification_passed"
        )
    )

    print("\nAggregated Results:")
    print(
        result.get(
            "aggregated_results"
        )
    )

    print("\nFinal Response:")
    print(
        result.get(
            "final_response"
        )
    )

    print("\n" + "=" * 70)

    # --------------------------------------------------------------
    # Supervisor
    # --------------------------------------------------------------

    assert result.get(
        "required_agents"
    )

    assert "flight" in result[
        "required_agents"
    ]

    assert "hotel" in result[
        "required_agents"
    ]

    assert "itinerary" in result[
        "required_agents"
    ]

    # --------------------------------------------------------------
    # Verification
    # --------------------------------------------------------------

    assert (
        result.get(
            "flight_verification_passed"
        )
        is True
    )

    assert (
        result.get(
            "hotel_verification_passed"
        )
        is True
    )

    assert (
        result.get(
            "itinerary_verification_passed"
        )
        is True
    )

    # --------------------------------------------------------------
    # Aggregation
    # --------------------------------------------------------------

    assert result.get(
        "aggregated_results"
    )

    assert result[
        "aggregated_results"
    ].get("flight")

    assert result[
        "aggregated_results"
    ].get("hotel")

    assert result[
        "aggregated_results"
    ].get("itinerary")

    # --------------------------------------------------------------
    # Final response
    # --------------------------------------------------------------

    assert result.get(
        "final_response"
    )

    assert isinstance(
        result["final_response"],
        str,
    )

    assert len(
        result["final_response"].strip()
    ) > 0