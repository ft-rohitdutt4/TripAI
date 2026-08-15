from __future__ import annotations

import asyncio

import pytest

from app.utils.retry import (
    is_retryable_exception,
    retry_async,
)


# ================================================================
# RETRYABLE ERROR CLASSIFICATION
# ================================================================


def test_timeout_is_retryable():

    exc = TimeoutError(
        "request timed out"
    )

    assert (
        is_retryable_exception(exc)
        is True
    )


def test_connection_error_is_retryable():

    exc = ConnectionError(
        "connection reset"
    )

    assert (
        is_retryable_exception(exc)
        is True
    )


def test_429_is_retryable():

    exc = RuntimeError(
        "HTTP 429 Too Many Requests"
    )

    assert (
        is_retryable_exception(exc)
        is True
    )


def test_503_is_retryable():

    exc = RuntimeError(
        "HTTP 503 Service Unavailable"
    )

    assert (
        is_retryable_exception(exc)
        is True
    )


# ================================================================
# PERMANENT ERRORS
# ================================================================


def test_401_is_not_retryable():

    exc = RuntimeError(
        "HTTP 401 Unauthorized"
    )

    assert (
        is_retryable_exception(exc)
        is False
    )


def test_invalid_api_key_is_not_retryable():

    exc = RuntimeError(
        "Invalid API key"
    )

    assert (
        is_retryable_exception(exc)
        is False
    )


def test_400_is_not_retryable():

    exc = RuntimeError(
        "HTTP 400 Bad Request"
    )

    assert (
        is_retryable_exception(exc)
        is False
    )


# ================================================================
# RETRY EXECUTION
# ================================================================


@pytest.mark.asyncio
async def test_retry_eventually_succeeds():

    attempts = 0

    async def operation():

        nonlocal attempts

        attempts += 1

        if attempts < 3:
            raise TimeoutError(
                "temporary timeout"
            )

        return "success"

    result = await retry_async(
        operation,
        operation_name="test.operation",
        max_attempts=3,
        base_delay_seconds=0,
    )

    assert result == "success"

    assert attempts == 3


# ================================================================
# PERMANENT FAILURE
# ================================================================


@pytest.mark.asyncio
async def test_permanent_failure_is_not_retried():

    attempts = 0

    async def operation():

        nonlocal attempts

        attempts += 1

        raise RuntimeError(
            "HTTP 401 Unauthorized"
        )

    with pytest.raises(
        RuntimeError
    ):

        await retry_async(
            operation,
            operation_name="test.auth",
            max_attempts=3,
            base_delay_seconds=0,
        )

    assert attempts == 1


# ================================================================
# EXHAUSTED RETRIES
# ================================================================


@pytest.mark.asyncio
async def test_retry_stops_after_max_attempts():

    attempts = 0

    async def operation():

        nonlocal attempts

        attempts += 1

        raise TimeoutError(
            "temporary timeout"
        )

    with pytest.raises(
        TimeoutError
    ):

        await retry_async(
            operation,
            operation_name="test.timeout",
            max_attempts=3,
            base_delay_seconds=0,
        )

    assert attempts == 3


# ================================================================
# TIMEOUT HANDLING
# ================================================================


@pytest.mark.asyncio
async def test_timeout_exhausts_retries():

    attempts = 0

    async def operation():

        nonlocal attempts

        attempts += 1

        await asyncio.sleep(
            0.05
        )

        return "success"

    with pytest.raises(
        TimeoutError
    ):

        await retry_async(
            operation,
            operation_name="test.timeout",
            max_attempts=3,
            timeout_seconds=0.01,
            base_delay_seconds=0,
        )

    assert attempts == 3


@pytest.mark.asyncio
async def test_timeout_can_recover():

    attempts = 0

    async def operation():

        nonlocal attempts

        attempts += 1

        if attempts == 1:

            await asyncio.sleep(
                0.05
            )

        return "success"

    result = await retry_async(
        operation,
        operation_name="test.timeout.recovery",
        max_attempts=3,
        timeout_seconds=0.01,
        base_delay_seconds=0,
    )

    assert result == "success"

    assert attempts == 2