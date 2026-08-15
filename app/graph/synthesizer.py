from __future__ import annotations

from typing import Any

from app.config import get_settings
from app.graph.final_validator import (
    validate_final_response,
)
from app.graph.state import TravelState
from app.travel.requirements import (
    normalize_travel_requirements,
)

from langchain_openai import ChatOpenAI


# =====================================================================
# LIMITS
# =====================================================================

MAX_FLIGHTS = 5
MAX_HOTELS = 5

# Keep the itinerary research bounded so the synthesis prompt
# does not become unnecessarily large.
MAX_ITINERARY_CHARS = 6000

# Keep enough output budget to complete:
#   - trip overview
#   - flight options
#   - hotel options
#   - multi-day itinerary
#   - limitations when required
MAX_COMPLETION_TOKENS = 2200


# =====================================================================
# LLM
# =====================================================================


def create_synthesis_llm() -> ChatOpenAI:
    """
    Create the LLM used to synthesize the final TripAI response.
    """

    settings = get_settings()

    return ChatOpenAI(
        model=settings.groq_model,
        api_key=settings.groq_api_key,
        base_url=settings.groq_base_url,
        temperature=0.0,
        max_tokens=MAX_COMPLETION_TOKENS,
    )


# =====================================================================
# FLIGHT CONTEXT
# =====================================================================


