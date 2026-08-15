from __future__ import annotations

import re
from datetime import date, timedelta
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class TravelRequirements(BaseModel):
    """
    Canonical travel requirements shared by all agents.
    """

    model_config = ConfigDict(
        extra="forbid"
    )

    origin: str | None = None
    destination: str | None = None

    origin_iata: str | None = None
    destination_iata: str | None = None

    departure_date: str | None = None
    return_date: str | None = None

    duration_days: int | None = None
    nights: int | None = None
    itinerary_days: int | None = None

    travelers: int | None = None
    rooms: int | None = None

    interests: list[str] = Field(
        default_factory=list
    )

    budget: str | None = None

    realtime_flights: bool = False
    needs_flights: bool = False
    needs_hotels: bool = False
    needs_itinerary: bool = False


MONTHS = {
    "jan": 1,
    "january": 1,
    "feb": 2,
    "february": 2,
    "mar": 3,
    "march": 3,
    "apr": 4,
    "april": 4,
    "may": 5,
    "jun": 6,
    "june": 6,
    "jul": 7,
    "july": 7,
    "aug": 8,
    "august": 8,
    "sep": 9,
    "sept": 9,
    "september": 9,
    "oct": 10,
    "october": 10,
    "nov": 11,
    "november": 11,
    "dec": 12,
    "december": 12,
}

NUMBER_WORDS = {
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,
    "six": 6,
    "seven": 7,
    "eight": 8,
    "nine": 9,
    "ten": 10,
    "week": 7,
}

INTEREST_KEYWORDS = (
    "food",
    "culture",
    "history",
    "attractions",
    "attraction",
    "landmarks",
    "landmark",
    "museums",
    "museum",
    "parks",
    "markets",
    "shopping",
    "nightlife",
    "beaches",
    "nature",
    "architecture",
    "temples",
    "art",
    "family",
)

BUDGET_KEYWORDS = (
    "budget",
    "cheap",
    "affordable",
    "mid-range",
    "mid range",
    "luxury",
    "premium",
)


def normalize_travel_requirements(
    user_query: str,
    required_agents: list[str] | None = None,
    existing: dict[str, Any] | None = None,
) -> TravelRequirements:
    """
    Build one canonical requirements object for the graph.

    The parser intentionally extracts only common, defensible
    details. Unknown values remain unset so downstream agents can
    fail clearly instead of inventing.
    """

    existing = existing or {}
    required_agents = required_agents or []

    query = user_query.strip()
    lowered = query.lower()

    origin, destination = _extract_route(
        query
    )

    if not origin:
        origin = _extract_origin(
            query
        )

    if not destination:
        destination = _extract_destination(
            query
        )

    departure_date, return_date = _extract_dates(
        query
    )

    if not departure_date and "today" in lowered:
        departure_date = date.today().isoformat()

    nights = _extract_duration(
        lowered,
        unit="night",
    )

    explicit_day_count = _extract_duration(
        lowered,
        unit="day",
    )

    itinerary_days = explicit_day_count

    duration_days = explicit_day_count

    if itinerary_days is None and "week" in lowered:
        itinerary_days = 7

    if duration_days is None and "week" in lowered:
        duration_days = 7

    if duration_days is None and nights is not None:
        duration_days = nights + 1

    if nights is None and duration_days is not None:
        nights = max(
            duration_days - 1,
            0,
        )

    if departure_date and not return_date and nights:
        try:
            return_date = (
                date.fromisoformat(
                    departure_date
                )
                + timedelta(
                    days=nights
                )
            ).isoformat()
        except ValueError:
            return_date = None

    if departure_date and return_date:
        calculated_days = _days_between(
            departure_date,
            return_date,
        )

        if calculated_days:
            duration_days = calculated_days
            nights = max(
                calculated_days - 1,
                0,
            )

    travelers = _extract_count(
        lowered,
        (
            "traveler",
            "travelers",
            "adult",
            "adults",
            "people",
            "person",
        ),
    )

    rooms = _extract_count(
        lowered,
        (
            "room",
            "rooms",
        ),
    )

    realtime = any(
        marker in lowered
        for marker in (
            "realtime",
            "real-time",
            "live flight",
            "current flight",
            "current flights",
            "right now",
            "operating now",
            "today's flight",
            "today flights",
        )
    )

    needs_flights = (
        "flight" in required_agents
        or "flights" in lowered
        or "airline" in lowered
        or realtime
    )

    needs_hotels = (
        "hotel" in required_agents
        or "hotel" in lowered
        or "hotels" in lowered
        or "stay" in lowered
        or "accommodation" in lowered
    )

    needs_itinerary = (
        "itinerary" in required_agents
        or "itinerary" in lowered
        or "plan" in lowered
        or "things to do" in lowered
        or "attractions" in lowered
        or "sightseeing" in lowered
    )

    values = {
        **existing,
        "origin": existing.get("origin") or origin,
        "destination": existing.get("destination") or destination,
        "departure_date": (
            existing.get("departure_date")
            or departure_date
        ),
        "return_date": (
            existing.get("return_date")
            or return_date
        ),
        "duration_days": (
            existing.get("duration_days")
            or duration_days
        ),
        "nights": existing.get("nights") or nights,
        "itinerary_days": (
            existing.get("itinerary_days")
            or itinerary_days
        ),
        "travelers": (
            existing.get("travelers")
            or travelers
        ),
        "rooms": existing.get("rooms") or rooms,
        "interests": (
            existing.get("interests")
            or _extract_interests(
                lowered
            )
        ),
        "budget": (
            existing.get("budget")
            or _extract_budget(
                lowered
            )
        ),
        "realtime_flights": bool(
            existing.get("realtime_flights")
            or realtime
        ),
        "needs_flights": bool(
            existing.get("needs_flights")
            or needs_flights
        ),
        "needs_hotels": bool(
            existing.get("needs_hotels")
            or needs_hotels
        ),
        "needs_itinerary": bool(
            existing.get("needs_itinerary")
            or needs_itinerary
        ),
    }

    values["origin_iata"] = _normalize_iata(
        existing.get("origin_iata")
        or existing.get("origin_code")
    )

    values["destination_iata"] = _normalize_iata(
        existing.get("destination_iata")
        or existing.get("destination_code")
    )

    return TravelRequirements(
        **values
    )


