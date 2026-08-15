from __future__ import annotations

import re
from typing import Any

from app.graph.state import TravelState


# ==================================================================
# HELPERS
# ==================================================================


def _extract_dates(
    user_query: str,
) -> tuple[str | None, str | None]:
    """
    Extract the first two YYYY-MM-DD dates from the
    user's request.
    """

    dates = re.findall(
        r"\b\d{4}-\d{2}-\d{2}\b",
        user_query,
    )

    if len(dates) >= 2:
        return dates[0], dates[1]

    if len(dates) == 1:
        return dates[0], None

    return None, None


def _extract_destination(
    user_query: str,
) -> str | None:
    """
    Extract a destination from common travel phrasing.

    This is intentionally conservative.
    """

    patterns = [
        r"\bhotels?\s+in\s+([A-Za-z][A-Za-z .'-]+?)"
        r"(?:\s+from\s+\d{4}-\d{2}-\d{2}|\s+for\s|\s*$)",

        r"\btravel\s+(?:to|towards)\s+([A-Za-z][A-Za-z .'-]+?)"
        r"(?:\s+from\s+\d{4}-\d{2}-\d{2}|\s+for\s|\s*$)",
    ]

    for pattern in patterns:

        match = re.search(
            pattern,
            user_query,
            flags=re.IGNORECASE,
        )

        if match:
            return match.group(
                1
            ).strip()

    return None


def _normalize_text(
    value: Any,
) -> str:
    """
    Normalize text for comparison.
    """

    if value is None:
        return ""

    return str(
        value
    ).strip().lower()


def _hotel_is_usable(
    hotel: dict[str, Any],
) -> bool:
    """
    Determine whether a hotel result contains
    enough information to be useful.
    """

    if not isinstance(
        hotel,
        dict,
    ):
        return False

    hotel_id = hotel.get(
        "hotel_id"
    )

    name = hotel.get(
        "name"
    )

    city = hotel.get(
        "city"
    )

    check_in = hotel.get(
        "check_in"
    )

    check_out = hotel.get(
        "check_out"
    )

    return bool(
        hotel_id
        and name
        and city
        and check_in
        and check_out
    )


# ==================================================================
# HOTEL VERIFIER
# ==================================================================


async def hotel_verifier_node(
    state: TravelState,
) -> TravelState:
    """
    Deterministically verify hotel search results.

    No LLM call is required.

    Checks:
        1. Results exist.
        2. At least one usable hotel exists.
        3. Destination matches when it can be extracted.
        4. Check-in matches when explicitly requested.
        5. Check-out matches when explicitly requested.
    """

    user_query = state.get(
        "user_query",
        "",
    )

    hotel_results = state.get(
        "hotel_results",
        [],
    )

    errors: list[str] = []

    # --------------------------------------------------------------
    # 1. Results must exist.
    # --------------------------------------------------------------

    if not hotel_results:

        errors.append(
            "No hotel results were returned."
        )

    # --------------------------------------------------------------
    # 2. Results must contain usable hotel records.
    # --------------------------------------------------------------

    usable_hotels = [
        hotel
        for hotel in hotel_results
        if _hotel_is_usable(hotel)
    ]

    if not usable_hotels:

        errors.append(
            "No usable hotel records were returned."
        )

    # --------------------------------------------------------------
    # 3. Requested destination.
    # --------------------------------------------------------------

    requested_destination = (
        _extract_destination(
            user_query
        )
    )

    if requested_destination:

        destination_matches = False

        requested_normalized = (
            _normalize_text(
                requested_destination
            )
        )

        for hotel in usable_hotels:

            hotel_city = _normalize_text(
                hotel.get("city")
            )

            if (
                requested_normalized
                in hotel_city
                or hotel_city
                in requested_normalized
            ):
                destination_matches = True
                break

        if not destination_matches:

            errors.append(
                "Hotel results do not match "
                f"the requested destination "
                f"'{requested_destination}'."
            )

    # --------------------------------------------------------------
    # 4. Requested dates.
    # --------------------------------------------------------------

    requested_check_in, requested_check_out = (
        _extract_dates(
            user_query
        )
    )

    if requested_check_in:

        date_matches = False

        for hotel in usable_hotels:

            if (
                hotel.get("check_in")
                == requested_check_in
            ):
                date_matches = True
                break

        if not date_matches:

            errors.append(
                "Hotel results do not contain "
                f"the requested check-in date "
                f"{requested_check_in}."
            )

    if requested_check_out:

        date_matches = False

        for hotel in usable_hotels:

            if (
                hotel.get("check_out")
                == requested_check_out
            ):
                date_matches = True
                break

        if not date_matches:

            errors.append(
                "Hotel results do not contain "
                f"the requested check-out date "
                f"{requested_check_out}."
            )

    # --------------------------------------------------------------
    # 5. Verification result.
    # --------------------------------------------------------------

    passed = not errors

    if passed:

        reason = (
            "Hotel search returned usable results "
            "matching the requested destination and "
            "stay dates."
        )

    else:

        reason = (
            "Hotel verification failed: "
            + " ".join(errors)
        )

    current_iteration = state.get(
        "hotel_iteration",
        0,
    )

    return {
        **state,

        "hotel_verification_passed": passed,

        "hotel_verification_errors": errors,

        "hotel_verification_reason": reason,

        "hotel_iteration": (
            current_iteration + 1
        ),

        "next_step": (
            "hotel_verified"
            if passed
            else "hotel_retry"
        ),
    }