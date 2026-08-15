from __future__ import annotations

from typing import Any

from langsmith import get_current_run_tree, traceable

from app.agents.hotel.guardrails import (
    validate_hotel_tool_name,
)

from app.agents.hotel.tools import (
    execute_hotel_tool,
)

from app.utils.retry import (
    retry_async,
)


MOCK_BACKED_HOTEL_TOOLS = {
    "search_hotels",
    "get_hotel_details",
    "compare_hotels",
}


# ================================================================
# NORMALIZATION
# ================================================================


def _normalize_hotel_result(
    raw_result: Any,
) -> list[dict[str, Any]]:
    """
    Normalize FastMCP Hotel results into a list
    of dictionaries.
    """

    if isinstance(
        raw_result,
        list,
    ):
        return raw_result

    data = getattr(
        raw_result,
        "data",
        None,
    )

    if isinstance(
        data,
        list,
    ):
        return data

    structured_content = getattr(
        raw_result,
        "structured_content",
        None,
    )

    if isinstance(
        structured_content,
        dict,
    ):

        result = structured_content.get(
            "result"
        )

        if isinstance(
            result,
            list,
        ):
            return result

    return []


# ================================================================
# EXECUTOR
# ================================================================


@traceable(
    name="hotel_tool_executor",
    run_type="tool",
)
async def hotel_tool_executor_node(
    state,
):
    """
    Execute the Hotel Agent's selected MCP tool.

    LangSmith metadata:
        provider
        tool_name
    """

    decision = state.get(
        "hotel_tool_decision"
    )

    # ------------------------------------------------------------
    # Missing decision
    # ------------------------------------------------------------

    if not decision:

        return {
            **state,

            "hotel_results": [],

            "hotel_execution_error": {
                "provider": "hotel",
                "code": "MISSING_TOOL_DECISION",
                "message": (
                    "Hotel Agent did not provide "
                    "a tool decision."
                ),
                "retryable": False,
            },

            "next_step": "hotel_result",
        }

    tool_name = decision.get(
        "tool_name"
    )

    arguments = decision.get(
        "arguments",
        {},
    )

    if (
        state.get("api_only")
        and tool_name in MOCK_BACKED_HOTEL_TOOLS
    ):
        return {
            **state,

            "hotel_results": [],

            "hotel_execution_error": {
                "provider": "hotel",
                "code": "API_ONLY_MOCK_TOOL_BLOCKED",
                "message": (
                    "API-only mode blocked mock-backed "
                    f"hotel tool: {tool_name}."
                ),
                "retryable": False,
            },

            "next_step": "hotel_result",
        }

    # ------------------------------------------------------------
    # LangSmith metadata
    # ------------------------------------------------------------

    run = get_current_run_tree()

    if run:

        run.metadata.update(
            {
                "provider": "hotelbeds",
                "tool_name": tool_name,
            }
        )

        run.tags.extend(
            [
                "hotel",
                "hotelbeds",
                "mcp",
            ]
        )

    # ============================================================
    # GUARDRAIL
    # ============================================================

    try:

        validate_hotel_tool_name(
            tool_name
        )

    except Exception as exc:

        return {
            **state,

            "hotel_results": [],

            "hotel_execution_error": {
                "provider": "hotel",
                "code": "GUARDRAIL_ERROR",
                "message": str(exc),
                "retryable": False,
            },

            "next_step": "hotel_result",
        }

    # ============================================================
    # MCP EXECUTION WITH RETRY + TIMEOUT
    # ============================================================

    try:

        raw_result = await retry_async(
            lambda: execute_hotel_tool(
                tool_name=tool_name,
                arguments=arguments,
            ),
            operation_name=(
                f"hotel.{tool_name}"
            ),
            timeout_seconds=30.0,
        )

    except Exception as exc:

        return {
            **state,

            "hotel_results": [],

            "hotel_execution_error": {
                "provider": "hotelbeds",
                "code": "TOOL_EXECUTION_ERROR",
                "message": str(exc),
                "retryable": False,
            },

            "next_step": "hotel_result",
        }

    # ============================================================
    # NORMALIZATION
    # ============================================================

    try:

        result = _normalize_hotel_result(
            raw_result
        )

    except Exception as exc:

        return {
            **state,

            "hotel_results": [],

            "hotel_execution_error": {
                "provider": "hotelbeds",
                "code": "NORMALIZATION_ERROR",
                "message": str(exc),
                "retryable": False,
            },

            "next_step": "hotel_result",
        }

    # ============================================================
    # EMPTY RESULT
    # ============================================================

    if not result:

        return {
            **state,

            "hotel_results": [],

            "hotel_execution_error": {
                "provider": "hotelbeds",
                "code": "NO_RESULTS",
                "message": (
                    "The hotel tool executed successfully "
                    "but returned no results."
                ),
                "retryable": False,
            },

            "next_step": "hotel_result",
        }

    # ============================================================
    # SUCCESS
    # ============================================================

    run = get_current_run_tree()

    if run:

        run.metadata.update(
            {
                "result_count": len(
                    result
                ),
                "has_execution_error": False,
            }
        )

    return {
        **state,

        "hotel_results": result,

        "hotel_execution_error": None,

        "next_step": "hotel_result",
    }
