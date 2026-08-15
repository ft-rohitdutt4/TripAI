from __future__ import annotations

from app.agents.flight.schemas import (
    CompareFlightsArguments,
    FlightToolDecision,
    GetFlightDetailsArguments,
    GetRealtimeFlightsArguments,
    SearchFlightsArguments,
)


def validate_flight_tool_decision(
    decision: FlightToolDecision,
) -> None:
    """
    Validate compatibility between the selected
    Flight MCP tool and its arguments.
    """

    tool_name = decision.tool_name
    arguments = decision.arguments

    # ============================================================
    # search_flights
    # ============================================================

    if tool_name == "search_flights":

        if not isinstance(
            arguments,
            SearchFlightsArguments,
        ):
            raise ValueError(
                "search_flights requires "
                "SearchFlightsArguments."
            )

        if decision.leg_id not in (
            "outbound",
            "return",
        ):
            raise ValueError(
                "search_flights requires "
                "leg_id='outbound' or 'return'."
            )

        if decision.direction not in (
            "outbound",
            "return",
        ):
            raise ValueError(
                "search_flights requires "
                "direction='outbound' or 'return'."
            )

        return

    # ============================================================
    # get_realtime_flights
    # ============================================================

    if tool_name == "get_realtime_flights":

        if not isinstance(
            arguments,
            GetRealtimeFlightsArguments,
        ):
            raise ValueError(
                "get_realtime_flights requires "
                "GetRealtimeFlightsArguments."
            )

        if decision.leg_id != "realtime":
            raise ValueError(
                "get_realtime_flights requires "
                "leg_id='realtime'."
            )

        if decision.direction != "realtime":
            raise ValueError(
                "get_realtime_flights requires "
                "direction='realtime'."
            )

        has_filter = any(
            [
                arguments.departure_airport,
                arguments.arrival_airport,
                arguments.flight_number,
                arguments.flight_status,
                arguments.flight_date,
            ]
        )

        if not has_filter:
            raise ValueError(
                "get_realtime_flights requires "
                "at least one search filter."
            )

        return

    # ============================================================
    # get_flight_details
    # ============================================================

    if tool_name == "get_flight_details":

        if not isinstance(
            arguments,
            GetFlightDetailsArguments,
        ):
            raise ValueError(
                "get_flight_details requires "
                "GetFlightDetailsArguments."
            )

        return

    # ============================================================
    # compare_flights
    # ============================================================

    if tool_name == "compare_flights":

        if not isinstance(
            arguments,
            CompareFlightsArguments,
        ):
            raise ValueError(
                "compare_flights requires "
                "CompareFlightsArguments."
            )

        return

    raise ValueError(
        f"Unsupported flight tool: {tool_name}"
    )