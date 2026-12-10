"""
App Settings
============

Shared runtime objects for the platform.

Thaumelan runs every model through OpenCode Go (OpenAI-compatible API).
Set OPENCODE_API_KEY in the deployment environment. Override the endpoint
or model ids with OPENCODE_BASE_URL, DEFAULT_MODEL_ID and SUPER_AGENT_MODEL_ID.
"""

from dataclasses import dataclass, field
from os import getenv
from typing import Any
from uuid import uuid4

from agno.models.openai.like import OpenAILike

OPENCODE_BASE_URL = getenv("OPENCODE_BASE_URL", "https://opencode.ai/zen/go/v1")


@dataclass
class OpenCodeGo(OpenAILike):
    """OpenAI-compatible model that sends OpenCode Go's per-conversation session header.

    OpenCode Go refuses chat requests without ``x-opencode-session``. The header carries the
    AgentOS session id, so every turn of one conversation shares it; a run without a session
    falls back to its run id, and a call with neither to one id per model instance.
    """

    name: str = "OpenCodeGo"
    provider: str = "OpenCode"
    _fallback_session: str = field(default_factory=lambda: uuid4().hex, repr=False)

    def get_request_params(self, *args: Any, **kwargs: Any) -> dict[str, Any]:
        params = super().get_request_params(*args, **kwargs)
        run = kwargs.get("run_response")
        session = getattr(run, "session_id", None) or getattr(run, "run_id", None) or self._fallback_session
        params["extra_headers"] = {**(params.get("extra_headers") or {}), "x-opencode-session": str(session)}
        return params


def _opencode_model(model_id: str) -> OpenCodeGo:
    return OpenCodeGo(
        id=model_id,
        api_key=getenv("OPENCODE_API_KEY"),
        base_url=OPENCODE_BASE_URL,
    )


def default_model() -> OpenCodeGo:
    """Fresh model instance per agent — avoids shared-state footguns."""
    return _opencode_model(getenv("DEFAULT_MODEL_ID", "deepseek-v4.1-flash"))


def super_agent_model() -> OpenCodeGo:
    """Model for Super Agent and CompanyOS."""
    return _opencode_model(getenv("SUPER_AGENT_MODEL_ID", "deepseek-v4-pro"))
