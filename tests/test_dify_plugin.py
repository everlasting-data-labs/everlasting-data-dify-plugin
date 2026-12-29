#!/usr/bin/env python3
"""
Unit & Marketplace-CI compliance tests for the everlasting_data_mcp_suite Dify plugin.
Mocks all outbound HTTP calls cleanly (zero live network required) and stubs dify_plugin
runtime classes so the real provider, client, and all 5 tool modules execute directly.
"""

from __future__ import annotations

import re
import sys
import types
import unittest
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock, patch

import yaml

PLUGIN_ROOT = Path(__file__).resolve().parent.parent
if str(PLUGIN_ROOT) not in sys.path:
    sys.path.insert(0, str(PLUGIN_ROOT))


# ---------------------------------------------------------------------------
# Lightweight dify_plugin SDK stub for hermetic host unit tests
# ---------------------------------------------------------------------------
def _install_dify_sdk_stub() -> None:
    if "dify_plugin" in sys.modules:
        return

    @dataclass
    class ToolInvokeMessage:
        kind: str
        payload: Any

    class ToolProviderCredentialValidationError(Exception):
        pass

    class ToolProvider:
        pass

    class Tool:
        def __init__(self, credentials: dict[str, Any]) -> None:
            self.runtime = types.SimpleNamespace(credentials=credentials)

        def create_json_message(self, data: dict[str, Any]) -> ToolInvokeMessage:
            return ToolInvokeMessage(kind="json", payload=data)

        def create_text_message(self, text: str) -> ToolInvokeMessage:
            return ToolInvokeMessage(kind="text", payload=text)

    class DifyPluginEnv:
        def __init__(self, **kwargs: Any) -> None:
            self.kwargs = kwargs

    class Plugin:
        def __init__(self, env: DifyPluginEnv) -> None:
            self.env = env

        def run(self) -> None:
            pass

    root_mod = types.ModuleType("dify_plugin")
    root_mod.Tool = Tool
    root_mod.ToolProvider = ToolProvider
    root_mod.Plugin = Plugin
    root_mod.DifyPluginEnv = DifyPluginEnv

    entities_mod = types.ModuleType("dify_plugin.entities")
    entities_tool_mod = types.ModuleType("dify_plugin.entities.tool")
    entities_tool_mod.ToolInvokeMessage = ToolInvokeMessage

    errors_mod = types.ModuleType("dify_plugin.errors")
    errors_tool_mod = types.ModuleType("dify_plugin.errors.tool")
    errors_tool_mod.ToolProviderCredentialValidationError = ToolProviderCredentialValidationError

    sys.modules["dify_plugin"] = root_mod
    sys.modules["dify_plugin.entities"] = entities_mod
    sys.modules["dify_plugin.entities.tool"] = entities_tool_mod
    sys.modules["dify_plugin.errors"] = errors_mod
    sys.modules["dify_plugin.errors.tool"] = errors_tool_mod


_install_dify_sdk_stub()

from dify_plugin.errors.tool import ToolProviderCredentialValidationError  # noqa: E402
from provider.everlasting_data_mcp_suite import EverlastingDataMcpSuiteProvider  # noqa: E402
from tools.appstore_reviews import AppStoreReviewsTool  # noqa: E402
from tools.ats_hiring_intent import AtsHiringIntentTool  # noqa: E402
from tools.domain_techstack_rdap import DomainTechstackRdapTool  # noqa: E402
from tools.pdf_to_markdown_tables import PdfToMarkdownTablesTool  # noqa: E402
from tools.website_contact_schema import WebsiteContactSchemaTool  # noqa: E402


def _mock_response(status: int = 200, payload: Any = None, text: str = "") -> MagicMock:
    resp = MagicMock()
    resp.status_code = status
    resp.text = text or ("" if payload is None else str(payload))
    resp.json.return_value = payload if payload is not None else {"ok": True}
    return resp