def _extract_route(
    query: str,
) -> tuple[str | None, str | None]:
    match = re.search(
        r"\bfrom\s+([A-Za-z][A-Za-z\s'.-]*?)\s+to\s+"
        r"([A-Za-z][A-Za-z\s'.-]*?)(?=\s+(?:from|on|for|with|"
        r"focused|leaving|departing|returning|between|in)\b|[,.!?]|$)",
        query,
        flags=re.IGNORECASE,
    )

    if not match:
        return None, None

    return (
        _clean_place(
            match.group(1)
        ),
        _clean_place(
            match.group(2)
        ),
    )


def _extract_destination(
    query: str,
) -> str | None:
    patterns = (
        r"\b\d+\s*-\s*day\s+([A-Za-z][A-Za-z\s'.-]*?)\s+itinerary\b",
        r"\b\d+\s+day\s+([A-Za-z][A-Za-z\s'.-]*?)\s+itinerary\b",
        r"\bhotels?\s+in\s+([A-Za-z][A-Za-z\s'.-]*?)"
        r"(?=\s+(?:from|on|for|with)\b|[,.!?]|$)",
        r"^\s*([A-Za-z][A-Za-z\s'.-]*?)\s+from\s+"
        r"(?:\d{4}-\d{2}-\d{2}|jan|january|feb|february|mar|"
        r"march|apr|april|may|jun|june|jul|july|aug|august|"
        r"sep|sept|september|oct|october|nov|november|dec|"
        r"december)\b",
        r"\bgoing\s+to\s+([A-Za-z][A-Za-z\s'.-]*?)"
        r"(?=\s+(?:next|from|on|for|with|focused|in)\b|[,.!?]|$)",
        r"\bplan(?:ning)?(?:\s+a)?(?:\s+\w+)?\s+(?:trip\s+)?"
        r"(?:to|in)\s+([A-Za-z][A-Za-z\s'.-]*?)"
        r"(?=\s+(?:next|from|on|for|with|focused)\b|[,.!?]|$)",
        r"\b(?:days?|nights?|week)\s+in\s+"
        r"([A-Za-z][A-Za-z\s'.-]*?)(?=\s+(?:focused|for|with)\b|[,.!?]|$)",
        r"\bitinerary\s+for\s+([A-Za-z][A-Za-z\s'.-]*?)"
        r"(?=\s+(?:from|on|for|with|focused)\b|[,.!?]|$)",
    )

    for pattern in patterns:
        match = re.search(
            pattern,
            query,
            flags=re.IGNORECASE,
        )

        if match:
            return _clean_place(
                match.group(1)
            )

    return None


def _extract_origin(
    query: str,
) -> str | None:
    patterns = (
        r"\bleave\s+([A-Za-z][A-Za-z\s'.-]*?)"
        r"(?=\s+(?:today|tomorrow|on|for|to)\b|[,.!?]|$)",
        r"\bleaving\s+([A-Za-z][A-Za-z\s'.-]*?)"
        r"(?=\s+(?:today|tomorrow|on|for|to)\b|[,.!?]|$)",
        r"\bdepart(?:ing)?\s+from\s+([A-Za-z][A-Za-z\s'.-]*?)"
        r"(?=\s+(?:today|tomorrow|on|for|to)\b|[,.!?]|$)",
    )

    for pattern in patterns:
        match = re.search(
            pattern,
            query,
            flags=re.IGNORECASE,
        )

        if match:
            return _clean_place(
                match.group(1)
            )

    return None


