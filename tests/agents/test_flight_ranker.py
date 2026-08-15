from app.agents.flight.ranker import (
    rank_flights,
)


def test_rank_flights_filters_off_date_realtime_results_and_dedupes():
    flights = [
        {
            "flight_id": "EK569",
            "airline": "Emirates",
            "origin": "BLR",
            "destination": "DXB",
            "flight_date": "2026-08-14",
            "departure_time": "2026-08-14T05:00:00+00:00",
        },
        {
            "flight_id": "EK565",
            "airline": "Emirates",
            "origin": "BLR",
            "destination": "DXB",
            "flight_date": "2026-08-13",
            "departure_time": "2026-08-13T10:30:00+00:00",
        },
        {
            "flight_id": "EK565",
            "airline": "Emirates",
            "origin": "BLR",
            "destination": "DXB",
            "flight_date": "2026-08-13",
            "departure_time": "2026-08-13T10:30:00+00:00",
        },
    ]

    ranked = rank_flights(
        flights,
        requested_departure_date="2026-08-13",
    )

    assert len(ranked) == 1
    assert ranked[0]["flight_id"] == "EK565"
