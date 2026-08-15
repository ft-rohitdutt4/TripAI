from __future__ import annotations

import re
from typing import Any

from app.graph.state import TravelState
from app.travel.requirements import (
    normalize_travel_requirements,
)


RESEARCH_CATEGORIES = {
    "major_attractions": [
        "attraction",
        "attractions",
        "landmark",
        "landmarks",
        "sightseeing",
        "tower",
        "towers",
        "aquarium",
        "fountain",
        "frame",
        "island",
        "viewpoint",
        "viewpoints",
        "must-see",
        "palace",
        "fort",
        "monument",
    ],
    "culture_history": [
        "culture",
        "cultural",
        "history",
        "historic",
        "heritage",
        "museum",
        "museums",
        "temple",
        "shrine",
        "church",
        "mosque",
        "tradition",
    ],
    "food": [
        "food",
        "cuisine",
        "restaurant",
        "restaurants",
        "dining",
        "market",
        "markets",
        "souk",
        "souks",
        "souq",
        "souqs",
        "bazaar",
        "bazaars",
        "street food",
        "cafe",
        "cafes",
        "eatery",
        "eateries",
        "tea",
    ],
    "neighborhoods": [
        "neighborhood",
        "neighborhoods",
        "district",
        "districts",
        "quarter",
        "area",
        "areas",
        "old town",
        "waterfront",
        "marina",
        "creek",
    ],
    "parks_markets_viewpoints": [
        "park",
        "parks",
        "garden",
        "gardens",
        "market",
        "markets",
        "mall",
        "malls",
        "souk",
        "souks",
        "souq",
        "souqs",
        "viewpoint",
        "viewpoints",
        "promenade",
        "beach",
    ],
    "activities": [
        "activity",
        "activities",
        "experience",
        "experiences",
        "tour",
        "tours",
        "cruise",
        "cruises",
        "safari",
        "walk",
        "walking",
        "shopping",
        "nightlife",
    ],
    "transport": [
        "transport",
        "transportation",
        "metro",
        "subway",
        "train",
        "rail",
        "bus",
        "station",
        "getting around",
    ],
}

INTEREST_VERIFICATION_CATEGORY_MAP = {
    "food": "food",
    "culture": "culture_history",
    "history": "culture_history",
    "museums": "culture_history",
    "museum": "culture_history",
    "art": "culture_history",
    "architecture": "culture_history",
    "temples": "culture_history",
    "attraction": "major_attractions",
    "attractions": "major_attractions",
    "landmark": "major_attractions",
    "landmarks": "major_attractions",
    "parks": "parks_markets_viewpoints",
    "markets": "food",
    "shopping": "activities",
    "nightlife": "activities",
    "beaches": "parks_markets_viewpoints",
    "nature": "parks_markets_viewpoints",
    "family": "activities",
}


def _required_interest_categories(
    interests: list[str],
) -> list[str]:
    required: list[str] = []

    for interest in interests:
        category = INTEREST_VERIFICATION_CATEGORY_MAP.get(
            interest
        )

        if category and category not in required:
            required.append(
                category
            )

    return required


def _extract_text(
    result: Any,
) -> str:
    if result is None:
        return ""

    if isinstance(
        result,
        str,
    ):
        return result

    if isinstance(
        result,
        list,
    ):
        return "\n".join(
            _extract_text(
                item
            )
            for item in result
        )

    if isinstance(
        result,
        dict,
    ):
        parts: list[str] = []

        for key in (
            "title",
            "content",
            "answer",
            "snippet",
            "description",
            "summary",
        ):
            value = result.get(
                key
            )

            if value:
                parts.append(
                    _extract_text(
                        value
                    )
                )

        for key in (
            "results",
            "result",
            "data",
            "items",
        ):
            value = result.get(
                key
            )

            if value:
                parts.append(
                    _extract_text(
                        value
                    )
                )

        return "\n".join(
            part
            for part in parts
            if part
        )

    for attribute in (
        "structured_content",
        "structuredContent",
        "data",
        "content",
    ):
        value = getattr(
            result,
            attribute,
            None,
        )

        if value:
            return _extract_text(
                value
            )

    return str(
        result
    )


def _normalize_text(
    text: str,
) -> str:
    return re.sub(
        r"\s+",
        " ",
        text.lower(),
    ).strip()


def _split_sentences(
    text: str,
) -> list[str]:
    return [
        sentence.strip()
        for sentence in re.split(
            r"(?<=[.!?])\s+|\n+",
            text,
        )
        if sentence.strip()
    ]


