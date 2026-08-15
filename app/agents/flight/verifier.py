from __future__ import annotations

import re
from typing import Any

from app.graph.state import TravelState
from app.travel.requirements import normalize_travel_requirements


# ==================================================================
# HELPERS
# ==================================================================


def _normalize_error_list(
    error: Any,
) -> list[str]:
    """
    Convert execution errors into readable strings.
    """

    if not error:
        return []

    if isinstance(
        error,
        str,
    ):
        return [error]

    if isinstance(
        error,
        dict,
    ):
        return [
            str(
                error.get(
                    "message",
                    error,
                )
            )
        ]

    if isinstance(
        error,
        list,
    ):

        messages = []

        for item in error:

            if isinstance(
                item,
                dict,
            ):
                messages.append(
                    str(
                        item.get(
                            "message",
                            item,
                        )
                    )
                )
            else:
                messages.append(
                    str(item)
                )

        return messages

    return [
        str(error)
    ]


def _is_realtime_decision(
    state: TravelState,
) -> bool:
    """
    Determine whether the Flight Agent selected
    the realtime Aviationstack operation.
    """

    decisions = state.get(
        "flight_tool_decisions",
        [],
    )

    for decision in decisions:

        if not isinstance(
            decision,
            dict,
        ):
            continue

        if (
            decision.get("tool_name")
            == "get_realtime_flights"
        ):
            return True

        if (
            decision.get("tool")
            == "get_realtime_flights"
        ):
            return True

    decision = state.get(
        "flight_tool_decision"
    )

    if isinstance(
        decision,
        dict,
    ):

        if (
            decision.get("tool_name")
            == "get_realtime_flights"
        ):
            return True

        if (
            decision.get("tool")
            == "get_realtime_flights"
        ):
            return True

    return False


def _get_realtime_filters(
    state: TravelState,
) -> dict[str, Any]:
    """
    Get the arguments supplied to the realtime tool.
    """

    decisions = state.get(
        "flight_tool_decisions",
        [],
    )

    for decision in decisions:

        if not isinstance(
            decision,
            dict,
        ):
            continue

        if (
            decision.get("tool_name")
            == "get_realtime_flights"
        ):

            return decision.get(
                "arguments",
                {},
            )

    decision = state.get(
        "flight_tool_decision"
    )

    if isinstance(
        decision,
        dict,
    ):

        if (
            decision.get("tool_name")
            == "get_realtime_flights"
        ):

            return decision.get(
                "arguments",
                {},
            )

    return {}


def _get_requested_departure_date(
    state: TravelState,
    filters: dict[str, Any],
) -> str | None:
    """
    Resolve the requested departure date from canonical trip
    requirements first, then realtime tool filters.
    """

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

    if requirements.departure_date:
        return requirements.departure_date

    flight_date = filters.get(
        "flight_date"
    )

    if isinstance(
        flight_date,
        str,
    ) and re.match(
        r"^\d{4}-\d{2}-\d{2}$",
        flight_date,
    ):
        return flight_date

    requested_dates = re.findall(
        r"\b\d{4}-\d{2}-\d{2}\b",
        state.get(
            "user_query",
            "",
        ),
    )

    return (
        requested_dates[0]
        if requested_dates
        else None
    )


