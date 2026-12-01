"""What an Anthropic key's kind needs, shared by the client providers and the gateway (SP-ANTHROPIC-BUDGET-GUARD D6).

A key beginning with :data:`USER_KEY_PREFIX` is user-level and needs
``anthropic-workspace-id``; without :data:`WORKSPACE_ID_VAR` it is
refused with :data:`USER_KEY_MESSAGE`, which names the kind and never a
character of the key.  :mod:`repoach.providers.budget` (the direct
provider, ``repoach doctor``) and the gateway's provider registry
(:mod:`repoach.llm_proxy.providers.registry`) both import them from this
neutral module, so neither depends on the other and the two cannot say
different things.
"""

from __future__ import annotations

USER_KEY_PREFIX = "sk-ant-usr"
"""Prefix of a user-level Anthropic key, which needs ``anthropic-workspace-id``."""

WORKSPACE_KEY_PREFIX = "sk-ant-api"
"""Prefix of a workspace Anthropic key, usable as is."""

WORKSPACE_ID_VAR = "REPOACH_ANTHROPIC_WORKSPACE_ID"
"""The workspace id a user-level key is sent with."""

USER_KEY_MESSAGE = f"anthropic key is user-level: set {WORKSPACE_ID_VAR} or use a workspace key"
"""What ``repoach doctor``, the direct provider and the gateway say about a user-level key without a workspace id."""

__all__ = ["USER_KEY_MESSAGE", "USER_KEY_PREFIX", "WORKSPACE_ID_VAR", "WORKSPACE_KEY_PREFIX"]