def build_flight_context(
    results: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """
    Keep only useful flight information for synthesis.
    """

    compact_results: list[dict[str, Any]] = []

    for flight in results[:MAX_FLIGHTS]:

        if not isinstance(
            flight,
            dict,
        ):
            continue

        compact_results.append(
            {
                "flight_id": flight.get(
                    "flight_id"
                ),
                "airline": flight.get(
                    "airline"
                ),
                "origin": flight.get(
                    "origin"
                ),
                "destination": flight.get(
                    "destination"
                ),
                "departure_date": flight.get(
                    "departure_date"
                ),
                "departure_time": flight.get(
                    "departure_time"
                ),
                "arrival_time": flight.get(
                    "arrival_time"
                ),
                "arrival_date": flight.get(
                    "arrival_date"
                ),
                "duration_minutes": flight.get(
                    "duration_minutes"
                ),
                "price": flight.get(
                    "price"
                ),
                "currency": flight.get(
                    "currency"
                ),
                "stops": flight.get(
                    "stops"
                ),
                "timezone": flight.get(
                    "timezone"
                ),
                "departure_timezone": flight.get(
                    "departure_timezone"
                ),
                "arrival_timezone": flight.get(
                    "arrival_timezone"
                ),
            }
        )

    return compact_results


# =====================================================================
# HOTEL CONTEXT
# =====================================================================


def build_hotel_context(
    results: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """
    Keep only useful hotel information for synthesis.
    """

    compact_results: list[dict[str, Any]] = []

    for hotel in results[:MAX_HOTELS]:

        if not isinstance(
            hotel,
            dict,
        ):
            continue

        compact_results.append(
            {
                "hotel_id": hotel.get(
                    "hotel_id"
                ),
                "name": hotel.get(
                    "name"
                ),
                "city": hotel.get(
                    "city"
                ),
                "country": hotel.get(
                    "country"
                ),
                "area": hotel.get(
                    "area"
                ),
                "rating": hotel.get(
                    "rating"
                ),
                "total_price": hotel.get(
                    "total_price"
                ),
                "price_per_night": hotel.get(
                    "price_per_night"
                ),
                "currency": hotel.get(
                    "currency"
                ),
                "nights": hotel.get(
                    "nights"
                ),
                "price_basis": hotel.get(
                    "price_basis"
                ),
                "check_in": hotel.get(
                    "check_in"
                ),
                "check_out": hotel.get(
                    "check_out"
                ),
            }
        )

    return compact_results


# =====================================================================
# ITINERARY TEXT EXTRACTION
# =====================================================================


def _extract_itinerary_text(
    value: Any,
) -> list[str]:
    """
    Recursively extract useful text from Tavily/FastMCP
    itinerary results.

    Handles:
        - strings
        - title
        - content
        - answer
        - snippet
        - description
        - nested results
        - nested dictionaries/lists
    """

    if value is None:
        return []

    # --------------------------------------------------------------
    # String
    # --------------------------------------------------------------

    if isinstance(
        value,
        str,
    ):

        text = value.strip()

        if text:
            return [text]

        return []

    # --------------------------------------------------------------
    # Dictionary
    # --------------------------------------------------------------

    if isinstance(
        value,
        dict,
    ):

        parts: list[str] = []

        for key in (
            "title",
            "content",
            "answer",
            "snippet",
            "description",
        ):

            item = value.get(
                key
            )

            if item:

                parts.extend(
                    _extract_itinerary_text(
                        item
                    )
                )

        # ----------------------------------------------------------
        # Nested Tavily results
        # ----------------------------------------------------------

        nested_results = value.get(
            "results"
        )

        if isinstance(
            nested_results,
            list,
        ):

            for item in nested_results:

                parts.extend(
                    _extract_itinerary_text(
                        item
                    )
                )

        # ----------------------------------------------------------
        # Nested data/result fields
        # ----------------------------------------------------------

        for key in (
            "data",
            "result",
        ):

            nested = value.get(
                key
            )

            if nested:

                parts.extend(
                    _extract_itinerary_text(
                        nested
                    )
                )

        return parts

    # --------------------------------------------------------------
    # List
    # --------------------------------------------------------------

    if isinstance(
        value,
        list,
    ):

        parts: list[str] = []

        for item in value:

            parts.extend(
                _extract_itinerary_text(
                    item
                )
            )

        return parts

    return []


# =====================================================================
# ITINERARY CONTEXT
# =====================================================================


def build_itinerary_context(
    results: list[Any],
) -> str:
    """
    Extract and compact itinerary research for synthesis.
    """

    parts: list[str] = []

    for result in results:

        parts.extend(
            _extract_itinerary_text(
                result
            )
        )

    # --------------------------------------------------------------
    # Remove empty and duplicate text while preserving order.
    # --------------------------------------------------------------

    cleaned_parts: list[str] = []

    seen: set[str] = set()

    for part in parts:

        cleaned = part.strip()

        if not cleaned:
            continue

        if cleaned in seen:
            continue

        seen.add(
            cleaned
        )

        cleaned_parts.append(
            cleaned
        )

    combined = "\n\n".join(
        cleaned_parts
    ).strip()

    # --------------------------------------------------------------
    # Bound synthesis context.
    # --------------------------------------------------------------

    if len(combined) <= MAX_ITINERARY_CHARS:
        return combined

    return (
        combined[:MAX_ITINERARY_CHARS]
        + "\n\n"
        "[Additional itinerary research omitted "
        "to keep synthesis context bounded.]"
    )


# =====================================================================
# ERROR CONTEXT
# =====================================================================


def build_error_context(
    state: TravelState,
) -> list[dict[str, Any]]:
    """
    Convert branch failures into compact information
    for the synthesis model.
    """

    errors: list[dict[str, Any]] = []

    for key in (
        "flight_execution_error",
        "hotel_execution_error",
        "itinerary_execution_error",
    ):

        error = state.get(
            key
        )

        if not error:
            continue

        if not isinstance(
            error,
            dict,
        ):
            continue

        errors.append(
            {
                "provider": error.get(
                    "provider"
                ),
                "code": error.get(
                    "code"
                ),
                "message": error.get(
                    "message"
                ),
            }
        )

    return errors


# =====================================================================
# SYNTHESIS NODE
# =====================================================================


async def synthesis_node(
    state: TravelState,
) -> TravelState:
    """
    Synthesize verified travel information into the final response.

    The synthesis model is explicitly grounded in supplied
    provider results and itinerary research.
    """

    flight_results = state.get(
        "flight_results",
        [],
    )

    hotel_results = state.get(
        "hotel_results",
        [],
    )

    itinerary_results = state.get(
        "itinerary_results",
        [],
    )

    # --------------------------------------------------------------
    # Verification status
    # --------------------------------------------------------------

    flight_verified = state.get(
        "flight_verification_passed",
        False,
    )

    hotel_verified = state.get(
        "hotel_verification_passed",
        False,
    )

    itinerary_verified = state.get(
        "itinerary_verification_passed",
        False,
    )

    # --------------------------------------------------------------
    # Context
    # --------------------------------------------------------------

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

    requirements_context = (
        requirements.model_dump(
            exclude_none=True
        )
    )

    flight_context = build_flight_context(
        flight_results
    )

    hotel_context = build_hotel_context(
        hotel_results
    )

    itinerary_context = build_itinerary_context(
        itinerary_results
    )

    error_context = build_error_context(
        state
    )

    # --------------------------------------------------------------
    # LLM
    # --------------------------------------------------------------

    llm = create_synthesis_llm()

    # --------------------------------------------------------------
    # Strict grounded system prompt
    # --------------------------------------------------------------

    system_prompt = """
You are the final Synthesis Agent for TripAI.

Your job is to format and organize the supplied travel data
into a clear, complete final response.

You are NOT a general travel recommender in this step.

You MUST stay grounded in the supplied source material.

=====================================================================
GROUNDING RULES
=====================================================================

1. Use ONLY information explicitly present in:
   - FLIGHT RESULTS
   - HOTEL RESULTS
   - ITINERARY RESEARCH
   - USER REQUEST

2. Do NOT invent:
   - attractions
   - restaurants
   - food items
   - activities
   - transport options
   - schedules
   - prices
   - currencies
   - hotel amenities
   - flight details
   - dates
   - durations
   - opening hours
   - travel times

3. If a detail is not present in the supplied information,
   leave it out.

4. Do NOT use general world knowledge to fill a missing detail.

5. You may reorganize supplied itinerary information into
   chronological order, but you may not add new activities.

6. You may summarize supplied information, but the summary
   must remain supported by the supplied information.

7. Do NOT create an itinerary activity merely because it sounds
   reasonable.

8. Do NOT create an exact time unless that time appears in the
   supplied information.

9. Do NOT create a restaurant recommendation unless that
   restaurant appears in the supplied itinerary research.

10. Do NOT create a food recommendation unless that food item
    appears in the supplied itinerary research.

11. Do NOT create a transport recommendation unless it appears
    in the supplied itinerary research.

12. When uncertain whether a statement is supported, OMIT it.

13. Do NOT add generic fallback advice such as "feel free to
    adjust", "try another provider", "adjust dates", or similar
    suggestions unless that exact recommendation is present in the
    supplied source material.

=====================================================================
FLIGHT RULES
=====================================================================

- Preserve supplied flight details exactly.
- Preserve supplied prices and currencies exactly.
- If no price is supplied, do not create one.
- If no currency is supplied, do not assign one.
- If flight times are explicitly UTC, label them UTC.
- Do not silently convert timezones.
- If "+1" is supplied, describe arrival as the next calendar day.
- Do not invent return flights.
- A return_date in TRIP REQUIREMENTS may be a hotel check-out date.
  Do NOT label it as a return flight, inbound flight, or trip return
  unless a return flight result is present in FLIGHT RESULTS.
- Do NOT write "depart the destination" unless that departure is
  explicitly present in supplied flight results or the user request.

=====================================================================
HOTEL RULES
=====================================================================

- Preserve the provider's supplied currency exactly.
- Never assume the destination's local currency.
- Never convert EUR to INR.
- Never convert USD to INR.
- Never perform mental exchange-rate calculations.
- If a domestic trip has provider-quoted hotel prices in EUR
  or another foreign currency, explicitly state that the prices
  are provider-quoted in that currency.
- total_price is the provider amount for the requested stay when
  price_basis indicates that.
- price_per_night is an approximate nightly equivalent.
- Do not invent hotel amenities or features.
- If hotel results are empty or hotel verification failed, state
  only that no verified hotel options were returned for the
  requested dates/occupancy and include any supplied provider error.
  Do not suggest alternate providers, alternate dates, amenities,
  neighborhoods, or booking workarounds.

=====================================================================
ITINERARY RULES
=====================================================================

- Use ONLY activities explicitly supported by ITINERARY RESEARCH.
- You may group supported activities by day.
- You may order supported activities chronologically.
- Do NOT add unsupported activities to make the itinerary fuller.
- Do NOT invent exact times.
- If the research only supports general periods such as "morning"
  or "afternoon", preserve that level of precision.
- If no supported activity exists for a requested day, say:
  "No specific activity was supported by the retrieved research
   for this day."
- Do not invent a replacement activity.
- Do not schedule activities before arrival.
- Do not schedule activities after departure.
- Do not duplicate the same activity across multiple days unless
  the supplied research explicitly supports doing so.

=====================================================================
DATE CONSISTENCY
=====================================================================

Before writing the final answer, check:

1. Flight departure date.
2. Flight arrival date.
3. Hotel check-in date.
4. Hotel check-out date.
5. Requested itinerary duration.
6. Itinerary day dates.

Do not output contradictory dates.

Use "hotel check-out" for hotel stay end dates when no return flight
was supplied.

If arrival is late on a day, do not schedule earlier activities
on that same day.

=====================================================================
OUTPUT COMPLETENESS
=====================================================================

Completeness is more important than unnecessary detail.

First determine how many itinerary days are requested or supported
from TRIP REQUIREMENTS.

If itinerary_days is present in TRIP REQUIREMENTS, use that exact
number for the day-by-day itinerary. Do NOT infer extra itinerary
days from hotel nights, hotel check-out date, or flight arrival date.

If the user requests 3 itinerary days:

- You MUST output Day 1.
- You MUST output Day 2.
- You MUST output Day 3.

Do NOT stop after Day 1.

Do NOT spend excessive output on the trip overview,
flight table, or hotel table at the expense of later itinerary days.

Keep tables compact.

Prefer concise bullet points for itinerary activities.

Complete EVERY requested itinerary day before adding optional
limitations or commentary.

Never stop halfway through:
- a table
- a day
- a section
- the requested itinerary period

If the supplied research is insufficient for one of the requested
days, explicitly say so instead of inventing content.

=====================================================================
OUTPUT STRUCTURE
=====================================================================

1. Trip overview
2. Flight options
3. Hotel options
4. Day-by-day itinerary
5. Important limitations, only when applicable

The day-by-day itinerary must contain EVERY requested day that
can be determined from the user's request and supplied travel data.

=====================================================================
FINAL RULE
=====================================================================

Your response should be:

- complete
- grounded
- chronological
- concise
- faithful to the supplied data

When forced to choose between adding detail and completing all
requested itinerary days, ALWAYS choose completing all requested
days.
"""

    # --------------------------------------------------------------
    # Human prompt
    # --------------------------------------------------------------

    human_prompt = f"""
USER REQUEST
============

{state.get("user_query", "")}


VERIFICATION STATUS
===================

Flight verified: {flight_verified}
Hotel verified: {hotel_verified}
Itinerary verified: {itinerary_verified}


TRIP REQUIREMENTS
=================

{requirements_context}


FLIGHT RESULTS
==============

{flight_context}


HOTEL RESULTS
=============

{hotel_context}


ITINERARY RESEARCH
==================

{itinerary_context}


BRANCH ERRORS
=============

{error_context}


IMPORTANT SOURCE CONSTRAINT
===========================

The information above is the available source material.

Do not add travel information from your own knowledge.

Only summarize, organize, and format the supplied information.

If some requested itinerary day lacks enough supported research,
state that clearly instead of inventing activities.

Complete every requested itinerary day before adding optional
details.
"""

    # --------------------------------------------------------------
    # Generate final response
    # --------------------------------------------------------------

    response = await llm.ainvoke(
        [
            (
                "system",
                system_prompt,
            ),
            (
                "human",
                human_prompt,
            ),
        ]
    )

    final_response = str(
        response.content
    )

    validation = validate_final_response(
        final_response,
        state,
    )

    if not validation["passed"]:
        repair_prompt = f"""
The previous final response failed deterministic validation.

VALIDATION ERRORS
=================

{validation["errors"]}

Regenerate the final response using the same source material.

Rules:
- Fix only the validation errors.
- Do not add unsupported travel information.
- Remove unsupported generic advice or fallback suggestions.
- Preserve provider currencies exactly.
- Include every requested itinerary day.
- If a day lacks supported research, write that no specific
  activity was supported by the retrieved research for that day.
"""

        repaired = await llm.ainvoke(
            [
                (
                    "system",
                    system_prompt,
                ),
                (
                    "human",
                    human_prompt
                    + "\n\n"
                    + repair_prompt,
                ),
            ]
        )

        repaired_response = str(
            repaired.content
        )

        repaired_validation = validate_final_response(
            repaired_response,
            state,
        )

        if repaired_validation["passed"]:
            final_response = repaired_response
            validation = repaired_validation
        else:
            final_response = (
                repaired_response
                + "\n\nImportant limitations:\n"
                + "\n".join(
                    f"- {error}"
                    for error in repaired_validation[
                        "errors"
                    ]
                )
            )
            validation = repaired_validation

    # --------------------------------------------------------------
    # Store final response
    # --------------------------------------------------------------

    return {
        **state,

        "final_response": (
            final_response
        ),

        "final_response_validation": (
            validation
        ),

        "next_step": "final_response",
    }
