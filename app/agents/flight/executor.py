from __future__ import annotations

from typing import Any

from langsmith import get_current_run_tree, traceable

from app.agents.flight.guardrails import (
    validate_flight_tool_name,
)

from app.agents.flight.tools import (
    execute_flight_tool,
)

from app.utils.retry import (
    retry_async,
)


MOCK_BACKED_FLIGHT_TOOLS = {
    "search_flights",
    "get_flight_details",
    "compare_flights",
}


# ================================================================
# NORMALIZATION
# ================================================================


def _normalize_flight_result(
    raw_result: Any,
) -> list[dict[str, Any]]:
    """
    Normalize FastMCP flight results into a list
    of dictionaries.
    """

    extracted = _extract_flight_dicts(
        raw_result
    )

    if extracted:
        return extracted

    for attribute in (
        "data",
        "structured_content",
        "structuredContent",
    ):
        extracted = _extract_flight_dicts(
            getattr(
                raw_result,
                attribute,
                None,
            )
        )

        if extracted:
            return extracted

    return []


def _extract_flight_dicts(
    value: Any,
) -> list[dict[str, Any]]:
    """
    Extract flight dictionaries from nested MCP result shapes.
    """

    if value is None:
        return []

    if isinstance(
        value,
        list,
    ):
        return [
            item
            for item in value
            if isinstance(
                item,
                dict,
            )
        ]

    if isinstance(
        value,
        dict,
    ):
        for key in (
            "result",
            "results",
            "data",
            "output",
            "items",
        ):
            nested = _extract_flight_dicts(
                value.get(
                    key
                )
            )

            if nested:
                return nested

        if (
            "flight_id" in value
            or "flight_number" in value
            or "airline" in value
        ):
            return [
                value
            ]

    return []


# ================================================================
# EXECUTOR
# ================================================================


