"""
App Settings
============

Shared runtime objects for the platform.

Thaumelan runs every model through OpenCode Go (OpenAI-compatible API).
Set OPENCODE_API_KEY in the deployment environment. Override the endpoint
or model ids with OPENCODE_BASE_URL, DEFAULT_MODEL_ID and SUPER_AGENT_MODEL_ID.
"""

from os import getenv

from agno.models.openai.like import OpenAILike

OPENCODE_BASE_URL = getenv("OPENCODE_BASE_URL", "https://opencode.ai/zen/go/v1")


def _opencode_model(model_id: str) -> OpenAILike:
    return OpenAILike(
        id=model_id,
        api_key=getenv("OPENCODE_API_KEY"),
        base_url=OPENCODE_BASE_URL,
    )


def default_model() -> OpenAILike:
    """Fresh model instance per agent — avoids shared-state footguns."""
    return _opencode_model(getenv("DEFAULT_MODEL_ID", "deepseek-v4.1-flash"))


def super_agent_model() -> OpenAILike:
    """Model for Super Agent and CompanyOS."""
    return _opencode_model(getenv("SUPER_AGENT_MODEL_ID", "deepseek-v4-pro"))
