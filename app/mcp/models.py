from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class MCPServerConfig(BaseModel):
    """
    Configuration for an MCP server registered
    with the central MCPManager.
    """

    model_config = ConfigDict(
        extra="forbid"
    )

    # --------------------------------------------------------------
    # Server identity
    # --------------------------------------------------------------

    name: str = Field(
        description="Unique name of the MCP server."
    )

    # --------------------------------------------------------------
    # Connection
    # --------------------------------------------------------------

    transport: str = Field(
        default="http",
        description="MCP transport type."
    )

    url: str = Field(
        description="MCP server endpoint."
    )

    # --------------------------------------------------------------
    # Server status
    # --------------------------------------------------------------

    enabled: bool = True

    # --------------------------------------------------------------
    # Tool permissions
    # --------------------------------------------------------------

    allowed_tools: list[str] = Field(
        default_factory=list,
        description=(
            "Tools this MCP server is allowed "
            "to expose to TripAI."
        ),
    )