from app.graph.final_validator import (
    validate_final_response,
)


def test_final_validator_requires_all_requested_days():
    state = {
        "user_query": (
            "Create a 3-day itinerary for Rome."
        ),
        "required_agents": [
            "itinerary",
        ],
        "trip_requirements": {
            "destination": "Rome",
            "duration_days": 3,
            "needs_itinerary": True,
        },
    }

    result = validate_final_response(
        "Day 1: Colosseum.\nDay 2: Vatican.",
        state,
    )

    assert result["passed"] is False
    assert "Missing Day 3 in itinerary." in result[
        "errors"
    ]


def test_final_validator_preserves_provider_currency():
    state = {
        "user_query": (
            "Find hotels in Mumbai from 2026-09-10 "
            "to 2026-09-12."
        ),
        "required_agents": [
            "hotel",
        ],
        "trip_requirements": {
            "destination": "Mumbai",
            "departure_date": "2026-09-10",
            "return_date": "2026-09-12",
            "needs_hotels": True,
        },
        "hotel_results": [
            {
                "name": "Provider Hotel",
                "currency": "EUR",
                "check_in": "2026-09-10",
                "check_out": "2026-09-12",
            }
        ],
    }

    result = validate_final_response(
        "Hotel options: Provider Hotel costs 100 INR.",
        state,
    )

    assert result["passed"] is False
    assert any(
        "EUR" in error
        for error in result["errors"]
    )


def test_final_validator_uses_itinerary_days_over_hotel_span():
    state = {
        "user_query": (
            "Show live realtime flights from Delhi to Mumbai today, "
            "find live hotels in Mumbai for the next 2 nights for "
            "2 adults, and create a 2-day Mumbai itinerary focused "
            "on food and culture."
        ),
        "required_agents": [
            "flight",
            "hotel",
            "itinerary",
        ],
        "trip_requirements": {
            "origin": "Delhi",
            "destination": "Mumbai",
            "departure_date": "2026-08-14",
            "return_date": "2026-08-16",
            "duration_days": 3,
            "nights": 2,
            "itinerary_days": 2,
            "needs_flights": True,
            "needs_hotels": True,
            "needs_itinerary": True,
        },
        "hotel_results": [
            {
                "name": "Provider Hotel",
                "currency": "EUR",
                "check_in": "2026-08-14",
                "check_out": "2026-08-16",
            }
        ],
    }

    result = validate_final_response(
        (
            "Flight options\n"
            "Hotel options EUR\n"
            "Day-by-day itinerary\n"
            "Day 1: Supported activity.\n"
            "Day 2: Supported activity."
        ),
        state,
    )

    assert result["passed"] is True


def test_final_validator_rejects_unsupported_generic_advice():
    state = {
        "user_query": (
            "Find live hotels in Mumbai for 2 adults."
        ),
        "required_agents": [
            "hotel",
        ],
        "trip_requirements": {
            "destination": "Mumbai",
            "needs_hotels": True,
        },
        "hotel_results": [],
    }

    result = validate_final_response(
        (
            "Hotel options\n"
            "Live hotel search returned no results. "
            "You may need to try a different provider "
            "or adjust dates."
        ),
        state,
    )

    assert result["passed"] is False
    assert any(
        "unsupported generic advice" in error.lower()
        for error in result["errors"]
    )


def test_final_validator_rejects_invented_return_flight():
    state = {
        "user_query": (
            "Show live flights from Bengaluru to Dubai today."
        ),
        "required_agents": [
            "flight",
        ],
        "trip_requirements": {
            "origin": "Bengaluru",
            "destination": "Dubai",
            "departure_date": "2026-08-15",
            "return_date": "2026-08-17",
            "needs_flights": True,
        },
        "flight_results": [
            {
                "flight_id": "EK565",
                "direction": "realtime",
                "origin": "BLR",
                "destination": "DXB",
            }
        ],
    }

    result = validate_final_response(
        (
            "Flight options: EK565.\n"
            "Return: Dubai to Bengaluru on 2026-08-17."
        ),
        state,
    )

    assert result["passed"] is False
    assert any(
        "return/inbound flight" in error
        for error in result["errors"]
    )
