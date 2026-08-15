from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable
from typing import TypeVar

from langsmith import get_current_run_tree, traceable


T = TypeVar("T")


# ================================================================
# RETRY CONFIGURATION
# ================================================================

DEFAULT_MAX_ATTEMPTS = 3

DEFAULT_BASE_DELAY_SECONDS = 1.0

DEFAULT_TIMEOUT_SECONDS = 30.0


# ================================================================
# EXCEPTION CLASSIFICATION
# ================================================================


def is_retryable_exception(
    exc: Exception,
) -> bool:
    """
    Decide whether an exception is likely transient.

    Retry:
        - timeout
        - connection failures
        - HTTP 408
        - HTTP 429
        - HTTP 5xx

    Do NOT retry:
        - HTTP 400
        - HTTP 401
        - HTTP 403
        - HTTP 404
        - invalid requests
        - authentication errors
        - authorization errors
        - validation errors
        - unsupported operations
    """

    exception_name = (
        type(exc).__name__.lower()
    )

    exception_text = str(
        exc
    ).lower()

    # ------------------------------------------------------------
    # Permanent errors
    # ------------------------------------------------------------

    permanent_markers = (
        "unauthorized",
        "invalid api key",
        "invalid api-key",
        "authentication failed",
        "authentication error",
        "forbidden",
        "permission denied",
        "invalid request",
        "bad request",
        "validation error",
        "unsupported",
        "not found",
        "method not allowed",
        "function_access_restricted",
    )

    if any(
        marker in exception_text
        for marker in permanent_markers
    ):
        return False

    # ------------------------------------------------------------
    # Timeout / connection failures
    # ------------------------------------------------------------

    transient_exception_names = (
        "timeout",
        "timeouterror",
        "connecterror",
        "connectionerror",
        "connectionreseterror",
        "connectionabortederror",
        "connectionrefusederror",
    )

    if any(
        marker in exception_name
        for marker in transient_exception_names
    ):
        return True

    transient_text_markers = (
        "timed out",
        "timeout",
        "connection reset",
        "connection refused",
        "connection aborted",
        "temporarily unavailable",
        "temporary failure",
        "service unavailable",
        "gateway timeout",
        "bad gateway",
        "server disconnected",
    )

    if any(
        marker in exception_text
        for marker in transient_text_markers
    ):
        return True

    # ------------------------------------------------------------
    # HTTP status detection
    # ------------------------------------------------------------

    retryable_status_patterns = (
        "http 408",
        "http 429",
        "http 500",
        "http 502",
        "http 503",
        "http 504",
        "status=408",
        "status=429",
        "status=500",
        "status=502",
        "status=503",
        "status=504",
        "status_code=408",
        "status_code=429",
        "status_code=500",
        "status_code=502",
        "status_code=503",
        "status_code=504",
    )

    if any(
        marker in exception_text
        for marker in retryable_status_patterns
    ):
        return True

    # ------------------------------------------------------------
    # Conservative default
    # ------------------------------------------------------------

    return False


# ================================================================
# ASYNC RETRY + TIMEOUT + TRACING
# ================================================================


@traceable(
    name="retry_with_backoff",
    run_type="chain",
)
async def retry_async(
    operation: Callable[
        [],
        Awaitable[T],
    ],
    *,
    operation_name: str = "operation",
    max_attempts: int = (
        DEFAULT_MAX_ATTEMPTS
    ),
    base_delay_seconds: float = (
        DEFAULT_BASE_DELAY_SECONDS
    ),
    timeout_seconds: float = (
        DEFAULT_TIMEOUT_SECONDS
    ),
    should_retry: Callable[
        [Exception],
        bool,
    ] = is_retryable_exception,
) -> T:
    """
    Execute an async operation with:

        - per-attempt timeout
        - retry classification
        - exponential backoff
        - bounded attempts
        - LangSmith tracing

    Timeout is applied independently to every attempt.
    """

    if max_attempts < 1:
        raise ValueError(
            "max_attempts must be >= 1"
        )

    if timeout_seconds <= 0:
        raise ValueError(
            "timeout_seconds must be > 0"
        )

    if base_delay_seconds < 0:
        raise ValueError(
            "base_delay_seconds must be >= 0"
        )

    run = get_current_run_tree()

    if run:
        run.metadata.update(
            {
                "operation_name": operation_name,
                "max_attempts": max_attempts,
                "timeout_seconds": timeout_seconds,
            }
        )

        run.tags.extend(
            [
                "retry",
                "reliability",
            ]
        )

    last_exception: Exception | None = None

    for attempt in range(
        1,
        max_attempts + 1,
    ):

        # --------------------------------------------------------
        # Update trace metadata for current attempt
        # --------------------------------------------------------

        run = get_current_run_tree()

        if run:
            run.metadata.update(
                {
                    "attempt": attempt,
                }
            )

        try:

            result = await asyncio.wait_for(
                operation(),
                timeout=timeout_seconds,
            )

            # ----------------------------------------------------
            # Successful attempt
            # ----------------------------------------------------

            run = get_current_run_tree()

            if run:
                run.metadata.update(
                    {
                        "status": "success",
                        "successful_attempt": attempt,
                    }
                )

            return result

        except Exception as exc:

            last_exception = exc

            retryable = should_retry(
                exc
            )

            # ----------------------------------------------------
            # Record failure information
            # ----------------------------------------------------

            run = get_current_run_tree()

            if run:
                run.metadata.update(
                    {
                        "status": "failure",
                        "last_error": str(exc),
                        "last_error_type": (
                            type(exc).__name__
                        ),
                        "retryable": retryable,
                    }
                )

            # ----------------------------------------------------
            # Final attempt or permanent error
            # ----------------------------------------------------

            if (
                attempt >= max_attempts
                or not retryable
            ):
                raise

            # ----------------------------------------------------
            # Exponential backoff
            # ----------------------------------------------------

            delay = (
                base_delay_seconds
                * (
                    2 ** (
                        attempt - 1
                    )
                )
            )

            if run:
                run.metadata.update(
                    {
                        "retry_delay_seconds": delay,
                        "next_attempt": (
                            attempt + 1
                        ),
                    }
                )

            print(
                f"[retry] {operation_name} "
                f"failed on attempt "
                f"{attempt}/{max_attempts}: "
                f"{exc}. "
                f"Retrying in {delay:.1f}s..."
            )

            if delay > 0:
                await asyncio.sleep(
                    delay
                )

    if last_exception:
        raise last_exception

    raise RuntimeError(
        f"{operation_name} failed unexpectedly."
    )