import pytest

from app.mcp.servers import hotel_provider


class _Settings:
    hotelbeds_api_key = "test-key"
    hotelbeds_secret = "test-secret"


class _Response:
    status_code = 400
    text = "Bad Request"

    def json(self):
        return {
            "error": {
                "code": "INVALID_DATA",
                "message": "Invalid destination.",
            }
        }


def test_hotelbeds_request_error_includes_safe_context(monkeypatch):
    monkeypatch.setattr(
        hotel_provider,
        "get_settings",
        lambda: _Settings(),
    )
    monkeypatch.setattr(
        hotel_provider.requests,
        "post",
        lambda *args, **kwargs: _Response(),
    )

    with pytest.raises(
        RuntimeError
    ) as exc_info:
        hotel_provider._hotelbeds_request(
            {
                "stay": {
                    "checkIn": "2026-08-15",
                    "checkOut": "2026-08-17",
                },
                "destination": {
                    "code": "BOM",
                },
                "occupancies": [
                    {
                        "rooms": 1,
                        "adults": 2,
                        "children": 0,
                    }
                ],
            }
        )

    message = str(exc_info.value)

    assert "HTTP 400" in message
    assert '"code": "BOM"' in message
    assert "Invalid destination" in message
    assert "test-secret" not in message
    assert "test-key" not in message
