from __future__ import annotations

from app.config import get_settings
from app.mcp.manager import MCPManager
from app.mcp.models import MCPServerConfig


def create_mcp_manager() -> MCPManager:
    """
    Create and configure the central MCPManager.

    Registered MCP servers:

        1. Tavily  -> Remote MCP
        2. Flight  -> Local FastMCP server
        3. Hotel   -> Local FastMCP server

    The agents do not directly manage MCP connections.
    They communicate through this central manager.
    """

    settings = get_settings()

    manager = MCPManager()

    # ==============================================================
    # Tavily Remote MCP
    # ==============================================================

    manager.register_server(
        MCPServerConfig(
            name="tavily",
            transport="http",
            url=settings.tavily_mcp_url,
            enabled=True,
            allowed_tools=[
                "tavily_search",
                "tavily_extract",
                "tavily_crawl",
                "tavily_map",
                "tavily_research",
            ],
        )
    )

    # ==============================================================
    # Flight MCP
    # ==============================================================

    manager.register_server(
        MCPServerConfig(
            name="flight",
            transport="http",
            url=settings.flight_mcp_url,
            enabled=True,
            allowed_tools=[
                "search_flights",
                "get_flight_details",
                "compare_flights",
                "get_realtime_flights",
            ],
        )
    )

    # ==============================================================
    # Hotel MCP
    # ==============================================================

    manager.register_server(
        MCPServerConfig(
            name="hotel",
            transport="http",
            url=settings.hotel_mcp_url,
            enabled=True,
            allowed_tools=[
                "search_hotels",
                "search_hotels_live",
                "get_hotel_details",
                "compare_hotels",
            ],
        )
    )

    return manager