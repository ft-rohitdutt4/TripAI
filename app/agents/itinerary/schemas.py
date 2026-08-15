from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict


# ==============================================================
# TAVILY SEARCH ARGUMENTS
# ==============================================================


class TavilySearchArguments(BaseModel):
    """
    Arguments for the tavily_search MCP tool.
    """

    model_config = ConfigDict(
        extra="forbid"
    )

    query: str
    topic: Literal["general"]


# ==============================================================
# TAVILY EXTRACT ARGUMENTS
# ==============================================================


class TavilyExtractArguments(BaseModel):
    """
    Arguments for the tavily_extract MCP tool.
    """

    model_config = ConfigDict(
        extra="forbid"
    )

    urls: list[str]


# ==============================================================
# TAVILY RESEARCH ARGUMENTS
# ==============================================================


class TavilyResearchArguments(BaseModel):
    """
    Arguments for the tavily_research MCP tool.
    """

    model_config = ConfigDict(
        extra="forbid"
    )

    input: str


# ==============================================================
# TOOL DECISION
# ==============================================================


class ItineraryToolDecision(BaseModel):
    """
    Structured tool-selection decision for the
    Itinerary Agent.
    """

    model_config = ConfigDict(
        extra="forbid"
    )

    tool_name: Literal[
        "tavily_search",
        "tavily_extract",
        "tavily_research",
    ]

    arguments: (
        TavilySearchArguments
        | TavilyExtractArguments
        | TavilyResearchArguments
    )

    reasoning_summary: str


# ==============================================================
# VERIFICATION RESULT
# ==============================================================


class ItineraryVerificationResult(BaseModel):
    """
    Structured verification result produced by
    the Itinerary Verifier.
    """

    model_config = ConfigDict(
        extra="forbid"
    )

    verification_passed: bool

    verification_reason: str