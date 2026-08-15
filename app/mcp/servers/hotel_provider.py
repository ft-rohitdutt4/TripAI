from __future__ import annotations

import hashlib
import json
import time
from datetime import date
from typing import Any

import requests

from app.config import get_settings
from app.mcp.servers.hotel_destination_resolver import (
    resolve_hotelbeds_destination_code,
)


# ==================================================================
# HOTELBEDS AUTHENTICATION
# ==================================================================


def _hotelbeds_signature() -> str:
    """
    Generate the Hotelbeds X-Signature.

    Signature:
        SHA256(api_key + secret + unix_timestamp)
    """

    settings = get_settings()

    timestamp = str(
        int(time.time())
    )

    raw = (
        settings.hotelbeds_api_key
        + settings.hotelbeds_secret
        + timestamp
    )

    return hashlib.sha256(
        raw.encode()
    ).hexdigest()


# ==================================================================
# HOTELBEDS REQUEST
# ==================================================================


def _hotelbeds_request(
    payload: dict[str, Any],
) -> dict[str, Any]:
    """
    Call the Hotelbeds Hotel Booking API.
    """

    settings = get_settings()

    headers = {
        "Api-key": settings.hotelbeds_api_key,
        "X-Signature": _hotelbeds_signature(),
        "Accept": "application/json",
        "Content-Type": "application/json",
    }

    response = requests.post(
        (
            "https://api.test.hotelbeds.com/"
            "hotel-api/1.0/hotels"
        ),
        headers=headers,
        json=payload,
        timeout=30,
    )

    if response.status_code >= 400:
        try:
            error_body: Any = response.json()
        except ValueError:
            error_body = response.text[:1000]

        safe_context = {
            "stay": payload.get("stay"),
            "destination": payload.get("destination"),
            "occupancies": payload.get("occupancies"),
        }

        raise RuntimeError(
            "Hotelbeds availability request failed: "
            f"HTTP {response.status_code}. "
            f"Context: {json.dumps(safe_context, sort_keys=True)}. "
            f"Provider response: {error_body}"
        )

    data = response.json()

    if "error" in data:

        error = data["error"]

        raise RuntimeError(
            "Hotelbeds API error: "
            f"{error.get('code', 'unknown')} - "
            f"{error.get('message', 'unknown error')}"
        )

    return data


# ==================================================================
# DATE HELPERS
# ==================================================================


def _calculate_nights(
    check_in: str,
    check_out: str,
) -> int:
    """
    Calculate the number of hotel nights.
    """

    try:

        start = date.fromisoformat(
            check_in
        )

        end = date.fromisoformat(
            check_out
        )

    except ValueError as exc:

        raise ValueError(
            "check_in and check_out must use "
            "YYYY-MM-DD format."
        ) from exc

    nights = (
        end - start
    ).days

    if nights <= 0:

        raise ValueError(
            "check_out must be after check_in."
        )

    return nights


# ==================================================================
# NUMERIC HELPERS
# ==================================================================


def _to_float(
    value: Any,
) -> float | None:
    """
    Safely convert provider numeric values to float.
    """

    if value is None:
        return None

    try:
        return float(value)

    except (
        TypeError,
        ValueError,
    ):
        return None


# ==================================================================
# RATE NORMALIZATION
# ==================================================================


def _normalize_rate(
    rate: dict[str, Any],
    currency: str | None,
) -> dict[str, Any]:
    """
    Normalize one Hotelbeds rate.
    """

    net = _to_float(
        rate.get("net")
    )

    selling_rate = _to_float(
        rate.get("sellingRate")
    )

    rate_currency = (
        rate.get("currency")
        or rate.get("netCurrency")
        or currency
    )

    cancellation = rate.get(
        "cancellationPolicies"
    )

    if cancellation is None:

        cancellation = rate.get(
            "cancellation",
            [],
        )

    return {
        "rate_key": rate.get(
            "rateKey"
        ),

        "rate_type": rate.get(
            "rateType"
        ),

        "rate_class": rate.get(
            "rateClass"
        ),

        "board": (
            rate.get("boardName")
            or rate.get("boardCode")
        ),

        "room_name": rate.get(
            "name"
        ),

        "net": net,

        "selling_rate": selling_rate,

        "currency": rate_currency,

        "cancellation": cancellation or [],
    }


# ==================================================================
# HOTEL NORMALIZATION
# ==================================================================


