from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutureTimeoutError
from typing import Any

from app.config import (
    AI_GENERATION_TIMEOUT_SECONDS,
    CEREBRAS_API_KEYS,
    CEREBRAS_FALLBACK_MODEL,
    CEREBRAS_PRIMARY_MODEL,
)

try:
    from langchain_cerebras import ChatCerebras
    from langchain_core.messages import HumanMessage, SystemMessage
except ImportError:  # pragma: no cover - dependency installed at runtime
    ChatCerebras = None
    HumanMessage = None
    SystemMessage = None


def _build_messages(system_prompt: str, user_prompt: str) -> list[Any]:
    """Build LangChain chat messages."""
    if SystemMessage is None or HumanMessage is None:
        return []
    return [
        SystemMessage(content=system_prompt),
        HumanMessage(content=user_prompt),
    ]


def _invoke_with_timeout(llm: Any, messages: list[Any], timeout_seconds: float) -> Any:
    """Invoke the model with a hard timeout shorter than the gateway timeout."""
    with ThreadPoolExecutor(max_workers=1) as executor:
        future = executor.submit(llm.invoke, messages)
        return future.result(timeout=timeout_seconds)


def generate_answer(system_prompt: str, user_prompt: str) -> dict[str, Any]:
    """Generate an answer using Cerebras with fallback."""
    if not CEREBRAS_API_KEYS or ChatCerebras is None:
        return {
            "content": "",
            "model_used": "",
            "fallback_used": False,
            "generated": False,
        }

    messages = _build_messages(system_prompt, user_prompt)
    models = [
        (CEREBRAS_PRIMARY_MODEL, False),
        (CEREBRAS_FALLBACK_MODEL, True),
    ]

    last_error = ""
    for api_key in CEREBRAS_API_KEYS:
        for model_name, fallback_used in models:
            if not model_name:
                continue
            try:
                llm = ChatCerebras(
                    api_key=api_key,
                    model=model_name,
                    temperature=0.2,
                )
                response = _invoke_with_timeout(
                    llm,
                    messages,
                    AI_GENERATION_TIMEOUT_SECONDS,
                )
                content = getattr(response, "content", "")
                if isinstance(content, list):
                    content = "\n".join(str(part) for part in content)
                return {
                    "content": str(content).strip(),
                    "model_used": model_name,
                    "fallback_used": fallback_used,
                    "generated": True,
                }
            except FutureTimeoutError:
                last_error = (
                    f"Generation timed out after {AI_GENERATION_TIMEOUT_SECONDS:.1f} seconds"
                )
            except Exception as exc:  # pragma: no cover - network/runtime dependent
                last_error = str(exc)

    return {
        "content": "",
        "model_used": "",
        "fallback_used": True,
        "generated": False,
        "error": last_error,
    }
