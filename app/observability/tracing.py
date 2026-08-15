from __future__ import annotations

from typing import Any

from langchain_core.runnables import RunnableConfig


def build_tripai_trace_config(
    *,
    user_query: str,
    environment: str = "development",
) -> RunnableConfig:
    """
    Build LangSmith metadata and tags for one TripAI run.

    This does not change the graph logic.
    It only makes the trace easier to inspect.
    """

    metadata: dict[str, Any] = {
        "application": "TripAI",
        "environment": environment,
        "workflow": "multi_agent_travel_planner",
        "user_query": user_query,
    }

    tags = [
        "TripAI",
        "travel-planning",
        "multi-agent",
        environment,
    ]

    return {
        "tags": tags,
        "metadata": metadata,
    }