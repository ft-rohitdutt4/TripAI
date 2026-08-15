import pytest

from fastmcp import Client


HOTEL_MCP_URL = (
    "http://127.0.0.1:8002/mcp"
)


@pytest.mark.asyncio
async def test_search_hotels_live():

    client = Client(
        HOTEL_MCP_URL
    )

    async with client:

        result = await client.call_tool(
            "search_hotels_live",
            {
                "city": "Tokyo",
                "check_in": "2026-09-15",
                "check_out": "2026-09-20",
                "adults": 1,
                "rooms": 1,
            },
        )

        print(
            "\nHotelbeds live result:"
        )

        print(result)

        # ------------------------------------------------------
        # FastMCP structured result
        # ------------------------------------------------------

        data = getattr(
            result,
            "data",
            None,
        )

        if data is None:
            structured = getattr(
                result,
                "structured_content",
                None,
            )

            if isinstance(
                structured,
                dict,
            ):
                data = structured.get(
                    "result"
                )

        print(
            "\nNormalized MCP data:"
        )

        print(data)

        # ------------------------------------------------------
        # Assertions
        # ------------------------------------------------------

        assert isinstance(
            data,
            list,
        )

        assert len(data) > 0

        first_hotel = data[0]

        assert first_hotel.get(
            "hotel_id"
        ) is not None

        assert first_hotel.get(
            "name"
        ) is not None

        assert first_hotel.get(
            "check_in"
        ) == "2026-09-15"

        assert first_hotel.get(
            "check_out"
        ) == "2026-09-20"

        assert first_hotel.get(
            "source"
        ) == "hotelbeds"