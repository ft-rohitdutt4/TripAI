from __future__ import annotations

from typing import Any

from app.agents.itinerary.schemas import (
    ItineraryToolDecision,
)
from app.travel.requirements import (
    normalize_travel_requirements,
)


RESEARCH_CATEGORIES = (
    (
        "major_attractions",
        "major attractions, landmarks, viewpoints, and must-see sights",
    ),
    (
        "culture_history",
        "culture, history, heritage sites, temples, museums, and local traditions",
    ),
    (
        "food_neighborhoods",
        "local food areas, markets, dining districts, and walkable neighborhoods",
    ),
    (
        "activities_transport",
        "unique local activities, parks, indoor options, and practical local transportation",
    ),
    (
        "day_trips",
        "half-day or day-trip experiences near the destination when they are directly relevant",
    ),
)

CATEGORY_BY_KEY = {
    key: description
    for key, description in RESEARCH_CATEGORIES
}

DEFAULT_CATEGORY_ORDER = (
    "major_attractions",
    "culture_history",
    "food_neighborhoods",
    "activities_transport",
    "day_trips",
)

INTEREST_CATEGORY_MAP = {
    "food": "food_neighborhoods",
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
    "parks": "activities_transport",
    "markets": "food_neighborhoods",
    "shopping": "food_neighborhoods",
    "nightlife": "activities_transport",
    "beaches": "activities_transport",
    "nature": "activities_transport",
    "family": "activities_transport",
}


def _select_research_categories(
    duration_days: int | None,
    interests: list[str],
) -> list[str]:
    """
    Select itinerary research categories using the same coverage
    expectations as the verifier.
    """

    target_count = 3

    if duration_days and duration_days >= 3:
        target_count = 4

    if duration_days and duration_days >= 4:
        target_count = 5

    selected: list[str] = []

    def add_category(
        category: str,
    ) -> None:
        if (
            category in CATEGORY_BY_KEY
            and category not in selected
        ):
            selected.append(
                category
            )

    add_category(
        "major_attractions"
    )

    for interest in interests:
        category = INTEREST_CATEGORY_MAP.get(
            interest
        )

        if category:
            add_category(
                category
            )

    for category in DEFAULT_CATEGORY_ORDER:
        if len(selected) >= target_count:
            break

        add_category(
            category
        )

    return selected[: len(RESEARCH_CATEGORIES)]


def extract_destination(
    user_query: str,
) -> str | None:
    """
    Backward-compatible destination extractor.
    """

    return normalize_travel_requirements(
        user_query=user_query,
        required_agents=[
            "itinerary",
        ],
    ).destination


def extract_trip_dates(
    user_query: str,
) -> tuple[str | None, str | None]:
    requirements = normalize_travel_requirements(
        user_query=user_query,
        required_agents=[
            "itinerary",
        ],
    )

    return (
        requirements.departure_date,
        requirements.return_date,
    )


def calculate_trip_days(
    departure_date: str | None,
    return_date: str | None,
) -> int | None:
    if not departure_date or not return_date:
        return None

    requirements = normalize_travel_requirements(
        user_query=(
            f"Trip from {departure_date} to "
            f"{return_date}."
        ),
        required_agents=[
            "itinerary",
        ],
    )

    return requirements.duration_days


def _build_category_query(
    destination: str,
    duration_days: int | None,
    interests: list[str],
    category_key: str,
    category_description: str,
) -> str:
    duration_text = (
        f"The requested itinerary has {duration_days} day(s)."
        if duration_days
        else "The requested itinerary duration is unknown."
    )

    interest_text = (
        ", ".join(
            interests
        )
        if interests
        else "general sightseeing"
    )

    return (
        f"Research {destination} itinerary material for "
        f"{category_description}.\n\n"
        f"{duration_text}\n"
        f"User interests: {interest_text}.\n\n"
        "Return destination-specific facts only. Include enough "
        "distinct places or experiences to support day-by-day "
        "planning. Do not include flights, airlines, airports, "
        "hotel availability, hotel prices, or hotel recommendations. "
        "Do not invent schedules, prices, travel times, or opening "
        "hours. Prefer named attractions, neighborhoods, museums, "
        "markets, parks, food areas, and activities that are clearly "
        f"in or directly relevant to {destination}.\n\n"
        f"Research category: {category_key}."
    )


