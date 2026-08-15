from __future__ import annotations

from typing import Any

from app.mcp.registry import create_mcp_manager


async def execute_flight_tool(
    tool_name: str,
    arguments: dict[str, Any],
) -> Any:
    """
    Execute a Flight MCP tool through the central MCPManager.

    The Flight Agent never directly communicates with the
    MCP server. MCPManager is the single gateway.
    """

    manager = create_mcp_manager()

    result = await manager.call_tool(
        server="flight",
        tool_name=tool_name,
        arguments=arguments,
    )

    return result