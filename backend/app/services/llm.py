import json
import re
from typing import Any, Dict, Optional

from app.config import get_settings


class LLMService:
    def __init__(self) -> None:
        self.settings = get_settings()

    @property
    def provider(self) -> str:
        return self.settings.resolved_ai_provider

    @property
    def is_live_llm(self) -> bool:
        return self.provider in ("gemini", "openai")

    def generate_text(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.2,
    ) -> Optional[str]:
        provider = self.provider
        if provider == "gemini" and self.settings.google_api_key:
            try:
                from google import genai
                from google.genai import types

                client = genai.Client(api_key=self.settings.google_api_key)
                resp = client.models.generate_content(
                    model=self.settings.gemini_chat_model,
                    contents=user_prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=system_prompt,
                        temperature=temperature,
                    ),
                )
                if resp.text:
                    return resp.text.strip()
            except Exception as exc:
                print(f"[LLMService] Gemini fallback triggered: {exc}")

        if provider == "openai" and self.settings.openai_api_key:
            try:
                from openai import OpenAI

                client = OpenAI(api_key=self.settings.openai_api_key)
                resp = client.chat.completions.create(
                    model=self.settings.openai_chat_model,
                    temperature=temperature,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                )
                content = resp.choices[0].message.content
                if content:
                    return content.strip()
            except Exception as exc:
                print(f"[LLMService] OpenAI fallback triggered: {exc}")

        return None

    def generate_json(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.1,
    ) -> Optional[Dict[str, Any]]:
        raw = self.generate_text(
            system_prompt=system_prompt + "\nReturn ONLY valid JSON with no markdown fences.",
            user_prompt=user_prompt,
            temperature=temperature,
        )
        if not raw:
            return None
        cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip(), flags=re.IGNORECASE)
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            match = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
            if match:
                try:
                    return json.loads(match.group(0))
                except json.JSONDecodeError:
                    return None
        return None


llm_service = LLMService()
