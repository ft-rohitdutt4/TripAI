from __future__ import annotations

from typing import Any

from fastmcp import Client

from app.mcp.models import MCPServerConfig


class MCPManager:
    """
    Central manager for all MCP servers.

    Responsibilities:
    - Register MCP servers
    - Store MCP client instances
    - Discover tools exposed by an MCP server
    - Enforce tool allowlists
    - Execute MCP tools
    """

    def __init__(self) -> None:
        self._configs: dict[str, MCPServerConfig] = {}
        self._clients: dict[str, Client] = {}

    # ------------------------------------------------------------------
    # Registration
    # ------------------------------------------------------------------

    def register_server(self, config: MCPServerConfig) -> None:
        """
        Register an MCP server.

        Example:
            manager.register_server(
                MCPServerConfig(
                    name="tavily",
                    url="https://mcp.tavily.com/mcp/",
                )
            )
        """

        if not config.enabled:
            return

        if config.name in self._configs:
            raise ValueError(
                f"MCP server already registered: {config.name}"
            )

        self._configs[config.name] = config
        self._clients[config.name] = Client(config.url)

    # ------------------------------------------------------------------
    # Server lookup
    # ------------------------------------------------------------------

    def get_server_config(
        self,
        server: str,
    ) -> MCPServerConfig:
        """
        Return configuration for a registered MCP server.
        """

        if server not in self._configs:
            raise ValueError(
                f"MCP server not registered: {server}"
            )

        return self._configs[server]

    def get_client(
        self,
        server: str,
    ) -> Client:
        """
        Return the FastMCP client for a registered server.
        """

        if server not in self._clients:
            raise ValueError(
                f"MCP server not registered: {server}"
            )

        return self._clients[server]

    # ------------------------------------------------------------------
    # Server discovery
    # ------------------------------------------------------------------

    async def list_tools(
        self,
        server: str,
    ) -> list[Any]:
        """
        Discover tools exposed by an MCP server.
        """

        client = self.get_client(server)

        async with client:
            tools = await client.list_tools()

        return tools

    async def discover_tools(
        self,
        server: str,
    ) -> list[str]:
        """
        Return only tool names exposed by an MCP server.
        """

        tools = await self.list_tools(server)

        return [
            tool.name
            for tool in tools
        ]

    # ------------------------------------------------------------------
    # Permission checking
    # ------------------------------------------------------------------

    def is_tool_allowed(
        self,
        server: str,
        tool_name: str,
    ) -> bool:
        """
        Check whether a tool is allowed for an MCP server.

        Empty allowed_tools means:
            allow all discovered tools.

        Non-empty allowed_tools means:
            only explicitly listed tools are allowed.
        """

        config = self.get_server_config(server)

        # Empty allowlist means no restriction.
        if not config.allowed_tools:
            return True

        return tool_name in config.allowed_tools

    def validate_tool_permission(
        self,
        server: str,
        tool_name: str,
    ) -> None:
        """
        Raise PermissionError if a tool is not allowed.
        """

        if not self.is_tool_allowed(
            server=server,
            tool_name=tool_name,
        ):
            raise PermissionError(
                f"Tool '{tool_name}' is not allowed "
                f"for MCP server '{server}'"
            )

    # ------------------------------------------------------------------
    # Tool execution
    # ------------------------------------------------------------------

    async def call_tool(
        self,
        server: str,
        tool_name: str,
        arguments: dict[str, Any] | None = None,
    ) -> Any:
        """
        Execute a tool on an MCP server.

        Flow:

            Agent
              ↓
            MCPManager
              ↓
            Permission check
              ↓
            FastMCP Client
              ↓
            MCP Server
        """

        self.validate_tool_permission(
            server=server,
            tool_name=tool_name,
        )

        client = self.get_client(server)

        if arguments is None:
            arguments = {}

        async with client:
            result = await client.call_tool(
                tool_name,
                arguments,
            )

        return result

    # ------------------------------------------------------------------
    # Server information
    # ------------------------------------------------------------------

    def list_servers(self) -> list[str]:
        """
        Return names of all registered MCP servers.
        """

        return list(self._configs.keys())

    def get_server_tools_policy(
        self,
        server: str,
    ) -> set[str]:
        """
        Return the configured tool allowlist.
        """

        config = self.get_server_config(server)

        return config.allowed_tools.copy()