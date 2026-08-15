from __future__ import annotations

import re
from typing import Any


def _flight_departure_date(
    flight: dict[str, Any],
) -> str | None:
    for field in (
        "flight_date",
        "departure_date",
    ):
        value = flight.get(field)

        if isinstance(
            value,
            str,
        ) and re.match(
            r"^\d{4}-\d{2}-\d{2}$",
            value,
        ):
            return value

    departure_time = flight.get(
        "departure_time"
    )

    if isinstance(
        departure_time,
        str,
    ):
        match = re.match(
            r"^(\d{4}-\d{2}-\d{2})",
            departure_time,
        )

        if match:
            return match.group(1)

    return None


def _dedupe_flights(
    flights: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    seen: set[tuple[Any, ...]] = set()
    unique: list[dict[str, Any]] = []

    for flight in flights:
        key = (
            flight.get("leg_id"),
            flight.get("flight_id")
            or flight.get("flight_number"),
            flight.get("airline"),
            flight.get("origin"),
            flight.get("destination"),
            flight.get("departure_time"),
        )

        if key in seen:
            continue

        seen.add(key)
        unique.append(flight)

    return unique


def rank_flights(
    flights: list[dict[str, Any]],
    requested_departure_date: str | None = None,
) -> list[dict[str, Any]]:
    """
    Deterministically rank flight provider results.

    Missing values sort last and provider fields are preserved.
    """

    leg_order = {
        "outbound": 0,
        "realtime": 0,
        "return": 1,
    }

    def key(
        flight: dict[str, Any],
    ):
        price = flight.get(
            "price"
        )
        stops = flight.get(
            "stops"
        )
        duration = flight.get(
            "duration_minutes"
        )

        return (
            leg_order.get(
                str(
                    flight.get(
                        "direction",
                        "",
                    )
                ),
                9,
            ),
            price is None,
            price
            if isinstance(
                price,
                (int, float),
            )
            else float("inf"),
            stops is None,
            stops
            if isinstance(
                stops,
                int,
            )
            else 99,
            duration is None,
            duration
            if isinstance(
                duration,
                int,
            )
            else 99999,
        )

    normalized = [
        flight
        for flight in flights
        if isinstance(
            flight,
            dict,
        )
    ]

    if requested_departure_date:
        normalized = [
            flight
            for flight in normalized
            if (
                _flight_departure_date(
                    flight
                )
                in (
                    None,
                    requested_departure_date,
                )
            )
        ]

    return sorted(
        _dedupe_flights(
            normalized
        ),
        key=key,
    )
