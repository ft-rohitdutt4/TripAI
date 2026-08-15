from __future__ import annotations

import asyncio
from typing import Any

from langsmith import get_current_run_tree, traceable

from app.agents.itinerary.guardrails import (
    validate_itinerary_tool_name,
)
from app.agents.itinerary.tools import (
    execute_itinerary_tool,
)
from app.utils.retry import (
    retry_async,
)


def _extract_result_dicts(
    value: Any,
) -> list[dict[str, Any]]:
    """
    Extract dictionaries from nested Tavily/FastMCP payloads.
    """

    if value is None:
        return []

    if isinstance(
        value,
        list,
    ):
        results: list[dict[str, Any]] = []

        for item in value:
            if isinstance(
                item,
                dict,
            ):
                results.append(
                    item
                )
            else:
                results.extend(
                    _extract_result_dicts(
                        item
                    )
                )

        return results

    if isinstance(
        value,
        dict,
    ):
        for key in (
            "results",
            "result",
            "data",
            "output",
            "items",
        ):
            nested = _extract_result_dicts(
                value.get(
                    key
                )
            )

            if nested:
                return nested

        return [
            value
        ]

    return []


def _normalize_itinerary_result(
    raw_result: Any,
) -> list[dict[str, Any]]:
    """
    Normalize FastMCP/Tavily results into dictionaries.
    """

    extracted = _extract_result_dicts(
        raw_result
    )

    if extracted:
        return extracted

    for attribute in (
        "data",
        "structured_content",
        "structuredContent",
    ):
        extracted = _extract_result_dicts(
            getattr(
                raw_result,
                attribute,
                None,
            )
        )

        if extracted:
            return extracted

    return []


def _dedupe_results(
    results: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    deduped: list[dict[str, Any]] = []
    seen: set[str] = set()

    for result in results:
        key = str(
            result.get("url")
            or result.get("title")
            or result.get("content")
            or result
        )

        if key in seen:
            continue

        seen.add(
            key
        )
        deduped.append(
            result
        )

    return deduped


@traceable(
    name="itinerary_tool_executor",
    run_type="tool",
)
async def itinerary_tool_executor_node(
    state,
):
    """
    Execute one or more focused Tavily research decisions.
    """

    decisions = state.get(
        "itinerary_tool_decisions",
        [],
    )

    if not decisions:
        decision = state.get(
            "itinerary_tool_decision"
        )

        if decision:
            decisions = [
                decision
            ]

    if not decisions:
        return {
            **state,
            "itinerary_results": [],
            "itinerary_execution_error": {
                "provider": "tavily",
                "code": "MISSING_TOOL_DECISION",
                "message": (
                    "Itinerary Agent did not provide "
                    "a tool decision."
                ),
                "retryable": False,
            },
            "next_step": "itinerary_result",
        }

    run = get_current_run_tree()

    if run:
        run.metadata.update(
            {
                "provider": "tavily",
                "tool_count": len(
                    decisions
                ),
            }
        )
        run.tags.extend(
            [
                "itinerary",
                "tavily",
                "mcp",
            ]
        )

    async def execute_decision(
        decision: dict[str, Any],
    ) -> tuple[
        list[dict[str, Any]],
        dict[str, Any] | None,
    ]:
        tool_name = decision.get(
            "tool_name"
        )
        arguments = decision.get(
            "arguments",
            {},
        )
        category = decision.get(
            "category"
        )

        try:
            validate_itinerary_tool_name(
                tool_name
            )
        except Exception as exc:
            return (
                [],
                {
                    "provider": "tavily",
                    "code": "GUARDRAIL_ERROR",
                    "message": str(exc),
                    "retryable": False,
                    "category": category,
                },
            )

        try:
            raw_result = await retry_async(
                lambda: execute_itinerary_tool(
                    tool_name=tool_name,
                    arguments=arguments,
                ),
                operation_name=(
                    f"tavily.{tool_name}"
                ),
                timeout_seconds=30.0,
            )
        except Exception as exc:
            return (
                [],
                {
                    "provider": "tavily",
                    "code": "TOOL_EXECUTION_ERROR",
                    "message": str(exc),
                    "retryable": False,
                    "category": category,
                },
            )

        try:
            normalized = _normalize_itinerary_result(
                raw_result
            )
        except Exception as exc:
            return (
                [],
                {
                    "provider": "tavily",
                    "code": "NORMALIZATION_ERROR",
                    "message": str(exc),
                    "retryable": False,
                    "category": category,
                },
            )

        return (
            [
                {
                    **result,
                    "research_category": category,
                }
                for result in normalized
            ],
            None,
        )

    semaphore = asyncio.Semaphore(
        3
    )

    async def bounded_execute(
        decision: dict[str, Any],
    ):
        async with semaphore:
            return await execute_decision(
                decision
            )

    execution_results = await asyncio.gather(
        *[
            bounded_execute(
                decision
            )
            for decision in decisions
        ]
    )

    merged_results: list[dict[str, Any]] = []
    errors: list[dict[str, Any]] = []

    for result_items, error in execution_results:
        merged_results.extend(
            result_items
        )

        if error:
            errors.append(
                error
            )

    results = _dedupe_results(
        merged_results
    )

    if not results:
        return {
            **state,
            "itinerary_results": [],
            "itinerary_execution_error": (
                errors
                or {
                    "provider": "tavily",
                    "code": "NO_RESULTS",
                    "message": (
                        "The itinerary research tools executed "
                        "but returned no usable results."
                    ),
                    "retryable": False,
                }
            ),
            "next_step": "itinerary_result",
        }

    execution_error = (
        errors
        if errors
        else None
    )

    run = get_current_run_tree()

    if run:
        run.metadata.update(
            {
                "result_count": len(
                    results
                ),
                "has_execution_error": bool(
                    execution_error
                ),
            }
        )

    return {
        **state,
        "itinerary_results": results,
        "itinerary_execution_error": execution_error,
        "next_step": "itinerary_result",
    }