def _get_provider_departure_date(
    result: dict[str, Any],
) -> str | None:
    """
    Extract the provider's departure date from normalized
    Aviationstack fields.
    """

    for field in (
        "flight_date",
        "departure_date",
    ):
        value = result.get(field)

        if isinstance(
            value,
            str,
        ) and re.match(
            r"^\d{4}-\d{2}-\d{2}$",
            value,
        ):
            return value

    departure_time = result.get(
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


# ==================================================================
# REALTIME VERIFICATION
# ==================================================================


def _verify_realtime_results(
    state: TravelState,
) -> tuple[
    bool,
    list[str],
    str,
]:
    """
    Verify live Aviationstack results.

    Requirements:

        1. Results exist.
        2. Results are valid dictionaries.
        3. Requested departure airport matches,
           when supplied.
        4. Requested arrival airport matches,
           when supplied.
    """

    results = state.get(
        "flight_results",
        [],
    )

    if not results:

        return (
            False,
            [
                "No realtime flight results were returned."
            ],
            (
                "The realtime flight search executed "
                "but returned no usable flight results."
            ),
        )

    filters = _get_realtime_filters(
        state
    )

    departure_airport = filters.get(
        "departure_airport"
    )

    arrival_airport = filters.get(
        "arrival_airport"
    )

    requested_departure_date = _get_requested_departure_date(
        state,
        filters,
    )

    valid_results = [
        result
        for result in results
        if isinstance(
            result,
            dict,
        )
    ]

    if not valid_results:

        return (
            False,
            [
                "Realtime results did not contain "
                "usable flight records."
            ],
            (
                "The realtime provider returned data, "
                "but no usable flight records were available."
            ),
        )

    matching_results = valid_results

    # --------------------------------------------------------------
    # Departure airport validation
    # --------------------------------------------------------------

    if departure_airport:

        expected_origin = str(
            departure_airport
        ).upper()

        matching_origin = [
            result
            for result in matching_results
            if str(
                result.get(
                    "origin",
                    "",
                )
            ).upper()
            == expected_origin
        ]

        if not matching_origin:

            return (
                False,
                [
                    (
                        "Realtime results did not contain "
                        f"the requested departure airport "
                        f"{expected_origin}."
                    )
                ],
                (
                    "Realtime flight results were returned, "
                    "but none matched the requested departure "
                    "airport."
                ),
            )

        matching_results = matching_origin

    # --------------------------------------------------------------
    # Arrival airport validation
    # --------------------------------------------------------------

    if arrival_airport:

        expected_destination = str(
            arrival_airport
        ).upper()

        matching_destination = [
            result
            for result in matching_results
            if str(
                result.get(
                    "destination",
                    "",
                )
            ).upper()
            == expected_destination
        ]

        if not matching_destination:

            return (
                False,
                [
                    (
                        "Realtime results did not contain "
                        f"the requested arrival airport "
                        f"{expected_destination}."
                    )
                ],
                (
                    "Realtime flight results were returned, "
                    "but none matched the requested arrival "
                    "airport."
                ),
            )

        matching_results = matching_destination

    # --------------------------------------------------------------
    # Departure date validation
    # --------------------------------------------------------------

    if requested_departure_date:
        dated_results = [
            result
            for result in matching_results
            if _get_provider_departure_date(
                result
            )
        ]

        if dated_results:
            matching_date = [
                result
                for result in dated_results
                if _get_provider_departure_date(
                    result
                )
                == requested_departure_date
            ]

            if not matching_date:
                provider_dates = sorted(
                    {
                        _get_provider_departure_date(
                            result
                        )
                        for result in dated_results
                        if _get_provider_departure_date(
                            result
                        )
                    }
                )

                return (
                    False,
                    [
                        (
                            "Realtime results did not contain "
                            "the requested departure date "
                            f"{requested_departure_date}; "
                            "provider returned "
                            f"{', '.join(provider_dates)}."
                        )
                    ],
                    (
                        "Realtime flight results matched the "
                        "requested route, but not the requested "
                        "departure date."
                    ),
                )

            matching_results = matching_date

    return (
        True,
        [],
        (
            "Realtime flight results were successfully "
            "retrieved and match the requested route"
            + (
                " and departure date."
                if requested_departure_date
                else "."
            )
        ),
    )


# ==================================================================
# FUTURE-TRIP VERIFICATION
# ==================================================================


def _verify_future_results(
    state: TravelState,
) -> tuple[
    bool,
    list[str],
    str,
    dict[str, bool],
]:
    """
    Verify normal future-trip flight legs.
    """

    flight_legs = state.get(
        "flight_legs",
        [],
    )

    flight_leg_results = state.get(
        "flight_leg_results",
        {},
    )

    if not flight_legs:
        flat_results = [
            result
            for result in state.get(
                "flight_results",
                [],
            )
            if isinstance(
                result,
                dict,
            )
        ]

        if flat_results:
            return _verify_flat_future_results(
                state,
                flat_results,
            )

        return (
            False,
            [
                "No future flight legs were created."
            ],
            (
                "The future flight request could not "
                "be represented as flight legs."
            ),
            {},
        )

    errors: list[str] = []

    verification_by_leg: dict[
        str,
        bool,
    ] = {}

    for leg in flight_legs:

        leg_id = leg.get(
            "leg_id"
        )

        origin = str(
            leg.get(
                "origin",
                "",
            )
        ).upper()

        destination = str(
            leg.get(
                "destination",
                "",
            )
        ).upper()

        travel_date = leg.get(
            "travel_date"
        )

        results = flight_leg_results.get(
            leg_id,
            [],
        )

        valid_results = [
            result
            for result in results
            if isinstance(
                result,
                dict,
            )
        ]

        passed = bool(
            valid_results
        )

        # ----------------------------------------------------------
        # Origin validation
        # ----------------------------------------------------------

        if passed and origin:

            passed = any(
                str(
                    result.get(
                        "origin",
                        "",
                    )
                ).upper()
                == origin
                for result in valid_results
            )

        # ----------------------------------------------------------
        # Destination validation
        # ----------------------------------------------------------

        if passed and destination:

            passed = any(
                str(
                    result.get(
                        "destination",
                        "",
                    )
                ).upper()
                == destination
                for result in valid_results
            )

        # ----------------------------------------------------------
        # Date validation
        # ----------------------------------------------------------

        if passed and travel_date:

            passed = any(
                result.get(
                    "departure_date"
                )
                == travel_date
                for result in valid_results
            )

        verification_by_leg[
            leg_id
        ] = passed

        if not passed:

            errors.append(
                (
                    f"No valid flight results matched "
                    f"the {leg_id} leg "
                    f"({origin} → {destination} "
                    f"on {travel_date})."
                )
            )

    if errors:

        return (
            False,
            errors,
            (
                "One or more future flight legs "
                "failed verification."
            ),
            verification_by_leg,
        )

    return (
        True,
        [],
        (
            "All requested future flight legs "
            "returned valid matching results."
        ),
        verification_by_leg,
    )


def _verify_flat_future_results(
    state: TravelState,
    results: list[dict[str, Any]],
) -> tuple[
    bool,
    list[str],
    str,
    dict[str, bool],
]:
    """
    Backward-compatible verification for callers that pass
    flat flight_results without leg metadata.
    """

    requested_dates = re.findall(
        r"\b\d{4}-\d{2}-\d{2}\b",
        state.get(
            "user_query",
            "",
        ),
    )
    requested_date = (
        requested_dates[0]
        if requested_dates
        else None
    )

    required_fields = (
        "flight_id",
        "origin",
        "destination",
        "departure_time",
        "arrival_time",
        "price",
        "currency",
    )

    valid_results = []
    errors: list[str] = []

    for result in results:
        missing = [
            field
            for field in required_fields
            if not result.get(field)
            and result.get(field) != 0
        ]

        if missing:
            errors.append(
                "Flight result is missing required "
                f"fields: {missing}."
            )
            continue

        if (
            requested_date
            and result.get(
                "departure_date"
            )
            != requested_date
        ):
            errors.append(
                "Flight departure date does not match "
                "the requested date."
            )
            continue

        valid_results.append(
            result
        )

    if valid_results:
        return (
            True,
            [],
            (
                "Flat future flight results contain at "
                "least one valid matching option."
            ),
            {
                "flat": True
            },
        )

    return (
        False,
        errors
        or [
            "No valid flat future flight results were returned."
        ],
        "Flat future flight results failed verification.",
        {
            "flat": False
        },
    )


# ==================================================================
# VERIFIER NODE
# ==================================================================


async def flight_verifier_node(
    state: TravelState,
) -> TravelState:
    """
    Verify Flight Agent results.

    Supports:

        1. Future search_flights
        2. Realtime get_realtime_flights
        3. Provider execution failures

    Realtime requests do not require outbound/return
    flight legs.
    """

    execution_errors = _normalize_error_list(
        state.get(
            "flight_execution_error"
        )
    )

    # ==============================================================
    # PROVIDER / TOOL EXECUTION FAILURE
    # ==============================================================

    if execution_errors:

        realtime = _is_realtime_decision(
            state
        )

        if realtime:

            return {
                **state,

                "flight_verification_passed": False,

                "flight_verification_errors": (
                    execution_errors
                ),

                "flight_verification_reason": (
                    "The realtime flight provider "
                    "failed before verification."
                ),

                "flight_leg_verification": {
                    "realtime": False,
                },

                "flight_leg_verification_errors": {
                    "realtime": (
                        execution_errors
                    )
                },

                "flight_iteration": (
                    state.get(
                        "flight_iteration",
                        0,
                    )
                    + 1
                ),

                "next_step": "flight_retry",
            }

        return {
            **state,

            "flight_verification_passed": False,

            "flight_verification_errors": (
                execution_errors
            ),

            "flight_verification_reason": (
                "The flight provider failed before "
                "verification."
            ),

            "flight_leg_verification": {
                leg.get(
                    "leg_id",
                    "unknown",
                ): False
                for leg in state.get(
                    "flight_legs",
                    [],
                )
            },

            "flight_leg_verification_errors": {
                leg.get(
                    "leg_id",
                    "unknown",
                ): execution_errors
                for leg in state.get(
                    "flight_legs",
                    [],
                )
            },

            "flight_iteration": (
                state.get(
                    "flight_iteration",
                    0,
                )
                + 1
            ),

            "next_step": "flight_retry",
        }

    # ==============================================================
    # REALTIME MODE
    # ==============================================================

    if _is_realtime_decision(
        state
    ):

        (
            passed,
            errors,
            reason,
        ) = _verify_realtime_results(
            state
        )

        return {
            **state,

            "flight_verification_passed": (
                passed
            ),

            "flight_verification_errors": (
                errors
            ),

            "flight_verification_reason": (
                reason
            ),

            "flight_leg_verification": {
                "realtime": passed
            },

            "flight_leg_verification_errors": (
                {
                    "realtime": errors
                }
                if errors
                else {}
            ),

            "flight_iteration": (
                state.get(
                    "flight_iteration",
                    0,
                )
                + 1
            ),

            "next_step": (
                "flight_verified"
                if passed
                else "flight_retry"
            ),
        }

    # ==============================================================
    # FUTURE-TRIP MODE
    # ==============================================================

    (
        passed,
        errors,
        reason,
        verification_by_leg,
    ) = _verify_future_results(
        state
    )

    return {
        **state,

        "flight_verification_passed": (
            passed
        ),

        "flight_verification_errors": (
            errors
        ),

        "flight_verification_reason": (
            reason
        ),

        "flight_leg_verification": (
            verification_by_leg
        ),

        "flight_leg_verification_errors": (
            {
                leg_id: errors
                for leg_id, verified
                in verification_by_leg.items()
                if not verified
            }
            if errors
            else {}
        ),

        "flight_iteration": (
            state.get(
                "flight_iteration",
                0,
            )
            + 1
        ),

        "next_step": (
            "flight_verified"
            if passed
            else "flight_retry"
        ),
    }
