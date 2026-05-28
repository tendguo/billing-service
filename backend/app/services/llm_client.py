from dataclasses import dataclass
from typing import Any

import httpx

from app.core.config import get_settings
from app.core.exceptions import BillingError, ValidationError


@dataclass
class LLMChatResult:
    assistant_message: str
    input_tokens: int
    output_tokens: int
    provider_raw_usage: dict[str, Any] | None


class LLMClient:
    def __init__(self) -> None:
        self.settings = get_settings()

    def create_chat_completion(self, *, model_name: str, messages: list[dict[str, str]]) -> LLMChatResult:
        if not self.settings.llm_api_key:
            raise ValidationError("LLM_API_KEY is not configured", code="llm_api_key_not_configured")
        if not self.settings.llm_api_base_url:
            raise ValidationError("LLM_API_BASE_URL is not configured", code="llm_api_base_url_not_configured")

        payload = {
            "model": self.settings.llm_provider_model_name or model_name,
            "messages": messages,
            "stream": False,
        }
        url = f"{self.settings.llm_api_base_url.rstrip('/')}/chat/completions"
        try:
            response = httpx.post(
                url,
                json=payload,
                headers={
                    "Authorization": f"Bearer {self.settings.llm_api_key}",
                    "Content-Type": "application/json",
                },
                timeout=self.settings.llm_timeout_seconds,
            )
            response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            raise BillingError(
                f"llm request failed with status {exc.response.status_code}",
                code="llm_request_failed",
            ) from exc
        except httpx.HTTPError as exc:
            raise BillingError("llm request failed", code="llm_request_failed") from exc

        data = response.json()
        usage = data.get("usage")
        if not isinstance(usage, dict):
            raise BillingError("llm response missing usage", code="llm_usage_missing")

        choices = data.get("choices")
        if not isinstance(choices, list) or not choices:
            raise BillingError("llm response missing choices", code="llm_response_invalid")
        first_choice = choices[0]
        message = first_choice.get("message") if isinstance(first_choice, dict) else None
        content = message.get("content") if isinstance(message, dict) else None
        assistant_message = self._extract_text(content)

        input_tokens = int(usage.get("prompt_tokens") or usage.get("input_tokens") or 0)
        output_tokens = int(usage.get("completion_tokens") or usage.get("output_tokens") or 0)

        return LLMChatResult(
            assistant_message=assistant_message,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            provider_raw_usage={
                "id": data.get("id"),
                "model": data.get("model"),
                "usage": usage,
                "finish_reason": first_choice.get("finish_reason") if isinstance(first_choice, dict) else None,
            },
        )

    def _extract_text(self, content: Any) -> str:
        if isinstance(content, str):
            return content
        if isinstance(content, list):
            parts: list[str] = []
            for item in content:
                if isinstance(item, dict) and isinstance(item.get("text"), str):
                    parts.append(item["text"])
            return "\n".join(parts)
        return ""
