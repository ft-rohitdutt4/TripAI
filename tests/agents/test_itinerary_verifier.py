import pytest

from app.agents.itinerary.verifier import (
    itinerary_verifier_node,
)


@pytest.mark.asyncio
async def test_itinerary_verifier_success():

    state = {
        "user_query": (
            "Create a 5-day itinerary for Tokyo "
            "focused on food, culture and "
            "popular attractions."
        ),

        "itinerary_results": [
            {
                "title": "Tokyo 5-Day Travel Guide",
                "content": (
                    "Tokyo is suitable for a 5-day "
                    "itinerary combining food, culture "
                    "and popular attractions. "

                    "Day 1 can focus on Asakusa and "
                    "traditional Tokyo, including "
                    "Senso-ji Temple, Nakamise Street "
                    "and nearby Japanese restaurants. "

                    "Day 2 can cover modern Tokyo around "
                    "Shibuya and Harajuku, including "
                    "Shibuya Crossing, Meiji Shrine "
                    "and Takeshita Street, with local "
                    "food options. "

                    "Day 3 can focus on Tokyo's food "
                    "culture, including Tsukiji Outer "
                    "Market, Ginza and local sushi "
                    "and Japanese cuisine experiences. "

                    "Day 4 can explore Ueno and "
                    "Akihabara, including Ueno Park, "
                    "museums, temples and the Akihabara "
                    "district. "

                    "Day 5 can cover Odaiba and Tokyo "
                    "Bay along with additional "
                    "sightseeing, shopping and "
                    "restaurants. "

                    "The itinerary therefore provides "
                    "coverage of culture, food and "
                    "popular attractions across "
                    "five days."
                ),
            }
        ],

        "itinerary_iteration": 0,

        "max_iterations": 3,
    }

    result = await itinerary_verifier_node(
        state
    )

    print(
        "\nItinerary Verification:"
    )

    print(
        result[
            "itinerary_verification_passed"
        ]
    )

    print(
        result[
            "itinerary_verification_reason"
        ]
    )

    assert result[
        "itinerary_verification_passed"
    ] is True