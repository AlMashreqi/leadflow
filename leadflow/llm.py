import json
import math
import os
import re
import time
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

from pydantic import ValidationError

from .guardrails import mask
from .models import Extraction, ExtractionV4

DEFAULT_MODEL = "qwen/qwen4-35b-a3b"
DEFAULT_BASE_URL = "https://openrouter.ai/api/v1"
PROMPT_DIR = Path(__file__).parent / "prompts"
OPEN_WEIGHT_MODELS = {
    DEFAULT_MODEL, "liquid/lfm-3-1.7b", "qwen/qwen3.5-9b", "qwen3:1.7b",
    "z-ai/glm-5.3-flash", "z-ai/glm-5.3", "deepseek/deepseek-v4.1-flash",
}
PROMPT_VERSIONS = {path.stem for path in PROMPT_DIR.glob("extract_*.txt") if path.is_file()}
MAX_REQUESTS = 4
_MANDATORY_REASONING: set[tuple[str, str]] = set()


def provider_message(response) -> str:
    if isinstance(response, str):
        return response
    if not isinstance(response, dict):
        return ""
    error = response.get("error", response)
    if isinstance(error, str):
        return error
    if not isinstance(error, dict):
        return ""
    message = error.get("message")
    metadata = error.get("metadata")
    raw = metadata.get("raw") if isinstance(metadata, dict) else None
    if isinstance(raw, str) and (not message or message == "Provider returned error"):
        try:
            upstream = json.loads(raw)
        except ValueError:
            upstream = raw
        if isinstance(upstream, dict):
            upstream = upstream.get("error", upstream)
            upstream = upstream.get("message") if isinstance(upstream, dict) else upstream
        if isinstance(upstream, str) and upstream.strip():
            return upstream
    return message if isinstance(message, str) else ""


