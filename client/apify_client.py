"""Stateless HTTPS client for everlasting_card Apify Standby REST & Batch APIs."""

from __future__ import annotations

import json
from typing import Any, Dict, List, Optional

import requests

APIFY_USERNAME = "everlasting_card"
STANDBY_PREFIX = "everlasting-card"
APIFY_API_BASE = "https://api.apify.com/v2"

ACTOR_ENDPOINTS: Dict[str, Dict[str, str]] = {
    "ats": {
        "slug": "ats-hiring-intent-mcp",
        "standby_base": f"https://{STANDBY_PREFIX}--ats-hiring-intent-mcp.apify.actor",
    },
    "appstore": {
        "slug": "appstore-reviews-mcp",
        "standby_base": f"https://{STANDBY_PREFIX}--appstore-reviews-mcp.apify.actor",
    },
    "domain": {
        "slug": "domain-techstack-rdap-mcp",
        "standby_base": f"https://{STANDBY_PREFIX}--domain-techstack-rdap-mcp.apify.actor",
    },
    "pdf": {
        "slug": "pdf-to-markdown-tables-mcp",
        "standby_base": f"https://{STANDBY_PREFIX}--pdf-to-markdown-tables-mcp.apify.actor",
    },
    "contacts": {
        "slug": "website-contact-schema-jsonld-mcp",
        "standby_base": f"https://{STANDBY_PREFIX}--website-contact-schema-jsonld-mcp.apify.actor",
    },
}


class ApifyApiError(RuntimeError):
    """Sanitized runtime error raised on Apify HTTP or authentication failure."""


def parse_csv(value: Any) -> List[str]:
    if value is None:
        return []
    if isinstance(value, list):
        return [str(x).strip() for x in value if str(x).strip()]
    return [part.strip() for part in str(value).split(",") if part.strip()]


def parse_bool(value: Any, default: bool = False) -> bool:
    if value is None or value == "":
        return default
    if isinstance(value, bool):
        return value
    s = str(value).strip().lower()
    if s in {"true", "1", "yes", "on"}:
        return True
    if s in {"false", "0", "no", "off"}:
        return False
    return default


def parse_int(value: Any, default: int, min_val: int, max_val: int) -> int:
    if value is None or value == "":
        return default
    try:
        parsed = int(float(value))
    except (TypeError, ValueError):
        return default
    return max(min_val, min(max_val, parsed))


class ApifyIntelligenceClient:
    """Thin pure-HTTP client calling everlasting_card Standby REST & Batch endpoints."""

    def __init__(
        self,
        api_token: str,
        session: Optional[requests.Session] = None,
        timeout: int = 45,
    ) -> None:
        token = (api_token or "").strip()
        if not token:
            raise ApifyApiError(
                "Missing Apify API token. Configure apify_api_token in plugin credentials "
                "(Free Apify plan includes $5/mo credits, no credit card required: "
                "https://console.apify.com/settings/integrations)."
            )
        self._token = token
        self._session = session or requests.Session()
        self._timeout = timeout

    def _headers(self, json_body: bool = False) -> Dict[str, str]:
        headers = {
            "Authorization": f"Bearer {self._token}",
            "Accept": "application/json",
            "User-Agent": "dify-plugin-everlasting-data-mcp-suite/0.2.1",
        }
        if json_body:
            headers["Content-Type"] = "application/json"
        return headers

    def _request_json(
        self,
        method: str,
        url: str,
        params: Optional[Dict[str, Any]] = None,
        json_payload: Optional[Dict[str, Any]] = None,
        timeout: Optional[int] = None,
    ) -> Any:
        clean_params = {k: v for k, v in (params or {}).items() if v is not None and v != ""}
        try:
            response = self._session.request(
                method=method,
                url=url,
                headers=self._headers(json_body=json_payload is not None),
                params=clean_params or None,
                json=json_payload,
                timeout=timeout or self._timeout,
            )
        except requests.RequestException as exc:
            raise ApifyApiError(f"Network error contacting Apify endpoint: {exc}") from None

        if response.status_code in (401, 403):
            raise ApifyApiError(
                "Apify authentication failed (HTTP 401/403). Verify or create a free Apify API token "
                "($5/mo free credits, no credit card required) at "
                "https://console.apify.com/settings/integrations."
            )
        if response.status_code >= 400:
            snippet = (response.text or "")[:300].strip()
            raise ApifyApiError(f"Apify API returned HTTP {response.status_code}: {snippet}")

        try:
            return response.json()
        except ValueError:
            raise ApifyApiError("Apify API returned non-JSON response payload.") from None

    def validate_token(self) -> None:
        """Validate token with zero PPE cost via /v2/users/me (fallback to Standby /health)."""
        try:
            self._request_json("GET", f"{APIFY_API_BASE}/users/me", timeout=15)
            return
        except ApifyApiError:
            # Fallback for actor-scoped or x402 prepaid tokens: free /health check
            health_url = f"{ACTOR_ENDPOINTS['ats']['standby_base']}/health"
            self._request_json("GET", health_url, timeout=15)

    def standby_get(self, actor_key: str, path: str, params: Optional[Dict[str, Any]] = None) -> Any:
        base = ACTOR_ENDPOINTS[actor_key]["standby_base"]
        clean_path = path if path.startswith("/") else f"/{path}"
        return self._request_json("GET", f"{base}{clean_path}", params=params)

    def standby_post(self, actor_key: str, path: str, payload: Dict[str, Any]) -> Any:
        base = ACTOR_ENDPOINTS[actor_key]["standby_base"]
        clean_path = path if path.startswith("/") else f"/{path}"
        return self._request_json("POST", f"{base}{clean_path}", json_payload=payload, timeout=60)

    def batch_run_sync(
        self,
        actor_key: str,
        actor_input: Dict[str, Any],
        memory_mbytes: int = 256,
        timeout_secs: int = 60,
    ) -> Any:
        """Invoke Apify v2 synchronous dataset endpoint using exact tilde '~' actor identifier."""
        slug = ACTOR_ENDPOINTS[actor_key]["slug"]
        url = f"{APIFY_API_BASE}/acts/{APIFY_USERNAME}~{slug}/run-sync-get-dataset-items"
        return self._request_json(
            "POST",
            url,
            params={"memory": memory_mbytes, "timeout": timeout_secs},
            json_payload=actor_input,
            timeout=timeout_secs + 15,
        )

    @staticmethod
    def format_compact_summary(title: str, payload: Any, max_chars: int = 3500) -> str:
        serialized = json.dumps(payload, indent=2, ensure_ascii=False)
        if len(serialized) > max_chars:
            serialized = serialized[:max_chars] + "\n... (truncated; see structured JSON output)"
        return f"{title}\n\n```json\n{serialized}\n```"
