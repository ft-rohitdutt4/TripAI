import pytest

from app.graph.aggregator import (
    aggregate_results,
)


@pytest.mark.asyncio
async def test_aggregate_verified_results():

    state = {
        "user_query": (
            "I want to travel from Delhi to Tokyo "
            "from 2026-09-15 to 2026-09-20."
        ),

        "flight_results": [
            {
                "flight_id": "AI601",
                "origin": "DEL",
                "destination": "NRT",
                "price": 42000,
            }
        ],

        "hotel_results": [
            {
                "hotel_id": "H001",
                "name": "Tokyo Grand Hotel",
                "city": "Tokyo",
                "price_per_night": 18000,
            }
        ],

        "itinerary_results": [
            {
                "title": "Tokyo 5 Day Itinerary",
                "content": "Tokyo travel recommendations",
            }
        ],

        "flight_verification_passed": True,
        "hotel_verification_passed": True,
        "itinerary_verification_passed": True,
    }

    result = await aggregate_results(
        state
    )

    print("\nAggregated Results:")
    print(
        result["aggregated_results"]
    )

    assert result[
        "verification_passed"
    ] is True

    assert result[
        "aggregated_results"
    ]["flight"]

    assert result[
        "aggregated_results"
    ]["hotel"]

    assert result[
        "aggregated_results"
    ]["itinerary"]