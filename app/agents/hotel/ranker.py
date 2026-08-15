from __future__ import annotations

from typing import Any


def rank_hotels(
    hotels: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """
    Deterministically rank hotel provider results.

    Prefer lower provider price, then higher rating. Currency and
    all provider-supplied fields are preserved exactly.
    """

    def numeric(
        value: Any,
        missing: float,
    ) -> float:
        if isinstance(
            value,
            (int, float),
        ):
            return float(
                value
            )

        try:
            return float(
                value
            )
        except (
            TypeError,
            ValueError,
        ):
            return missing

    def key(
        hotel: dict[str, Any],
    ):
        price = numeric(
            hotel.get(
                "price_per_night",
                hotel.get(
                    "total_price"
                ),
            ),
            float("inf"),
        )
        rating = numeric(
            hotel.get(
                "rating"
            ),
            -1,
        )

        area_missing = not bool(
            hotel.get(
                "area"
            )
        )

        return (
            price,
            area_missing,
            -rating,
            str(
                hotel.get(
                    "name",
                    "",
                )
            ).lower(),
        )

    return sorted(
        [
            hotel
            for hotel in hotels
            if isinstance(
                hotel,
                dict,
            )
        ],
        key=key,
    )
