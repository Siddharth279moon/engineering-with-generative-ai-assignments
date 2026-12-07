from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from typing import Any


class OllamaError(RuntimeError):
    pass


class OllamaClient:
    def __init__(self, base_url: str = "http://127.0.0.1:11434", timeout: int = 300):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def request(self, method: str, endpoint: str, payload: dict | None = None) -> dict:
        data = None if payload is None else json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(
            f"{self.base_url}{endpoint}",
            data=data,
            method=method,
            headers={"Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise OllamaError(f"Ollama HTTP {exc.code}: {detail}") from exc
        except (urllib.error.URLError, TimeoutError) as exc:
            raise OllamaError(f"cannot reach Ollama at {self.base_url}: {exc}") from exc

    def tags(self) -> dict:
        return self.request("GET", "/api/tags")

    def show(self, model: str) -> dict:
        return self.request("POST", "/api/show", {"model": model})

    def generate(self, payload: dict, retries: int = 2) -> tuple[dict, int]:
        for attempt in range(retries + 1):
            try:
                return self.request("POST", "/api/generate", payload), attempt
            except OllamaError:
                if attempt == retries:
                    raise
                time.sleep(1.5 * (attempt + 1))
        raise AssertionError("unreachable")