class TestDifyPluginRuntime(unittest.TestCase):
    CREDS = {"apify_api_token": "test_dummy_token_000"}

    @patch("requests.Session.request")
    def test_provider_credential_validation_users_me_ok(self, mock_req: MagicMock) -> None:
        mock_req.return_value = _mock_response(200, {"data": {"username": "demo"}})
        EverlastingDataMcpSuiteProvider()._validate_credentials(self.CREDS)
        call = mock_req.call_args.kwargs
        self.assertEqual(call["method"], "GET")
        self.assertEqual(call["url"], "https://api.apify.com/v2/users/me")
        self.assertEqual(call["headers"]["Authorization"], "Bearer test_dummy_token_000")

    @patch("requests.Session.request")
    def test_provider_credential_validation_fallback_standby_health(self, mock_req: MagicMock) -> None:
        mock_req.side_effect = [
            _mock_response(403, text="scoped token"),
            _mock_response(200, {"status": "ok"}),
        ]
        EverlastingDataMcpSuiteProvider()._validate_credentials(self.CREDS)
        self.assertEqual(mock_req.call_count, 2)
        self.assertEqual(
            mock_req.call_args_list[1].kwargs["url"],
            "https://everlasting-card--ats-hiring-intent-mcp.apify.actor/health",
        )

    @patch("requests.Session.request")
    def test_provider_credential_validation_rejects_invalid(self, mock_req: MagicMock) -> None:
        mock_req.side_effect = [_mock_response(401, text="bad"), _mock_response(401, text="bad")]
        with self.assertRaises(ToolProviderCredentialValidationError):
            EverlastingDataMcpSuiteProvider()._validate_credentials(self.CREDS)

    @patch("requests.Session.request")
    def test_ats_tool_all_actions(self, mock_req: MagicMock) -> None:
        mock_req.return_value = _mock_response(200, {"boardsSucceeded": 2, "signals": [{"companyName": "Vercel"}]})
        tool = AtsHiringIntentTool(self.CREDS)

        msgs = list(tool._invoke({"action": "hiring_signals", "companies": "greenhouse:vercel,ashby:linear"}))
        self.assertEqual([m.kind for m in msgs], ["json", "text"])
        self.assertEqual(
            mock_req.call_args.kwargs["url"],
            "https://everlasting-card--ats-hiring-intent-mcp.apify.actor/api/signals",
        )

        mock_req.return_value = _mock_response(200, [{"jobUid": "ashby:linear:1"}])
        msgs = list(tool._invoke({"action": "batch_sync", "companies": "ashby:linear", "limit": 10}))
        self.assertEqual(msgs[0].payload["count"], 1)
        self.assertEqual(
            mock_req.call_args.kwargs["url"],
            "https://api.apify.com/v2/acts/everlasting_card~ats-hiring-intent-mcp/run-sync-get-dataset-items",
        )

    @patch("requests.Session.request")
    def test_appstore_tool_actions(self, mock_req: MagicMock) -> None:
        mock_req.return_value = _mock_response(200, {"reportsCount": 1, "reports": [{"appId": "1232780281"}]})
        tool = AppStoreReviewsTool(self.CREDS)

        msgs = list(tool._invoke({"action": "pain_points", "query_or_apps": "1232780281", "countries": "us,gb"}))
        self.assertEqual(msgs[0].payload["reportsCount"], 1)
        self.assertEqual(
            mock_req.call_args.kwargs["url"],
            "https://everlasting-card--appstore-reviews-mcp.apify.actor/api/pain-points",
        )

    @patch("requests.Session.request")
    def test_domain_tool_actions(self, mock_req: MagicMock) -> None:
        mock_req.return_value = _mock_response(200, {"domain": "stripe.com", "tlsProtocol": "TLSv1.3"})
        tool = DomainTechstackRdapTool(self.CREDS)

        msgs = list(tool._invoke({"action": "analyze", "domains": "stripe.com"}))
        self.assertEqual(msgs[0].payload["tlsProtocol"], "TLSv1.3")
        self.assertEqual(
            mock_req.call_args.kwargs["url"],
            "https://everlasting-card--domain-techstack-rdap-mcp.apify.actor/api/analyze",
        )

        mock_req.return_value = _mock_response(200, [{"domain": "linear.app"}])
        list(tool._invoke({"action": "batch_sync", "domains": "linear.app"}))
        self.assertEqual(
            mock_req.call_args.kwargs["url"],
            "https://api.apify.com/v2/acts/everlasting_card~domain-techstack-rdap-mcp/run-sync-get-dataset-items",
        )

    @patch("requests.Session.request")
    def test_pdf_tool_actions(self, mock_req: MagicMock) -> None:
        mock_req.return_value = _mock_response(200, {"title": "Attention Is All You Need", "tableCount": 3})
        tool = PdfToMarkdownTablesTool(self.CREDS)

        msgs = list(tool._invoke({"action": "convert", "urls": "https://arxiv.org/pdf/1706.03762", "max_pages": 8}))
        self.assertEqual(msgs[0].payload["tableCount"], 3)
        self.assertEqual(
            mock_req.call_args.kwargs["url"],
            "https://everlasting-card--pdf-to-markdown-tables-mcp.apify.actor/api/convert",
        )

        mock_req.return_value = _mock_response(200, {"totalSucceeded": 2, "documents": []})
        list(tool._invoke({"action": "batch", "urls": "https://arxiv.org/pdf/1706.03762,https://www.irs.gov/pub/irs-pdf/fw9.pdf"}))
        self.assertEqual(mock_req.call_args.kwargs["method"], "POST")
        self.assertEqual(
            mock_req.call_args.kwargs["url"],
            "https://everlasting-card--pdf-to-markdown-tables-mcp.apify.actor/api/batch",
        )

        mock_req.return_value = _mock_response(200, [{"title": "Attention Is All You Need"}])
        list(tool._invoke({"action": "batch_sync", "urls": "https://arxiv.org/pdf/1706.03762"}))
        self.assertEqual(
            mock_req.call_args.kwargs["url"],
            "https://api.apify.com/v2/acts/everlasting_card~pdf-to-markdown-tables-mcp/run-sync-get-dataset-items",
        )
        self.assertEqual(mock_req.call_args.kwargs["params"]["memory"], 512)

    @patch("requests.Session.request")
    def test_website_contact_schema_tool_actions(self, mock_req: MagicMock) -> None:
        mock_req.return_value = _mock_response(200, {"domain": "apify.com", "emails": ["support@apify.com"], "socialCount": 4})
        tool = WebsiteContactSchemaTool(self.CREDS)

        msgs = list(tool._invoke({"action": "contacts", "urls": "apify.com", "max_subpages": 2}))
        self.assertEqual([m.kind for m in msgs], ["json", "text"])
        self.assertEqual(msgs[0].payload["socialCount"], 4)
        self.assertEqual(
            mock_req.call_args.kwargs["url"],
            "https://everlasting-card--website-contact-schema-jsonld-mcp.apify.actor/api/contacts",
        )

        mock_req.return_value = _mock_response(200, {"domain": "apify.com", "schemaTypes": ["Organization"]})
        list(tool._invoke({"action": "schema", "urls": "https://apify.com"}))
        self.assertEqual(
            mock_req.call_args.kwargs["url"],
            "https://everlasting-card--website-contact-schema-jsonld-mcp.apify.actor/api/schema",
        )

        mock_req.return_value = _mock_response(200, {"totalSucceeded": 2, "websites": []})
        list(tool._invoke({"action": "enrich", "urls": "stripe.com,apify.com"}))
        self.assertEqual(
            mock_req.call_args.kwargs["url"],
            "https://everlasting-card--website-contact-schema-jsonld-mcp.apify.actor/api/enrich",
        )

        mock_req.return_value = _mock_response(200, [{"domain": "apify.com"}])
        list(tool._invoke({"action": "batch_sync", "urls": "apify.com,linear.app"}))
        self.assertEqual(
            mock_req.call_args.kwargs["url"],
            "https://api.apify.com/v2/acts/everlasting_card~website-contact-schema-jsonld-mcp/run-sync-get-dataset-items",
        )


