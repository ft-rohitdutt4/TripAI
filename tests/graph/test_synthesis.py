import pytest

from app.graph.synthesizer import synthesis_node


@pytest.mark.asyncio
async def test_synthesis_node():

    state = {
        "user_query": (
            "I want to travel from Delhi to Tokyo "
            "from 2026-09-15 to 2026-09-20. "
            "Find flights, hotels and create an itinerary."
        ),

        "flight_results": [
            {
                "flight_id": "AI101",
                "airline": "Air India",
                "origin": "DEL",
                "destination": "TYO",
                "departure_date": "2026-09-15",
                "departure_time": "06:30",
                "arrival_time": "18:00",
                "duration_minutes": 450,
                "price": 6500,
                "currency": "INR",
                "stops": 1,
            }
        ],

        "hotel_results": [
            {
                "hotel_id": "H001",
                "name": "Tokyo Grand Hotel",
                "city": "Tokyo",
                "country": "Japan",
                "area": "Shinjuku",
                "rating": 5,
                "price_per_night": 18000,
                "currency": "JPY",
                "amenities": [
                    "WiFi",
                    "Pool",
                    "Gym",
                    "Restaurant",
                ],
                "check_in": "2026-09-15",
                "check_out": "2026-09-20",
            }
        ],

        "itinerary_results": [
            {
                "title": "Tokyo Travel Research",
                "content": (
                    "Tokyo offers attractions such as "
                    "Senso-ji, Meiji Shrine and Shibuya. "
                    "Popular food experiences include "
                    "sushi, ramen and Tsukiji. "
                    "Cultural activities include temples, "
                    "shrines and traditional neighborhoods."
                ),
            }
        ],

        "flight_verification_passed": True,
        "hotel_verification_passed": True,
        "itinerary_verification_passed": True,
    }

    result = await synthesis_node(
        state
    )

    print(
        "\n========================================"
    )

    print(
        "\nFinal Response:"
    )

    print(
        result.get(
            "final_response"
        )
    )

    print(
        "\n========================================"
    )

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