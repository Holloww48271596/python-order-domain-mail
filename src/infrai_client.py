import json
import os
import time
import urllib.error
import urllib.request
from typing import Any


class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: Any, status: int):
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.status = status
        self.detail = detail


class InfraiClient:
    base_url = "https://api.infrai.cc"

    def __init__(self, api_key: str | None = None):
        self.api_key = api_key or os.environ.get("INFRAI_API_KEY")
        if not self.api_key:
            raise ValueError("INFRAI_API_KEY is required")

    def _request(self, method: str, path: str, payload: dict[str, Any] | None = None, extra_headers: dict[str, str] | None = None) -> dict[str, Any]:
        body = None if payload is None else json.dumps(payload).encode("utf-8")
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        headers.update(extra_headers or {})
        for attempt in range(4):
            request = urllib.request.Request(self.base_url + path, data=body, headers=headers, method=method)
            try:
                with urllib.request.urlopen(request, timeout=20) as response:
                    status = response.status
                    envelope = json.loads(response.read().decode("utf-8"))
                    return self._decode(envelope, status)
            except urllib.error.HTTPError as error:
                raw = error.read().decode("utf-8")
                try:
                    envelope = json.loads(raw)
                except json.JSONDecodeError:
                    envelope = {"ok": False, "error": {"code": "HTTP_ERROR", "detail": raw}}
                if error.code == 429 and attempt < 3:
                    delay = float(error.headers.get("Retry-After", 2 ** attempt))
                    time.sleep(delay)
                    continue
                return self._decode(envelope, error.code)
            except urllib.error.URLError as error:
                if attempt == 3:
                    raise RuntimeError(f"transport error: {error.reason}") from error
                time.sleep(2 ** attempt)
        raise RuntimeError("request failed")

    @staticmethod
    def _decode(envelope: dict[str, Any], status: int) -> dict[str, Any]:
        if not envelope.get("ok"):
            error = envelope.get("error") or {}
            raise InfraiError(str(error.get("code", "REQUEST_FAILED")), error, status)
        return envelope.get("data") or {}

    def send_email(self, to: str, subject: str, html: str, request_key: str) -> dict[str, Any]:
        return self._request("POST", "/v1/email/send", {"to": to, "subject": subject, "html": html}, {"Idempotency-Key": request_key})

    def verify_domain(self, domain: str) -> dict[str, Any]:
        return self._request("POST", "/v1/email/domain/verify", {"domain": domain})