def _extract_dates(
    query: str,
) -> tuple[str | None, str | None]:
    iso_dates = re.findall(
        r"\b\d{4}-\d{2}-\d{2}\b",
        query,
    )

    if len(iso_dates) >= 2:
        return iso_dates[0], iso_dates[1]

    if len(iso_dates) == 1:
        return iso_dates[0], None

    month_matches = re.findall(
        r"\b("
        + "|".join(
            sorted(
                MONTHS,
                key=len,
                reverse=True,
            )
        )
        + r")\.?\s+(\d{1,2})(?:st|nd|rd|th)?\b",
        query,
        flags=re.IGNORECASE,
    )

    parsed = [
        _month_day_to_date(
            month,
            int(day),
        )
        for month, day in month_matches
    ]

    if len(parsed) >= 2:
        return parsed[0], parsed[1]

    if len(parsed) == 1:
        return parsed[0], None

    return None, None


def _month_day_to_date(
    month_name: str,
    day: int,
) -> str | None:
    month = MONTHS[
        month_name.lower().rstrip(".")
    ]

    today = date.today()
    year = today.year

    try:
        candidate = date(
            year,
            month,
            day,
        )
    except ValueError:
        return None

    if candidate < today:
        try:
            candidate = date(
                year + 1,
                month,
                day,
            )
        except ValueError:
            return None

    return candidate.isoformat()


def _extract_duration(
    lowered: str,
    unit: str,
) -> int | None:
    unit_pattern = (
        "days?"
        if unit == "day"
        else "nights?"
    )

    digit_match = re.search(
        rf"\b(\d+)[-\s]+{unit_pattern}\b",
        lowered,
    )

    if digit_match:
        return int(
            digit_match.group(1)
        )

    word_match = re.search(
        rf"\b({'|'.join(NUMBER_WORDS)})[-\s]+{unit_pattern}\b",
        lowered,
    )

    if word_match:
        return NUMBER_WORDS[
            word_match.group(1)
        ]

    if unit == "day" and re.search(
        r"\ba\s+week\b|\bone\s+week\b",
        lowered,
    ):
        return 7

    return None


def _extract_count(
    lowered: str,
    nouns: tuple[str, ...],
) -> int | None:
    noun_pattern = "|".join(
        re.escape(noun)
        for noun in nouns
    )

    digit_match = re.search(
        rf"\b(\d+)\s+(?:{noun_pattern})\b",
        lowered,
    )

    if digit_match:
        return int(
            digit_match.group(1)
        )

    word_match = re.search(
        rf"\b({'|'.join(NUMBER_WORDS)})\s+(?:{noun_pattern})\b",
        lowered,
    )

    if word_match:
        return NUMBER_WORDS[
            word_match.group(1)
        ]

    return None


def _extract_interests(
    lowered: str,
) -> list[str]:
    interests = []

    for keyword in INTEREST_KEYWORDS:
        if re.search(
            rf"\b{re.escape(keyword)}\b",
            lowered,
        ):
            canonical = (
                "museums"
                if keyword == "museum"
                else keyword
            )

            if canonical not in interests:
                interests.append(
                    canonical
                )

    return interests


def _extract_budget(
    lowered: str,
) -> str | None:
    for keyword in BUDGET_KEYWORDS:
        if keyword in lowered:
            return keyword

    return None


def _days_between(
    start_text: str,
    end_text: str,
) -> int | None:
    try:
        start = date.fromisoformat(
            start_text
        )
        end = date.fromisoformat(
            end_text
        )
    except ValueError:
        return None

    if end < start:
        return None

    return (
        end - start
    ).days + 1


def _clean_place(
    value: str,
) -> str:
    stop_words = (
        "next month",
        "today",
        "tomorrow",
    )

    cleaned = value.strip(" .,!?:;")

    for stop_word in stop_words:
        cleaned = re.sub(
            rf"\b{re.escape(stop_word)}\b",
            "",
            cleaned,
            flags=re.IGNORECASE,
        )

    cleaned = re.sub(
        r"\s+",
        " ",
        cleaned,
    ).strip()

    return cleaned.title()


def _normalize_iata(
    value: Any,
) -> str | None:
    if not value:
        return None

    text = str(value).strip().upper()

    if re.fullmatch(
        r"[A-Z]{3}",
        text,
    ):
        return text

    return None