def build_itinerary_research_plan(
    user_query: str,
    state: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """
    Build focused Tavily searches for itinerary-only research.
    """

    state = state or {}

    requirements = normalize_travel_requirements(
        user_query=user_query,
        required_agents=[
            "itinerary",
        ],
        existing=state.get(
            "trip_requirements",
            {},
        ),
    )

    destination = (
        requirements.destination
        or "the requested destination"
    )

    duration_days = (
        requirements.itinerary_days
        or requirements.duration_days
    )

    selected_categories = _select_research_categories(
        duration_days=duration_days,
        interests=requirements.interests,
    )

    plan: list[dict[str, Any]] = []

    for category_key in selected_categories:
        description = CATEGORY_BY_KEY[
            category_key
        ]

        query = _build_category_query(
            destination=destination,
            duration_days=duration_days,
            interests=requirements.interests,
            category_key=category_key,
            category_description=description,
        )

        plan.append(
            {
                "category": category_key,
                "tool_name": "tavily_search",
                "arguments": {
                    "query": query,
                    "topic": "general",
                },
            }
        )

    return plan


def build_itinerary_research_query(
    user_query: str,
) -> str:
    """
    Backward-compatible single-query view of the research plan.
    """

    plan = build_itinerary_research_plan(
        user_query
    )

    if not plan:
        return user_query

    return str(
        plan[0]["arguments"]["query"]
    )


async def itinerary_agent_node(
    state: dict[str, Any],
) -> dict[str, Any]:
    """
    Build a destination-only Tavily research plan.
    """

    user_query = state.get(
        "user_query",
        "",
    )

    if not user_query:
        return {
            **state,
            "itinerary_tool_decision": None,
            "itinerary_tool_decisions": [],
            "itinerary_research_plan": [],
            "itinerary_tool_calls": [],
            "tool_calls": state.get(
                "tool_calls",
                [],
            ),
            "next_step": "itinerary_result",
        }

    requirements = normalize_travel_requirements(
        user_query=user_query,
        required_agents=[
            "itinerary",
        ],
        existing=state.get(
            "trip_requirements",
            {},
        ),
    )

    plan = build_itinerary_research_plan(
        user_query=user_query,
        state={
            **state,
            "trip_requirements": (
                requirements.model_dump(
                    exclude_none=True
                )
            ),
        },
    )

    decisions = []

    for item in plan:
        decision = ItineraryToolDecision(
            tool_name=item["tool_name"],
            arguments=item["arguments"],
            reasoning_summary=(
                "Use a focused Tavily search for "
                f"{item['category']} itinerary research. "
                "Flights and hotels remain excluded from "
                "the itinerary branch."
            ),
        ).model_dump()

        decision["category"] = item[
            "category"
        ]

        decisions.append(
            decision
        )

    tool_calls = [
        {
            "agent": "itinerary",
            "tool": decision["tool_name"],
            "category": plan[index]["category"],
            "arguments": decision["arguments"],
            "reasoning_summary": (
                decision["reasoning_summary"]
            ),
        }
        for index, decision in enumerate(
            decisions
        )
    ]

    return {
        **state,
        "destination": (
            state.get(
                "destination"
            )
            or requirements.destination
        ),
        "trip_requirements": (
            requirements.model_dump(
                exclude_none=True
            )
        ),
        "itinerary_tool_decision": (
            decisions[0]
            if decisions
            else None
        ),
        "itinerary_tool_decisions": decisions,
        "itinerary_research_plan": plan,
        "itinerary_tool_calls": [
            *state.get(
                "itinerary_tool_calls",
                [],
            ),
            *tool_calls,
        ],
        "tool_calls": [
            *state.get(
                "tool_calls",
                [],
            ),
            *tool_calls,
        ],
        "next_step": "itinerary_tool",
    }
