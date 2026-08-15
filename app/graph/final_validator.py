from __future__ import annotations

import re
from typing import Any

from app.graph.state import TravelState
from app.travel.requirements import (
    normalize_travel_requirements,
)


SECTION_KEYWORDS = {
    "flight": (
        "flight",
        "flights",
    ),
    "hotel": (
        "hotel",
        "hotels",
    ),
    "itinerary": (
        "itinerary",
        "day-by-day",
        "day by day",
    ),
}

UNSUPPORTED_ADVICE_PHRASES = (
    "feel free",
    "adjust within",
    "try a different provider",
    "adjust dates",
    "you may need to",
    "you will need to",
    "search separately",
    "explore alternative",
    "further refinement",
    "please review",
    "let us know",
)


def validate_final_response(
    response: str,
    state: TravelState,
) -> dict[str, Any]:
    """
    Deterministically validate the synthesized final answer.
    """

    errors: list[str] = []
    normalized = response.lower()

    for phrase in UNSUPPORTED_ADVICE_PHRASES:
        if phrase in normalized:
            errors.append(
                "Final response contains unsupported generic "
                f"advice: {phrase}."
            )

    has_return_flight = any(
        isinstance(
            flight,
            dict,
        )
        and str(
            flight.get(
                "direction",
                "",
            )
        ).lower()
        == "return"
        for flight in state.get(
            "flight_results",
            [],
        )
    )

    if (
        "flight" in state.get(
            "required_agents",
            [],
        )
        and not has_return_flight
        and (
            "return flight" in normalized
            or "inbound flight" in normalized
            or re.search(
                r"(?m)^\s*\*?\*?return\s*:",
                response,
                flags=re.IGNORECASE,
            )
        )
    ):
        errors.append(
            "Final response mentions a return/inbound flight "
            "without provider return-flight results."
        )

    requirements = normalize_travel_requirements(
        user_query=state.get(
            "user_query",
            "",
        ),
        required_agents=state.get(
            "required_agents",
            [],
        ),
        existing=state.get(
            "trip_requirements",
            {},
        ),
    )

    for agent, section_terms in (
        SECTION_KEYWORDS.items()
    ):
        if (
            agent in state.get(
                "required_agents",
                [],
            )
            and not any(
                term in normalized
                for term in section_terms
            )
        ):
            errors.append(
                f"Missing requested {agent} section."
            )

    requested_days = (
        requirements.itinerary_days
        or requirements.duration_days
    )

    if (
        requirements.needs_itinerary
        and requested_days
    ):
        for day in range(
            1,
            requested_days + 1,
        ):
            if not re.search(
                rf"\bday\s+{day}\b",
                normalized,
            ):
                errors.append(
                    f"Missing Day {day} in itinerary."
                )

    for hotel in state.get(
        "hotel_results",
        [],
    ):
        if not isinstance(
            hotel,
            dict,
        ):
            continue

        currency = hotel.get(
            "currency"
        )

        if currency and str(currency) not in response:
            errors.append(
                "Hotel provider currency is not preserved "
                f"in final response: {currency}."
            )

    if (
        requirements.departure_date
        and requirements.return_date
        and requirements.return_date
        < requirements.departure_date
    ):
        errors.append(
            "Return date is before departure date."
        )

    if (
        state.get(
            "hotel_results"
        )
        and requirements.departure_date
        and requirements.return_date
    ):
        for hotel in state.get(
            "hotel_results",
            [],
        ):
            if not isinstance(
                hotel,
                dict,
            ):
                continue

            if (
                hotel.get("check_in")
                and hotel.get("check_in")
                != requirements.departure_date
            ):
                errors.append(
                    "Hotel check-in does not match "
                    "the requested departure date."
                )

            if (
                hotel.get("check_out")
                and hotel.get("check_out")
                != requirements.return_date
            ):
                errors.append(
                    "Hotel check-out does not match "
                    "the requested return date."
                )

    return {
        "passed": not errors,
        "errors": errors,
    }
