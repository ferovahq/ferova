"""Unified exception hierarchy for providers."""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from repoach.llm_proxy.providers.claude_code.usage_limit import UsageLimit


class ProviderError(Exception):
    """Base exception for all provider errors."""

    def __init__(
        self,
        message: str,
        status_code: int = 500,
        error_type: str = "api_error",
        raw_error: Any = None,
    ):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.error_type = error_type
        self.raw_error = raw_error

    def to_anthropic_format(self) -> dict:
        """Convert to Anthropic-compatible error response."""
        return {
            "type": "error",
            "error": {
                "type": self.error_type,
                "message": self.message,
            },
        }


UNBOOTABLE_REASON = "provider_unbootable"
"""The reason code of a provider that failed to boot (SP-ANTHROPIC-BUDGET-GUARD D12).

The provider factory raised a :class:`ProviderError` while building it (a
missing credential, a refused key).  On 2026-12-02 the CI review job of
PR #347 answered 503 to every ``/v1/agent`` call because one such
provider, ``anthropic``, took the whole request down; the chain walk now
skips that candidate by name, trips its breaker ref under this reason so
``/health`` names it, and dispatches the next ref."""


class ProviderUnbootableError(ProviderError):
    """Raised when a provider's factory fails to build it (SP-ANTHROPIC-BUDGET-GUARD D12).

    :attr:`message` holds the factory's message already scrubbed by
    :func:`~repoach.core.redaction.redact_error`, for logs only.  A route
    that resolves a provider outside the chain walk answers 503 with
    the provider type and :data:`UNBOOTABLE_REASON` only, so the client
    never learns which credential the gateway lacks.

    Attributes:
        provider_type: The provider id whose factory failed.
    """

    def __init__(self, provider_type: str, scrubbed_message: str):
        super().__init__(scrubbed_message, status_code=503, error_type="api_error")
        self.provider_type = provider_type

    def to_anthropic_format(self) -> dict:
        """Return the client-facing error: the provider type and the reason code only."""
        return {
            "type": "error",
            "error": {
                "type": self.error_type,
                "message": f"provider {self.provider_type}: {UNBOOTABLE_REASON}",
            },
        }


class AuthenticationError(ProviderError):
    """Raised when API key is invalid or missing."""

    def __init__(self, message: str, raw_error: Any = None):
        super().__init__(
            message,
            status_code=401,
            error_type="authentication_error",
            raw_error=raw_error,
        )


class InvalidRequestError(ProviderError):
    """Raised when the request parameters are invalid."""

    def __init__(self, message: str, raw_error: Any = None):
        super().__init__(
            message,
            status_code=400,
            error_type="invalid_request_error",
            raw_error=raw_error,
        )


class RateLimitError(ProviderError):
    """Raised when rate limit is exceeded."""

    def __init__(self, message: str, raw_error: Any = None):
        super().__init__(
            message,
            status_code=429,
            error_type="rate_limit_error",
            raw_error=raw_error,
        )


class OverloadedError(ProviderError):
    """Raised when the provider is overloaded."""

    def __init__(self, message: str, raw_error: Any = None):
        super().__init__(
            message,
            status_code=529,
            error_type="overloaded_error",
            raw_error=raw_error,
        )


class BillingError(ProviderError):
    """Raised when the provider refuses to serve because the account cannot pay.

    Anthropic answers a request from an account without credits with HTTP
    400 ``invalid_request_error`` ("Your credit balance is too low to access
    the Anthropic API"). The status says the request is malformed; the
    message says the account is out of credits, which every request to the
    provider will hit. It is mapped to a 402 ``billing_error`` so the
    failover dispatcher strikes the breaker as it does for a 402, instead of
    sparing it as a rejected request (SP-REVIEW-SURVIVES-TRANSPORT-FAILURES
    D12).
    """

    def __init__(self, message: str, raw_error: Any = None):
        super().__init__(
            message,
            status_code=402,
            error_type="billing_error",
            raw_error=raw_error,
        )


class APIError(ProviderError):
    """Raised when the provider returns a generic API error."""

    def __init__(self, message: str, status_code: int = 500, raw_error: Any = None):
        super().__init__(
            message,
            status_code=status_code,
            error_type="api_error",
            raw_error=raw_error,
        )


class UpstreamStatusError(ProviderError):
    """A recovered-status-only error rebuilt on the dispatcher side of the wire.

    The HTTP transports (``openai_compat.py``, ``anthropic_messages.py``)
    already map the real upstream exception via
    :func:`repoach.llm_proxy.providers.error_mapping.map_error` and thread
    its ``status_code`` onto the terminal SSE ``message_delta`` before
    degrading to an in-band error event (SP-BREAKER-LIVE-REASONS); by the
    time the chain-failover dispatcher inspects the drained stream, the
    original exception object itself is gone. This type lets
    ``_classify_failover_reason`` recover the same failover vocabulary a
    live raised exception would have produced from just that recovered
    integer, without re-deriving it from unstructured SSE text.
    """

    def __init__(self, status_code: int):
        super().__init__(
            f"Upstream request failed with HTTP {status_code}.",
            status_code=status_code,
            error_type="upstream_status_error",
        )


class OutputCapExceededError(ProviderError):
    """The model's reply outgrew the output cap it was given: the request's shape, not the network.

    SP-REVIEW-SURVIVES-TRANSPORT-FAILURES D6. On 2026-11-04 the Sentinel's
    ``claude -p`` call on #288 (a 118 857-character prompt) spent four
    replies of 4 096 thinking tokens each and exited 1 with ``"error":
    "max_output_tokens"``: ``Claude's response exceeded the 4096 output
    token maximum``. The same request fails the same way, so the
    candidate is not tripped and the caller is told not to repeat it.
    """

    def __init__(self, message: str, raw_error: Any = None):
        super().__init__(
            message,
            status_code=422,
            error_type="output_cap_exceeded",
            raw_error=raw_error,
        )


class SubscriptionLimitError(ProviderError):
    """The ``claude`` CLI answered that the subscription's usage window ran out.

    SP-SUBSCRIPTION-LIMIT-IS-NAMED. Not a fault of the ref that answered:
    every ``claude_code`` ref is held until ``limit.until`` and released
    then, never quarantined. ``limit`` is the parsed
    :class:`~repoach.llm_proxy.providers.claude_code.usage_limit.UsageLimit`;
    ``until`` is when the hold lifts as the D4 sentence names it
    (``until 15:00 CET (the CLI's own answer)``), worded by the CLI client
    that raised the error, so this module imports ``UsageLimit`` only for
    type checking.
    """

    def __init__(self, message: str, *, limit: UsageLimit, until: str, raw_error: Any = None):
        super().__init__(
            message,
            status_code=429,
            error_type="subscription_exhausted",
            raw_error=raw_error,
        )
        self.limit = limit
        self.until = until
        self.resets_at: datetime | None = limit.resets_at
        self.ttl_s: float = limit.ttl_s

    def sentence(self, *, provider: str, tail: str) -> str:
        """Return the D4 sentence naming ``provider`` and when its hold lifts, ending with ``tail``."""
        return f"subscription exhausted on {provider} {self.until}; {tail}"


class UnknownProviderTypeError(ValueError):
    """Raised when ``provider_id`` is not registered in the provider map."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
