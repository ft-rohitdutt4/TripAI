import pytest

from app.agents.hotel.verifier import (
    hotel_verifier_node,
)


@pytest.mark.asyncio
async def test_hotel_verifier_success():

    state = {
        "user_query": (
            "Find hotels in Tokyo "
            "from 2026-09-15 to 2026-09-20."
        ),

        "hotel_results": [
            {
                "hotel_id": "H001",
                "name": "Tokyo Grand Hotel",
                "city": "Tokyo",
                "country": "Japan",
                "area": "Shinjuku",

                # --------------------------------------------------
                # Availability
                # --------------------------------------------------

                "check_in": "2026-09-15",
                "check_out": "2026-09-20",

                # --------------------------------------------------
                # Hotel information
                # --------------------------------------------------

                "rating": 5,

                "price_per_night": 18000,

                "currency": "JPY",

                "amenities": [
                    "WiFi",
                    "Pool",
                    "Gym",
                    "Restaurant",
                ],
            }
        ],

        "hotel_iteration": 0,

        "max_iterations": 3,
    }

    result = await hotel_verifier_node(
        state
    )

    print(
        "\nHotel Verification:"
    )

    print(
        result[
            "hotel_verification_passed"
        ]
    )

    print(
        result[
            "hotel_verification_reason"
        ]
    )

    print(
        result[
            "hotel_verification_errors"
        ]
    )

    assert result[
        "hotel_verification_passed"
    ] is True