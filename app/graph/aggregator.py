from __future__ import annotations

from typing import Any

from app.graph.state import TravelState


async def aggregate_results(
    state: TravelState,
) -> TravelState:
    """
    Combine verified results from the Flight,
    Hotel and Itinerary branches.

    This node does not call an MCP server.
    It only combines already verified results.
    """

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

    # ------------------------------------------------------------
    # Collect verified results
    # ------------------------------------------------------------

    aggregated: dict[str, Any] = {
        "flight": [],
        "hotel": [],
        "itinerary": [],
    }

    if flight_verified:
        aggregated["flight"] = state.get(
            "flight_results",
            [],
        )

    if hotel_verified:
        aggregated["hotel"] = state.get(
            "hotel_results",
            [],
        )

    if itinerary_verified:
        aggregated["itinerary"] = state.get(
            "itinerary_results",
            [],
        )

    # ------------------------------------------------------------
    # Overall verification
    # ------------------------------------------------------------

    all_verified = (
        flight_verified
        and hotel_verified
        and itinerary_verified
    )

    if all_verified:

        synthesis_reason = (
            "Flight, hotel and itinerary results "
            "were successfully verified and "
            "aggregated."
        )

    else:

        failed_agents = []

        if not flight_verified:
            failed_agents.append("flight")

        if not hotel_verified:
            failed_agents.append("hotel")

        if not itinerary_verified:
            failed_agents.append("itinerary")

        synthesis_reason = (
            "Aggregation completed with "
            "unverified results from: "
            + ", ".join(failed_agents)
        )

    return {
        **state,

        "aggregated_results": aggregated,

        "verification_passed": all_verified,

        "synthesis_reason": synthesis_reason,

        "next_step": "synthesis",
    }