@traceable(
    name="flight_tool_executor",
    run_type="tool",
)
async def flight_tool_executor_node(
    state,
):
    """
    Execute all Flight Agent leg decisions.

    Each leg is executed independently.

    LangSmith metadata:
        provider
        tool_name
        leg_id
        direction
    """

    decisions = state.get(
        "flight_tool_decisions",
        [],
    )

    # ------------------------------------------------------------
    # Backward compatibility
    # ------------------------------------------------------------

    if not decisions:

        single_decision = state.get(
            "flight_tool_decision"
        )

        if single_decision:
            decisions = [
                single_decision
            ]

    # ------------------------------------------------------------
    # Missing decision
    # ------------------------------------------------------------

    if not decisions:

        return {
            **state,

            "flight_results": [],

            "flight_leg_results": {},

            "flight_execution_error": {
                "provider": "flight",
                "code": "MISSING_TOOL_DECISION",
                "message": (
                    "Flight Agent did not provide "
                    "any tool decisions."
                ),
                "retryable": False,
            },

            "next_step": "flight_result",
        }

    flight_leg_results: dict[
        str,
        list[dict[str, Any]],
    ] = {}

    errors: list[
        dict[str, Any]
    ] = []

    flattened_results: list[
        dict[str, Any]
    ] = []

    # ------------------------------------------------------------
    # Execute every leg independently
    # ------------------------------------------------------------

    for decision in decisions:

        leg_id = decision.get(
            "leg_id"
        ) or (
            decision.get(
                "direction"
            )
            or "unknown"
        )

        direction = decision.get(
            "direction"
        )

        tool_name = decision.get(
            "tool_name"
        )

        arguments = decision.get(
            "arguments",
            {},
        )

        if (
            state.get("api_only")
            and tool_name in MOCK_BACKED_FLIGHT_TOOLS
        ):
            errors.append(
                {
                    "provider": "flight",
                    "code": "API_ONLY_MOCK_TOOL_BLOCKED",
                    "message": (
                        "API-only mode blocked mock-backed "
                        f"flight tool: {tool_name}."
                    ),
                    "retryable": False,
                    "leg_id": leg_id,
                }
            )

            flight_leg_results[
                leg_id
            ] = []

            continue

        # --------------------------------------------------------
        # LangSmith metadata
        # --------------------------------------------------------

        run = get_current_run_tree()

        if run:

            run.metadata.update(
                {
                    "provider": "flight",
                    "tool_name": tool_name,
                    "leg_id": leg_id,
                    "direction": direction,
                }
            )

            run.tags.extend(
                [
                    "flight",
                    "mcp",
                    "aviation",
                ]
            )

        # ========================================================
        # GUARDRAIL
        # ========================================================

        try:

            validate_flight_tool_name(
                tool_name
            )

        except Exception as exc:

            errors.append(
                {
                    "provider": "flight",
                    "code": "GUARDRAIL_ERROR",
                    "message": str(exc),
                    "retryable": False,
                    "leg_id": leg_id,
                }
            )

            flight_leg_results[
                leg_id
            ] = []

            continue

        # ========================================================
        # MCP EXECUTION WITH RETRY + TIMEOUT
        # ========================================================

        try:

            raw_result = await retry_async(
                lambda: execute_flight_tool(
                    tool_name=tool_name,
                    arguments=arguments,
                ),
                operation_name=(
                    f"flight.{tool_name}."
                    f"{leg_id}"
                ),
                timeout_seconds=30.0,
            )

        except Exception as exc:

            errors.append(
                {
                    "provider": "flight",
                    "code": "TOOL_EXECUTION_ERROR",
                    "message": str(exc),
                    "retryable": False,
                    "leg_id": leg_id,
                }
            )

            flight_leg_results[
                leg_id
            ] = []

            continue

        # ========================================================
        # NORMALIZATION
        # ========================================================

        try:

            result = (
                _normalize_flight_result(
                    raw_result
                )
            )

        except Exception as exc:

            errors.append(
                {
                    "provider": "flight",
                    "code": "NORMALIZATION_ERROR",
                    "message": str(exc),
                    "retryable": False,
                    "leg_id": leg_id,
                }
            )

            flight_leg_results[
                leg_id
            ] = []

            continue

        # ========================================================
        # EMPTY RESULT
        # ========================================================

        if not result:

            errors.append(
                {
                    "provider": "flight",
                    "code": "NO_RESULTS",
                    "message": (
                        "The flight tool executed successfully "
                        f"but returned no results for "
                        f"the {leg_id} leg."
                    ),
                    "retryable": False,
                    "leg_id": leg_id,
                }
            )

            flight_leg_results[
                leg_id
            ] = []

            continue

        # ========================================================
        # ENRICH RESULTS
        # ========================================================

        leg_results = []

        for flight in result:

            if not isinstance(
                flight,
                dict,
            ):
                continue

            enriched_flight = {
                **flight,
                "leg_id": leg_id,
                "direction": direction,
            }

            leg_results.append(
                enriched_flight
            )

        flight_leg_results[
            leg_id
        ] = leg_results

        flattened_results.extend(
            leg_results
        )

    # ============================================================
    # OVERALL STATUS
    # ============================================================

    execution_error = (
        errors
        if errors
        else None
    )

    run = get_current_run_tree()

    if run:

        run.metadata.update(
            {
                "legs_processed": len(
                    decisions
                ),
                "legs_succeeded": sum(
                    1
                    for results
                    in flight_leg_results.values()
                    if results
                ),
                "legs_failed": sum(
                    1
                    for results
                    in flight_leg_results.values()
                    if not results
                ),
                "has_execution_error": bool(
                    execution_error
                ),
            }
        )

    return {
        **state,

        "flight_results": (
            flattened_results
        ),

        "flight_leg_results": (
            flight_leg_results
        ),

        "flight_execution_error": (
            execution_error
        ),

        "next_step": "flight_result",
    }
