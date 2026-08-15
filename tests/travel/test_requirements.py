from app.travel.requirements import (
    normalize_travel_requirements,
)


def test_normalizes_common_natural_language_prompts():
    cases = [
        (
            "I'm going to Kyoto next month",
            "Kyoto",
        ),
        (
            "Plan four nights in Rome",
            "Rome",
        ),
        (
            "Two days in Singapore focused on food",
            "Singapore",
        ),
        (
            "Paris from Sept 10 to Sept 15",
            "Paris",
        ),
        (
            "Plan a week in Bali",
            "Bali",
        ),
    ]

    for query, destination in cases:
        requirements = normalize_travel_requirements(
            query
        )

        assert requirements.destination == destination


def test_normalizes_duration_dates_and_origin_without_guessing_iata():
    requirements = normalize_travel_requirements(
        "I want to leave Delhi today",
        required_agents=[
            "flight",
        ],
    )

    assert requirements.origin == "Delhi"
    assert requirements.departure_date
    assert requirements.origin_iata is None
    assert requirements.destination_iata is None
    assert requirements.realtime_flights is False


def test_hyphenated_duration_is_supported():
    requirements = normalize_travel_requirements(
        "Create a 5-day itinerary for Mumbai",
        required_agents=[
            "itinerary",
        ],
    )

    assert requirements.destination == "Mumbai"
    assert requirements.duration_days == 5
    assert requirements.itinerary_days == 5
    assert requirements.nights == 4


def test_itinerary_days_are_distinct_from_hotel_nights():
    requirements = normalize_travel_requirements(
        (
            "Show live realtime flights from Delhi to Mumbai today, "
            "find live hotels in Mumbai for the next 2 nights for "
            "2 adults, and create a 2-day Mumbai itinerary focused "
            "on food and culture."
        ),
        required_agents=[
            "flight",
            "hotel",
            "itinerary",
        ],
    )

    assert requirements.destination == "Mumbai"
    assert requirements.nights == 2


def test_extracts_attractions_as_itinerary_interest():
    requirements = normalize_travel_requirements(
        (
            "Create a 2-day Dubai itinerary focused on "
            "food, culture, and major attractions."
        ),
        required_agents=[
            "itinerary",
        ],
    )

    assert "food" in requirements.interests
    assert "culture" in requirements.interests
    assert "attractions" in requirements.interests
    assert requirements.destination == "Dubai"
    assert requirements.itinerary_days == 2
    assert requirements.duration_days == 2