def _destination_evidence(
    destination: str | None,
    text: str,
) -> list[str]:
    if not destination:
        return []

    normalized_destination = _normalize_text(
        destination
    )
    destination_tokens = [
        token
        for token in re.findall(
            r"[a-z0-9]+",
            normalized_destination,
        )
        if len(token) >= 3
    ]

    evidence = []

    for sentence in _split_sentences(
        text
    ):
        normalized_sentence = _normalize_text(
            sentence
        )

        exact_match = (
            normalized_destination
            and normalized_destination
            in normalized_sentence
        )

        token_match = (
            destination_tokens
            and all(
                re.search(
                    rf"\b{re.escape(token)}\b",
                    normalized_sentence,
                )
                for token in destination_tokens
            )
        )

        if exact_match or token_match:
            evidence.append(
                sentence[:240]
            )

        if len(evidence) >= 5:
            break

    return evidence


def _matched_categories(
    normalized_text: str,
) -> dict[str, bool]:
    matches: dict[str, bool] = {}

    for category, keywords in (
        RESEARCH_CATEGORIES.items()
    ):
        matches[category] = any(
            re.search(
                rf"\b{re.escape(keyword)}s?\b",
                normalized_text,
            )
            for keyword in keywords
        )

    return matches


def _requested_day_count(
    state: TravelState,
) -> int | None:
    requirements = normalize_travel_requirements(
        user_query=state.get(
            "user_query",
            "",
        ),
        required_agents=[
            "itinerary",
        ],
        existing=state.get(
            "trip_requirements",
            {},
        ),
    )

    return (
        requirements.itinerary_days
        or requirements.duration_days
    )


def _explicit_day_count(
    text: str,
) -> int:
    day_numbers = [
        int(match)
        for match in re.findall(
            r"\bday\s+(\d{1,2})\b",
            text,
            flags=re.IGNORECASE,
        )
    ]

    return max(
        day_numbers,
        default=0,
    )


def _distinct_research_count(
    results: list[Any],
    combined_text: str,
) -> int:
    titles = set()

    for result in results:
        if isinstance(
            result,
            dict,
        ):
            title = result.get(
                "title"
            ) or result.get(
                "url"
            )

            if title:
                titles.add(
                    str(title).strip().lower()
                )

    named_phrases = set(
        re.findall(
            r"\b[A-Z][A-Za-z0-9'&.-]*(?:\s+[A-Z][A-Za-z0-9'&.-]*){0,4}",
            combined_text,
        )
    )

    return max(
        len(titles),
        len(named_phrases),
    )


def _supported_day_count(
    requested_days: int | None,
    matched_category_count: int,
    explicit_days: int,
    distinct_count: int,
) -> int:
    if explicit_days:
        return explicit_days

    if requested_days is None:
        return min(
            max(
                matched_category_count,
                distinct_count // 2,
            ),
            3,
        )

    estimated = max(
        matched_category_count,
        distinct_count // 2,
    )

    return min(
        requested_days,
        estimated,
    )


