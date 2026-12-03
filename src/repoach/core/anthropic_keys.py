"""What an Anthropic key's kind needs, shared by the client providers and the gateway (SP-ANTHROPIC-BUDGET-GUARD D6).

A key beginning with :data:`USER_KEY_PREFIX` is user-level.  When
:data:`WORKSPACE_ID_VAR` is set its calls carry ``anthropic-workspace-id``;
when it is not, the key is still used and its calls are sent without the
header (amendment 0.11: on 2026-12-02 a user-level key without the header
passed authentication on ``POST /v1/messages``).  ``repoach doctor`` warns
with :data:`USER_KEY_WARNING`, which names the kind and never a character
of the key.  :mod:`repoach.providers.budget` (the direct provider,
``repoach doctor``) and the gateway's provider registry
(:mod:`repoach.llm_proxy.providers.registry`) both import them from this
neutral module, so neither depends on the other and the two cannot say
different things.
"""

from __future__ import annotations

USER_KEY_PREFIX = "sk-ant-usr"
"""Prefix of a user-level Anthropic key, sent with ``anthropic-workspace-id`` when one is set."""

WORKSPACE_KEY_PREFIX = "sk-ant-api"
"""Prefix of a workspace Anthropic key, usable as is."""

WORKSPACE_ID_VAR = "REPOACH_ANTHROPIC_WORKSPACE_ID"
"""The workspace id a user-level key is sent with."""

USER_KEY_WARNING = (
    f"anthropic key is user-level and {WORKSPACE_ID_VAR} is unset: it is sent without "
    "the anthropic-workspace-id header (accepted by the API on 2026-12-02); "
    "set the id if the API asks for it"
)
"""What ``repoach doctor`` warns about a user-level key without a workspace id (D6, amendment 0.11)."""

__all__ = ["USER_KEY_PREFIX", "USER_KEY_WARNING", "WORKSPACE_ID_VAR", "WORKSPACE_KEY_PREFIX"]
