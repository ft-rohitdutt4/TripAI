import hashlib
import time

import requests

from app.config import get_settings


def test_hotelbeds_tokyo_availability():
    settings = get_settings()

    timestamp = str(int(time.time()))

    signature = hashlib.sha256(
        (
            settings.hotelbeds_api_key
            + settings.hotelbeds_secret
            + timestamp
        ).encode()
    ).hexdigest()

    url = (
        "https://api.test.hotelbeds.com/"
        "hotel-api/1.0/hotels"
    )

    headers = {
        "Api-key": settings.hotelbeds_api_key,
        "X-Signature": signature,
        "Accept": "application/json",
        "Content-Type": "application/json",
    }

    payload = {
        "stay": {
            "checkIn": "2026-09-15",
            "checkOut": "2026-09-20",
        },
        "occupancies": [
            {
                "rooms": 1,
                "adults": 1,
                "children": 0,
            }
        ],
        "destination": {
            "code": "NRT",
        },
    }

    response = requests.post(
        url,
        headers=headers,
        json=payload,
        timeout=30,
    )

    print("\nHTTP:", response.status_code)

    print("\nHotelbeds Tokyo availability:")
    print(response.text[:15000])

    assert response.status_code == 200