async def itinerary_verifier_node(
    state: TravelState,
) -> TravelState:
    """
    Verify destination relevance and day-level coverage.
    """

    results = state.get(
        "itinerary_results",
        [],
    )

    if not results:
        details = {
            "destination_relevant": False,
            "matched_destination_evidence": [],
            "matched_categories": [],
            "supported_day_count": 0,
            "requested_day_count": _requested_day_count(
                state
            ),
            "coverage_score": 0.0,
            "verification_passed": False,
            "verification_errors": [
                "No itinerary research results were returned."
            ],
        }

        return {
            **state,
            "itinerary_verification_passed": False,
            "itinerary_verification_errors": (
                details["verification_errors"]
            ),
            "itinerary_verification_reason": (
                "No destination research was available "
                "for itinerary generation."
            ),
            "itinerary_verification_details": details,
            "next_step": "itinerary_retry",
        }

    text_parts = [
        _extract_text(
            result
        )
        for result in results
    ]
    combined_text = "\n".join(
        part
        for part in text_parts
        if part.strip()
    ).strip()

    if not combined_text:
        details = {
            "destination_relevant": False,
            "matched_destination_evidence": [],
            "matched_categories": [],
            "supported_day_count": 0,
            "requested_day_count": _requested_day_count(
                state
            ),
            "coverage_score": 0.0,
            "verification_passed": False,
            "verification_errors": [
                "The itinerary research result is empty."
            ],
        }

        return {
            **state,
            "itinerary_verification_passed": False,
            "itinerary_verification_errors": (
                details["verification_errors"]
            ),
            "itinerary_verification_reason": (
                "The research tool returned no usable text."
            ),
            "itinerary_verification_details": details,
            "next_step": "itinerary_retry",
        }

    normalized_text = _normalize_text(
        combined_text
    )

    requirements = normalize_travel_requirements(
        user_query=state.get(
            "user_query",
            "",
        ),
        required_agents=[
            "itinerary",
        ],
        existing=state.get(
            "trip_requirements",
            {},
        ),
    )

    destination = (
        state.get(
            "destination"
        )
        or requirements.destination
    )

    destination_matches = _destination_evidence(
        destination,
        combined_text,
    )

    destination_relevant = (
        bool(destination_matches)
        if destination
        else True
    )

    category_matches = _matched_categories(
        normalized_text
    )

    matched_categories = [
        category
        for category, matched
        in category_matches.items()
        if matched
    ]

    requested_days = (
        requirements.itinerary_days
        or requirements.duration_days
        or _requested_day_count(
            state
        )
    )

    explicit_days = _explicit_day_count(
        combined_text
    )

    distinct_count = _distinct_research_count(
        results,
        combined_text,
    )

    supported_days = _supported_day_count(
        requested_days,
        len(
            matched_categories
        ),
        explicit_days,
        distinct_count,
    )

    if requested_days:
        coverage_score = min(
            supported_days / requested_days,
            1.0,
        )
    else:
        coverage_score = min(
            len(matched_categories) / 3,
            1.0,
        )

    errors: list[str] = []

    has_specific_short_research = (
        destination_relevant
        and requested_days
        and requested_days <= 2
        and supported_days >= requested_days
        and len(matched_categories) >= 3
        and distinct_count >= 5
    )

    if (
        len(normalized_text) < 300
        and not has_specific_short_research
    ):
        errors.append(
            "The itinerary research contains too little usable information."
        )

    if not destination_relevant:
        errors.append(
            "The research does not contain evidence for "
            f"the requested destination '{destination}'."
        )

    required_interest_categories = _required_interest_categories(
        requirements.interests
    )

    missing_interest_categories = [
        category
        for category in required_interest_categories
        if category not in matched_categories
    ]

    minimum_categories = (
        4
        if requested_days and requested_days >= 4
        else 3
    )

    if requested_days and requested_days >= 3:
        minimum_categories = max(
            minimum_categories,
            4,
        )

    minimum_categories = max(
        minimum_categories,
        len(required_interest_categories),
    )

    if len(matched_categories) < minimum_categories:
        errors.append(
            "The research covers too few distinct itinerary "
            f"categories. Required: {minimum_categories}."
        )

    if missing_interest_categories:
        errors.append(
            "The research is missing requested interest "
            "coverage for: "
            f"{', '.join(missing_interest_categories)}."
        )

    if (
        requested_days
        and supported_days < requested_days
    ):
        errors.append(
            "The research does not support all requested "
            f"itinerary days. Supported: {supported_days}; "
            f"requested: {requested_days}."
        )

    passed = not errors

    details = {
        "destination_relevant": destination_relevant,
        "matched_destination_evidence": destination_matches,
        "matched_categories": matched_categories,
        "required_interest_categories": (
            required_interest_categories
        ),
        "missing_interest_categories": (
            missing_interest_categories
        ),
        "supported_day_count": supported_days,
        "requested_day_count": requested_days,
        "coverage_score": round(
            coverage_score,
            2,
        ),
        "verification_passed": passed,
        "verification_errors": errors,
    }

    reason = (
        "The research is destination-relevant and has enough "
        "distinct coverage for the requested itinerary."
        if passed
        else "The itinerary research is insufficient or not "
        "relevant enough for grounded synthesis."
    )

    return {
        **state,
        "destination": destination,
        "trip_requirements": (
            requirements.model_dump(
                exclude_none=True
            )
        ),
        "itinerary_verification_passed": passed,
        "itinerary_verification_errors": errors,
        "itinerary_verification_reason": reason,
        "itinerary_verification_categories": category_matches,
        "itinerary_verification_matched_categories": (
            matched_categories
        ),
        "itinerary_verification_details": details,
        "next_step": (
            "itinerary_verified"
            if passed
            else "itinerary_retry"
        ),
    }
