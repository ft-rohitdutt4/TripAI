from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.api.schemas.trip import (
    TripRequest,
    TripResponse,
)

from app.graph.graph import build_graph


router = APIRouter(
    prefix="/api/v1",
    tags=["trips"],
)


# ------------------------------------------------------------------
# Graph
# ------------------------------------------------------------------

graph = build_graph()


# ------------------------------------------------------------------
# POST /api/v1/trips
# ------------------------------------------------------------------


@router.post(
    "/trips",
    response_model=TripResponse,
)
async def create_trip(
    request: TripRequest,
) -> TripResponse:
    """
    Execute the TripAI planning graph.

    FastAPI only handles:
        - request validation
        - graph invocation
        - response formatting

    All travel-planning logic remains inside LangGraph.
    """

    initial_state = {
        "user_query": request.query,

        "tool_calls": [],

        "flight_results": [],

        "hotel_results": [],

        "itinerary_results": [],

        "errors": [],

        "max_iterations": 3,

        "flight_iteration": 0,

        "hotel_iteration": 0,

        "itinerary_iteration": 0,
    }

    try:

        result = await graph.ainvoke(
            initial_state
        )

    except Exception as exc:

        raise HTTPException(
            status_code=500,
            detail=(
                "TripAI workflow failed."
            ),
        ) from exc

    return TripResponse(
        final_response=(
            result.get(
                "final_response",
                "",
            )
        ),
        required_agents=(
            result.get(
                "required_agents",
                [],
            )
        ),
        flight_verification_passed=(
            result.get(
                "flight_verification_passed",
                False,
            )
        ),
        hotel_verification_passed=(
            result.get(
                "hotel_verification_passed",
                False,
            )
        ),
        itinerary_verification_passed=(
            result.get(
                "itinerary_verification_passed",
                False,
            )
        ),
    )