def _normalize_hotel(
    hotel: dict[str, Any],
    check_in: str,
    check_out: str,
    nights: int,
    response_currency: str | None,
) -> dict[str, Any]:
    """
    Normalize one Hotelbeds hotel availability result.
    """

    hotel_currency = (
        hotel.get("currency")
        or response_currency
    )

    raw_rooms = hotel.get(
        "rooms",
        [],
    )

    normalized_rates: list[
        dict[str, Any]
    ] = []

    for room in raw_rooms:

        if not isinstance(
            room,
            dict,
        ):
            continue

        room_rates = room.get(
            "rates",
            [],
        )

        if not isinstance(
            room_rates,
            list,
        ):
            continue

        for raw_rate in room_rates:

            if not isinstance(
                raw_rate,
                dict,
            ):
                continue

            normalized_rates.append(
                _normalize_rate(
                    rate=raw_rate,
                    currency=hotel_currency,
                )
            )

    # --------------------------------------------------------------
    # Find rates with usable net values.
    # --------------------------------------------------------------

    valid_rates = [
        rate
        for rate in normalized_rates
        if isinstance(
            rate.get("net"),
            (int, float),
        )
    ]

    lowest_rate = min(
        valid_rates,
        key=lambda rate: rate["net"],
        default=None,
    )

    # --------------------------------------------------------------
    # Provider quoted amount for requested stay.
    # --------------------------------------------------------------

    total_price = (
        lowest_rate.get("net")
        if lowest_rate
        else None
    )

    currency = (
        lowest_rate.get("currency")
        if lowest_rate
        else hotel_currency
    )

    # --------------------------------------------------------------
    # Derived nightly price.
    # --------------------------------------------------------------

    price_per_night = None

    if isinstance(
        total_price,
        (int, float),
    ):

        price_per_night = (
            total_price / nights
        )

    # --------------------------------------------------------------
    # Hotel rating.
    # --------------------------------------------------------------

    rating = None

    raw_rating = hotel.get(
        "categoryName"
    )

    if isinstance(
        raw_rating,
        str,
    ):

        try:

            rating = int(
                raw_rating.split()[0]
            )

        except (
            ValueError,
            IndexError,
        ):
            rating = None

    if rating is None:

        category_code = hotel.get(
            "categoryCode"
        )

        if isinstance(
            category_code,
            str,
        ):

            digits = ""

            for char in category_code:

                if char.isdigit():
                    digits += char

                else:
                    break

            if digits:

                try:

                    rating = int(
                        digits
                    )

                except ValueError:
                    rating = None

    # --------------------------------------------------------------
    # City / area.
    # --------------------------------------------------------------

    city = (
        hotel.get("city")
        or hotel.get(
            "destinationName"
        )
    )

    area = (
        hotel.get("zoneName")
        or hotel.get(
            "destinationName"
        )
    )

    # --------------------------------------------------------------
    # Final normalized object.
    # --------------------------------------------------------------

    return {
        "hotel_id": hotel.get(
            "code"
        ),

        "name": hotel.get(
            "name"
        ),

        "city": city,

        "country": hotel.get(
            "countryCode"
        ),

        "area": area,

        "rating": rating,

        "total_price": total_price,

        "price_per_night": price_per_night,

        "currency": currency,

        "nights": nights,

        "price_basis": (
            "provider_net_for_requested_stay"
            if total_price is not None
            else None
        ),

        "check_in": check_in,

        "check_out": check_out,

        "amenities": [],

        "rates": normalized_rates[:10],

        "source": "hotelbeds",
    }


# ==================================================================
# SEARCH HOTELS
# ==================================================================


def search_hotels_hotelbeds(
    city: str,
    check_in: str,
    check_out: str,
    adults: int = 1,
    rooms: int = 1,
) -> list[dict[str, Any]]:
    """
    Search real hotel availability through Hotelbeds.

    Destination codes are resolved by the Hotelbeds destination
    resolver, which handles curated common cities and aliases.
    """

    destination_code = resolve_hotelbeds_destination_code(
        city
    )

    if destination_code is None:

        raise ValueError(
            "No Hotelbeds destination code could be "
            f"resolved for city: {city}"
        )

    if adults < 1:

        raise ValueError(
            "adults must be at least 1."
        )

    if rooms < 1:

        raise ValueError(
            "rooms must be at least 1."
        )

    nights = _calculate_nights(
        check_in=check_in,
        check_out=check_out,
    )

    # --------------------------------------------------------------
    # Hotelbeds availability request.
    # --------------------------------------------------------------

    payload = {
        "stay": {
            "checkIn": check_in,
            "checkOut": check_out,
        },

        "occupancies": [
            {
                "rooms": rooms,
                "adults": adults,
                "children": 0,
            }
        ],

        "destination": {
            "code": destination_code,
        },
    }

    data = _hotelbeds_request(
        payload
    )

    # --------------------------------------------------------------
    # Parse response.
    # --------------------------------------------------------------

    hotels_container = data.get(
        "hotels",
        {},
    )

    if not isinstance(
        hotels_container,
        dict,
    ):
        return []

    response_currency = (
        hotels_container.get(
            "currency"
        )
    )

    hotels = hotels_container.get(
        "hotels",
        [],
    )

    if not isinstance(
        hotels,
        list,
    ):
        return []

    normalized_results = []

    for hotel in hotels:

        if not isinstance(
            hotel,
            dict,
        ):
            continue

        normalized_results.append(
            _normalize_hotel(
                hotel=hotel,
                check_in=check_in,
                check_out=check_out,
                nights=nights,
                response_currency=(
                    response_currency
                ),
            )
        )

    # --------------------------------------------------------------
    # Sort by derived nightly price.
    # --------------------------------------------------------------

    normalized_results.sort(
        key=lambda hotel: (
            hotel["price_per_night"]
            is None,
            hotel["price_per_night"]
            if hotel["price_per_night"]
            is not None
            else float("inf"),
        )
    )

    return normalized_results
