from typing import Any

from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError

from client import ApifyApiError, ApifyIntelligenceClient


class EverlastingDataMcpSuiteProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        token = str(credentials.get("apify_api_token") or "").strip()
        if not token:
            raise ToolProviderCredentialValidationError("Apify API token is required.")
        try:
            ApifyIntelligenceClient(token).validate_token()
        except ApifyApiError as exc:
            raise ToolProviderCredentialValidationError(str(exc)) from None
