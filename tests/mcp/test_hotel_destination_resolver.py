from app.mcp.servers.hotel_destination_resolver import (
    resolve_hotelbeds_destination_code,
)
from app.mcp.servers import hotel_destination_resolver


class _Settings:
    hotelbeds_destination_code_overrides = (
        "mumbai:MUM, bengaluru:BNG"
    )


def test_hotelbeds_destination_resolver_handles_common_aliases():
    assert (
        resolve_hotelbeds_destination_code(
            "Dubai"
        )
        == "DXB"
    )
    assert (
        resolve_hotelbeds_destination_code(
            "Bangalore"
        )
        == "BLR"
    )
    assert (
        resolve_hotelbeds_destination_code(
            " Bengaluru "
        )
        == "BLR"
    )
    assert (
        resolve_hotelbeds_destination_code(
            "Bombay"
        )
        == "BOM"
    )


def test_hotelbeds_destination_resolver_returns_none_for_unknown_city():
    assert (
        resolve_hotelbeds_destination_code(
            "Unknown Atlantis"
        )
        is None
    )


def test_hotelbeds_destination_resolver_allows_env_overrides(
    monkeypatch,
):
    resolve_hotelbeds_destination_code.cache_clear()
    monkeypatch.setattr(
        hotel_destination_resolver,
        "get_settings",
        lambda: _Settings(),
    )

    assert (
        resolve_hotelbeds_destination_code(
            "Mumbai"
        )
        == "MUM"
    )
    assert (
        resolve_hotelbeds_destination_code(
            "Bengaluru"
        )
        == "BNG"
    )

    resolve_hotelbeds_destination_code.cache_clear()