class LLM:
    def __init__(self, model=None, prompt_version=None, base_url=None, api_key=None, timeout=None):
        self.model = model or os.getenv("LLM_MODEL") or DEFAULT_MODEL
        self.prompt_version = prompt_version or os.getenv("PROMPT_VERSION") or "extract_v3"
        if self.model not in OPEN_WEIGHT_MODELS:
            raise ValueError("LLM_MODEL must be a supported open-weight model")
        if self.prompt_version not in PROMPT_VERSIONS:
            raise ValueError("Unknown prompt version")
        self.prompt = (PROMPT_DIR / f"{self.prompt_version}.txt").read_text()
        version = re.match(r"extract_v(\d+)", self.prompt_version)
        self.extraction_schema = ExtractionV4 if version and int(version[1]) >= 4 else Extraction
        self.base_url = (base_url or os.getenv("LLM_BASE_URL") or DEFAULT_BASE_URL).rstrip("/")
        self.openrouter = urlsplit(self.base_url).hostname == "openrouter.ai"
        if api_key is None:
            key_var = "OPENROUTER_API_KEY" if self.openrouter else "LLM_API_KEY"
            api_key = os.getenv(key_var)
        if self.openrouter and urlsplit(self.base_url).scheme != "https":
            raise ValueError("OpenRouter requires HTTPS")
        self.api_key = api_key
        self.timeout = timeout if timeout is not None else float(os.getenv("LLM_TIMEOUT", "30"))
        self.max_tokens = int(os.getenv("LLM_MAX_TOKENS", "2048"))
        self.reasoning = os.getenv("LLM_REASONING") == "on"

    def extract(self, transcript: str) -> tuple[Extraction | None, dict]:
        start = time.perf_counter()
        deadline = start + self.timeout
        meta = {
            "model": self.model, "prompt_version": self.prompt_version, "attempts": 0,
            "repairs": 0, "latency_ms": 0, "cost_usd": None,
            "tokens": dict.fromkeys(("prompt_tokens", "completion_tokens", "total_tokens")),
            "raw_outputs": [], "repair_errors": [], "request_settings": [], "error": None,
        }
        usage_totals = dict.fromkeys(("cost", *meta["tokens"]), 0)
        unknown_usage = set()
        received_usage = False
        transcript = re.sub(r"</lead_message>", "&lt;/lead_message&gt;", transcript, flags=re.I)
        messages = [
            {"role": "system", "content": self.prompt},
            {"role": "user", "content": f"<lead_message>\n{transcript}\n</lead_message>"},
        ]
        body = {
            "model": self.model, "messages": messages, "temperature": 0, "max_tokens": self.max_tokens,
            "response_format": {"type": "json_schema", "json_schema": {
                "name": "lead_extraction", "strict": True, "schema": self.extraction_schema.model_json_schema(),
            }},
        }
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        if self.openrouter:
            body["usage"] = {"include": True}
            if not self.reasoning:
                body["reasoning"] = {"enabled": False}

        extraction = None
        if self.openrouter and not self.api_key:
            meta["error"] = "OPENROUTER_API_KEY is missing"
        else:
            for repair in range(3):
                raw = ""
                hit_token_limit = False
                got_response = False
                try:
                    response = self._request(body, headers, meta, deadline)
                    got_response = True
                    usage = response.get("usage")
                    if usage is None:
                        usage = {}
                    if not isinstance(usage, dict):
                        unknown_usage.update(usage_totals)
                        raise ValueError("Invalid usage")
                    for key in usage_totals:
                        value = usage.get(key)
                        if value is None:
                            unknown_usage.add(key)
                        elif (type(value) is int or (key == "cost" and type(value) is float)) and math.isfinite(value) and value >= 0:
                            usage_totals[key] += value
                        else:
                            unknown_usage.update(usage_totals)
                            raise ValueError("Invalid usage value")
                    received_usage = True
                    choice = response["choices"][0]
                    if not isinstance(choice, dict):
                        raise ValueError("Expected a completion choice")
                    hit_token_limit = choice.get("finish_reason") == "length"
                    content = choice["message"]["content"]
                    if not isinstance(content, str):
                        raise ValueError("Expected text in completion content")
                    raw = content.replace(self.api_key, "[secret]") if self.api_key else content
                    data = re.sub(r"\A```(?:json)?\s*|\s*```\Z", "", raw.strip(), flags=re.I)
                    parsed = self.extraction_schema.model_validate(json.loads(data))
                    extraction = parsed.to_extraction() if isinstance(parsed, ExtractionV4) else parsed
                except (OSError, HTTPException) as exc:
                    if isinstance(exc, HTTPError):
                        meta["error"] = f"HTTP {exc.code}" + (f": {exc.msg}" if exc.msg else "")
                        meta["error"] = meta["error"][:200]
                    else:
                        meta["error"] = type(exc).__name__
                    break
                except (ValueError, KeyError, IndexError, TypeError, OverflowError) as exc:
                    if not got_response:
                        unknown_usage.update(usage_totals)
                    if hit_token_limit:
                        detail = "Completion reached the token limit"
                    elif isinstance(exc, ValidationError):
                        detail = str(exc.errors(include_input=False, include_context=False, include_url=False))
                    elif isinstance(exc, json.JSONDecodeError):
                        detail = exc.msg
                    else:
                        detail = "Malformed completion response"
                    if self.api_key:
                        detail = detail.replace(self.api_key, "[secret]")
                    meta["error"] = detail
                    meta["raw_outputs"].append(raw)
                    if repair == 2 or meta["attempts"] >= MAX_REQUESTS or time.perf_counter() >= deadline:
                        break
                    meta["repairs"] += 1
                    meta["repair_errors"].append(mask(detail)[:200])
                    messages.extend([
                        {"role": "assistant", "content": raw},
                        {"role": "user", "content": f"Invalid: {detail}. Return only corrected JSON."},
                    ])
                else:
                    meta["raw_outputs"].append(raw)
                    meta["error"] = None
                    break
        if received_usage:
            meta["cost_usd"] = None if "cost" in unknown_usage else usage_totals["cost"]
            meta["tokens"] = {key: None if key in unknown_usage else usage_totals[key] for key in meta["tokens"]}
        meta["latency_ms"] = round((time.perf_counter() - start) * 1000, 2)
        return extraction, meta

    def _request(self, body: dict, headers: dict, meta: dict, deadline: float) -> dict:
        model_key = (self.base_url, self.model)
        attempt = 0
        while True:
            remaining = deadline - time.perf_counter()
            if remaining <= 0 or meta["attempts"] >= MAX_REQUESTS:
                raise TimeoutError("Extraction request budget exhausted")
            outgoing = body
            if model_key in _MANDATORY_REASONING:
                outgoing = {key: value for key, value in body.items() if key != "reasoning"}
                outgoing["max_tokens"] = max(body["max_tokens"], 8192)
            request = Request(
                f"{self.base_url}/chat/completions", json.dumps(outgoing).encode(), headers,
            )
            settings = {"max_tokens": outgoing["max_tokens"], "reasoning": outgoing.get("reasoning")}
            if settings not in meta["request_settings"]:
                meta["request_settings"].append(settings)
            meta["attempts"] += 1
            try:
                with urlopen(request, timeout=remaining) as response:
                    result = json.load(response)
                if time.perf_counter() >= deadline:
                    raise TimeoutError("Extraction deadline reached")
                if not isinstance(result, dict):
                    raise ValueError("Expected a completion object")
                if isinstance(result.get("error"), dict):
                    code = result["error"].get("code")
                    if isinstance(code, int):
                        raise HTTPError(request.full_url, code, provider_message(result), {}, None)
                return result
            except HTTPError as exc:
                detail = exc.msg or ""
                try:
                    if exc.fp is not None:
                        text = exc.read(16_384).decode("utf-8", errors="replace")
                        try:
                            payload = json.loads(text)
                        except ValueError:
                            payload = text
                        detail = provider_message(payload) or detail
                except (OSError, HTTPException):
                    pass
                finally:
                    exc.close()
                detail = " ".join(detail.split())
                if exc.code == 400 and "reasoning" in outgoing and re.search(
                    r"\breasoning\s+is\s+mandatory\b", detail, flags=re.I,
                ):
                    _MANDATORY_REASONING.add(model_key)
                    continue
                if meta["attempts"] >= MAX_REQUESTS or not (exc.code == 429 or 500 <= exc.code <= 599):
                    if self.api_key:
                        detail = detail.replace(self.api_key, "[secret]")
                    raise HTTPError(request.full_url, exc.code, mask(detail)[:200], {}, None) from None
            except (OSError, HTTPException):
                if meta["attempts"] >= MAX_REQUESTS:
                    raise
            delay = 2**attempt
            if delay >= deadline - time.perf_counter():
                raise TimeoutError("Extraction deadline reached") from None
            time.sleep(delay)
            attempt += 1
