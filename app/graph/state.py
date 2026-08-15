from __future__ import annotations

from typing import Any, TypedDict


class TravelState(TypedDict, total=False):
    """
    Shared state for the TripAI multi-agent workflow.
    """

    # ==============================================================
    # USER INPUT
    # ==============================================================

    user_query: str

    # ==============================================================
    # PARSED TRAVEL REQUIREMENTS
    # ==============================================================

    destination: str
    origin: str

    departure_date: str
    return_date: str

    travelers: int

    trip_requirements: dict[str, Any]

    api_only: bool

    # ==============================================================
    # FLIGHT REQUIREMENTS / LEGS
    # ==============================================================

    flight_legs: list[dict[str, Any]]

    current_flight_leg: dict[str, Any]

    flight_leg_results: dict[
        str,
        list[dict[str, Any]],
    ]

    flight_leg_verification: dict[
        str,
        bool,
    ]

    flight_leg_verification_errors: dict[
        str,
        list[str],
    ]

    # ==============================================================
    # SUPERVISOR ROUTING
    # ==============================================================

    required_agents: list[str]

    routing_reason: str

    missing_information: list[str]

    # ==============================================================
    # FLIGHT
    # ==============================================================

    flight_results: list[dict[str, Any]]

    flight_tool_decision: dict[str, Any]

    flight_tool_decisions: list[dict[str, Any]]

    flight_tool_calls: list[dict[str, Any]]

    flight_verification_passed: bool

    flight_verification_errors: list[str]

    flight_verification_reason: str

    flight_iteration: int

    flight_execution_error: dict[str, Any] | None

    # ==============================================================
    # HOTEL
    # ==============================================================

    hotel_results: list[dict[str, Any]]

    hotel_tool_decision: dict[str, Any]

    hotel_tool_calls: list[dict[str, Any]]

    hotel_verification_passed: bool

    hotel_verification_errors: list[str]

    hotel_verification_reason: str

    hotel_iteration: int

    hotel_execution_error: dict[str, Any] | None

    # ==============================================================
    # ITINERARY
    # ==============================================================

    itinerary_results: list[dict[str, Any]]

    itinerary_tool_decision: dict[str, Any]

    itinerary_tool_decisions: list[dict[str, Any]]

    itinerary_research_plan: list[dict[str, Any]]

    itinerary_tool_calls: list[dict[str, Any]]

    itinerary_verification_passed: bool

    itinerary_verification_errors: list[str]

    itinerary_verification_reason: str

    itinerary_verification_categories: dict[str, bool]

    itinerary_verification_matched_categories: list[str]

    itinerary_verification_details: dict[str, Any]

    itinerary_iteration: int

    itinerary_execution_error: dict[str, Any] | None

    # ==============================================================
    # AGGREGATED RESULTS
    # ==============================================================

    tool_calls: list[dict[str, Any]]

    aggregated_results: dict[str, Any]

    branch_errors: list[dict[str, Any]]

    synthesis_reason: str

    # ==============================================================
    # GLOBAL VERIFICATION
    # ==============================================================

    verification_passed: bool

    verification_errors: list[str]

    verification_reason: str

    # ==============================================================
    # FINAL RESPONSE
    # ==============================================================

    final_response: str

    # ==============================================================
    # WORKFLOW CONTROL
    # ==============================================================

    current_agent: str

    next_step: str

    iteration: int

    max_iterations: int

    # ==============================================================
    # GENERAL ERRORS
    # ==============================================================

    errors: list[str]
