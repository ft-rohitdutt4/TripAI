import pytest

from app.mcp.registry import create_mcp_manager


@pytest.mark.asyncio
async def test_tavily_tools():

    manager = create_mcp_manager()

    tools = await manager.list_tools("tavily")

    assert len(tools) > 0

    for tool in tools:
        print(tool.name)