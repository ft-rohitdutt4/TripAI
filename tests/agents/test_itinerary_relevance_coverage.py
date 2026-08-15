import pytest

from app.agents.itinerary.verifier import (
    itinerary_verifier_node,
)


@pytest.mark.asyncio
async def test_itinerary_verifier_rejects_wrong_destination():
    state = {
        "user_query": (
            "Create a 5-day itinerary for Mumbai "
            "focused on food and culture."
        ),
        "destination": "Mumbai",
        "trip_requirements": {
            "destination": "Mumbai",
            "duration_days": 5,
            "needs_itinerary": True,
        },
        "itinerary_results": [
            {
                "title": "Coastal Maharashtra escapes",
                "content": (
                    "Gokarna has beach walks, seafood restaurants, "
                    "temple culture, and viewpoints. Lonavala has "
                    "parks, viewpoints, forts, food stalls, markets, "
                    "museums nearby, walking tours, activities, and "
                    "transport notes. Guhagar has beaches, local "
                    "cuisine, temple visits, markets, and cultural "
                    "experiences for several days."
                ),
            }
        ],
    }

    result = await itinerary_verifier_node(
        state
    )

    details = result[
        "itinerary_verification_details"
    ]

    assert result[
        "itinerary_verification_passed"
    ] is False
    assert details[
        "destination_relevant"
    ] is False


@pytest.mark.asyncio
async def test_itinerary_verifier_requires_day_coverage():
    state = {
        "user_query": (
            "Create a 5-day itinerary for Mumbai "
            "focused on food and culture."
        ),
        "destination": "Mumbai",
        "trip_requirements": {
            "destination": "Mumbai",
            "duration_days": 5,
            "needs_itinerary": True,
        },
        "itinerary_results": [
            {
                "title": "Mumbai five day research",
                "content": (
                    "Day 1 in Mumbai can focus on Gateway of India, "
                    "Colaba, and Kala Ghoda landmarks. Day 2 in "
                    "Mumbai can focus on Elephanta Caves, heritage "
                    "history, museum visits, and ferry-linked culture. "
                    "Day 3 in Mumbai can focus on Crawford Market, "
                    "Mohammed Ali Road food, local cuisine, restaurants, "
                    "and markets. Day 4 in Mumbai can focus on Bandra, "
                    "neighborhood walks, street art, shopping, parks, "
                    "and seaside viewpoints. Day 5 in Mumbai can focus "
                    "on Sanjay Gandhi National Park, Kanheri Caves, "
                    "indoor museum options, unique local activities, "
                    "train or taxi transportation between areas, and "
                    "additional cultural experiences."
                ),
            }
        ],
    }

    result = await itinerary_verifier_node(
        state
    )

    details = result[
        "itinerary_verification_details"
    ]

    assert result[
        "itinerary_verification_passed"
    ] is True
    assert details[
        "destination_relevant"
    ] is True
    assert details[
        "supported_day_count"
    ] >= 5
    assert details[
        "coverage_score"
    ] == 1.0


@pytest.mark.asyncio
async def test_itinerary_verifier_accepts_specific_dubai_research_terms():
    state = {
        "user_query": (
            "Create a 2-day Dubai itinerary focused on "
            "food, culture, and major attractions."
        ),
        "destination": "Dubai",
        "trip_requirements": {
            "destination": "Dubai",
            "itinerary_days": 2,
            "needs_itinerary": True,
        },
        "itinerary_results": [
            {
                "title": "Dubai attractions and culture",
                "content": (
                    "Day 1 in Dubai can include Burj Khalifa, "
                    "Dubai Mall, the Dubai Fountain, Dubai "
                    "Aquarium, Gold Souk, and a Dubai Creek "
                    "dhow cruise. Day 2 in Dubai can include "
                    "Dubai Marina, Palm Jumeirah Island, "
                    "Atlantis, afternoon tea at Burj Al Arab, "
                    "Dubai Frame, and a desert safari."
                ),
            }
        ],
    }

    result = await itinerary_verifier_node(
        state
    )

    details = result[
        "itinerary_verification_details"
    ]

    assert result[
        "itinerary_verification_passed"
    ] is True
    assert details[
        "supported_day_count"
    ] >= 2
    assert "major_attractions" in details[
        "matched_categories"
    ]
    assert "activities" in details[
        "matched_categories"
    ]


@pytest.mark.asyncio
async def test_itinerary_verifier_rejects_short_generic_research():
    state = {
        "user_query": (
            "Create a 2-day Dubai itinerary focused on "
            "food, culture, and major attractions."
        ),
        "destination": "Dubai",
        "trip_requirements": {
            "destination": "Dubai",
            "itinerary_days": 2,
            "needs_itinerary": True,
        },
        "itinerary_results": [
            {
                "title": "Dubai trip ideas",
                "content": (
                    "Dubai has food, culture, attractions, "
                    "and activities."
                ),
            }
        ],
    }

    result = await itinerary_verifier_node(
        state
    )

    assert result[
        "itinerary_verification_passed"
    ] is False