class TestDifyMarketplaceCiCompliance(unittest.TestCase):
    """Mirrors langgenius/dify-marketplace-toolkit blocking CI checks."""

    def test_manifest_required_fields_and_matching_authors(self) -> None:
        manifest = yaml.safe_load((PLUGIN_ROOT / "manifest.yaml").read_text(encoding="utf-8"))
        for key in ("author", "name", "version", "type", "icon", "plugins", "privacy", "repo", "contact"):
            self.assertTrue(manifest.get(key), f"manifest.yaml missing {key}")
        self.assertEqual(manifest["meta"]["runner"]["language"], "python")
        self.assertEqual(manifest["meta"]["runner"]["version"], "3.12")
        self.assertEqual(manifest["meta"]["runner"]["entrypoint"], "main")
        self.assertTrue((PLUGIN_ROOT / "_assets" / manifest["icon"]).is_file())
        self.assertTrue((PLUGIN_ROOT / manifest["privacy"]).is_file())

        author = manifest["author"]
        self.assertNotIn("dify", author.lower())
        self.assertNotIn("langgenius", author.lower())

        provider_yaml = yaml.safe_load((PLUGIN_ROOT / manifest["plugins"]["tools"][0]).read_text(encoding="utf-8"))
        self.assertEqual(provider_yaml["identity"]["author"], author)
        self.assertEqual(len(provider_yaml["tools"]), 5)

        for tool_rel in provider_yaml["tools"]:
            tool_yaml = yaml.safe_load((PLUGIN_ROOT / tool_rel).read_text(encoding="utf-8"))
            self.assertEqual(tool_yaml["identity"]["author"], author)
            py_src = PLUGIN_ROOT / tool_yaml["extra"]["python"]["source"]
            self.assertTrue(py_src.is_file(), f"Missing python source: {py_src}")

    def test_dependencies_pinned_and_sdk_floor(self) -> None:
        reqs = [
            line.strip()
            for line in (PLUGIN_ROOT / "requirements.txt").read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.strip().startswith("#")
        ]
        self.assertTrue(reqs)
        for line in reqs:
            self.assertNotIn("git+", line)
            self.assertIn("==", line, f"Dependency must be pinned: {line}")
        self.assertTrue(any(r.startswith("dify-plugin==0.11.") for r in reqs))

    def test_readme_and_privacy_keywords_and_zero_prohibited_financial_signals(self) -> None:
        readme = (PLUGIN_ROOT / "README.md").read_text(encoding="utf-8").lower()
        for kw in ("setup", "usage", "api token", "connection", "https://github.com/"):
            self.assertIn(kw, readme)

        privacy = (PLUGIN_ROOT / "PRIVACY.md").read_text(encoding="utf-8").lower()
        self.assertNotIn("please fill in the privacy policy", privacy)
        for kw in ("collect", "store", "third-party", "apify"):
            self.assertIn(kw, privacy)

        # Mirror dify-marketplace-toolkit financial.py prohibited transaction patterns
        prohibited = [
            r"\bplace\s+(?:an?\s+)?orders?\b",
            r"\bbuy\s+(?:stock|crypto|token|asset)s?\b",
            r"\bsell\s+(?:stock|crypto|token|asset)s?\b",
            r"\btransfer\s+(?:funds?|assets?|money|cash|crypto|tokens?)\b",
            r"\bwire\s+transfer\b",
            r"\bwithdraw(?:al|s)?\b",
            r"\bdeposit(?:s)?\b",
            r"\bwallet\s+transfer\b",
        ]
        for path in PLUGIN_ROOT.rglob("*"):
            if not path.is_file() or "tests" in path.parts:
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
            for pat in prohibited:
                self.assertIsNone(re.search(pat, text, re.I), f"Prohibited financial phrase '{pat}' in {path}")


if __name__ == "__main__":
    unittest.main()
