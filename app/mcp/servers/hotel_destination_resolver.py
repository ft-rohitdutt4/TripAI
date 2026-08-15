from __future__ import annotations

from functools import lru_cache

from app.config import get_settings


HOTELBEDS_DESTINATION_CODES = {
    "bangalore": "BLR",
    "bengaluru": "BLR",
    "blr": "BLR",
    "bangkok": "BKK",
    "bkk": "BKK",
    "delhi": "DEL",
    "new delhi": "DEL",
    "del": "DEL",
    "dubai": "DXB",
    "dxb": "DXB",
    "goa": "GOI",
    "goi": "GOI",
    "london": "LON",
    "lon": "LON",
    "mumbai": "BOM",
    "bombay": "BOM",
    "bom": "BOM",
    "new york": "NYC",
    "new york city": "NYC",
    "nyc": "NYC",
    "paris": "PAR",
    "par": "PAR",
    "singapore": "SIN",
    "sin": "SIN",
    "tokyo": "NRT",
    "nrt": "NRT",
}


def _normalize_destination(
    destination: str,
) -> str:
    return " ".join(
        destination.strip().lower().split()
    )


def _destination_code_overrides() -> dict[str, str]:
    try:
        raw_overrides = (
            get_settings().hotelbeds_destination_code_overrides
        )
    except Exception:
        raw_overrides = ""

    overrides: dict[str, str] = {}

    for item in raw_overrides.split(","):
        if ":" not in item:
            continue

        city, code = item.split(
            ":",
            1,
        )

        normalized_city = _normalize_destination(
            city
        )
        normalized_code = code.strip().upper()

        if normalized_city and normalized_code:
            overrides[
                normalized_city
            ] = normalized_code

    return overrides


@lru_cache(maxsize=512)
def resolve_hotelbeds_destination_code(
    destination: str,
) -> str | None:
    """
    Resolve a user-facing city or airport-style code to a Hotelbeds
    destination code.

    This is intentionally deterministic and cacheable. A future
    Content API lookup can be added behind this function without
    changing hotel agent or provider contracts.
    """

    normalized = _normalize_destination(
        destination
    )

    if not normalized:
        return None

    overrides = _destination_code_overrides()

    return overrides.get(
        normalized
    ) or HOTELBEDS_DESTINATION_CODES.get(
        normalized
    )


def supported_hotelbeds_destinations() -> dict[str, str]:
    """
    Return the configured resolver mapping for diagnostics.
    """

    configured = dict(
        HOTELBEDS_DESTINATION_CODES
    )

    configured.update(
        _destination_code_overrides()
    )

    return configured
