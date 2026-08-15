from __future__ import annotations

from typing import Any

from app.mcp.registry import (
    create_mcp_manager,
)


async def execute_itinerary_tool(
    tool_name: str,
    arguments: dict[str, Any],
) -> Any:
    """
    Execute an Itinerary/Tavily MCP tool through
    the central MCPManager.
    """

    manager = create_mcp_manager()

    result = await manager.call_tool(
        server="tavily",
        tool_name=tool_name,
        arguments=arguments,
    )

    return result