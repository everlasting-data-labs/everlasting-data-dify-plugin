#!/usr/bin/env python3
"""
Unit & Marketplace-CI compliance tests for the everlasting_data_mcp_suite Dify plugin (v0.2.0).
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
        self.assertEqual(call["headers"]["User-Agent"], "dify-plugin-everlasting-data-mcp-suite/0.2.0")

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
    def test_ats_tool_all_6_engines_and_v11_filters(self, mock_req: MagicMock) -> None:
        mock_req.return_value = _mock_response(200, {"jobs": [{"ats": "smartrecruiters"}]})
        tool = AtsHiringIntentTool(self.CREDS)

        list(
            tool._invoke(
                {
                    "action": "search_jobs",
                    "companies": "smartrecruiters:Wise,workable:huggingface,recruitee:bunq",
                    "preset": "enterprise",
                    "keyword": "security",
                    "location_contains": "Europe",
                    "posted_within_days": 14,
                    "remote_only": True,
                    "limit": 40,
                }
            )
        )
        call = mock_req.call_args.kwargs
        self.assertEqual(call["url"], "https://everlasting-card--ats-hiring-intent-mcp.apify.actor/api/jobs")
        self.assertEqual(call["params"]["preset"], "enterprise")
        self.assertEqual(call["params"]["locationContains"], "Europe")
        self.assertEqual(call["params"]["postedWithinDays"], 14)
        self.assertEqual(call["params"]["remoteOnly"], "true")

        mock_req.return_value = _mock_response(200, {"total": 5, "boards": []})
        list(tool._invoke({"action": "curated", "preset": "enterprise", "ats_filter": "workable"}))
        self.assertEqual(mock_req.call_args.kwargs["params"], {"sector": "enterprise", "ats": "workable"})

        mock_req.return_value = _mock_response(
            200,
            {"boardsSucceeded": 2, "signals": [{"companyName": "Wise", "isHiringAI": True, "isHiringSecurityCompliance": True}]},
        )
        msgs = list(tool._invoke({"action": "hiring_signals", "companies": "greenhouse:vercel,smartrecruiters:Wise"}))
        self.assertEqual([m.kind for m in msgs], ["json", "text"])
        self.assertEqual(
            mock_req.call_args.kwargs["url"],
            "https://everlasting-card--ats-hiring-intent-mcp.apify.actor/api/signals",
        )

        mock_req.return_value = _mock_response(200, [{"jobUid": "recruitee:bunq:1"}])
        msgs = list(
            tool._invoke(
                {
                    "action": "batch_sync",
                    "companies": "recruitee:bunq",
                    "location_contains": "Amsterdam",
                    "posted_within_days": 7,
                    "limit": 10,
                }
            )
        )
        self.assertEqual(msgs[0].payload["count"], 1)
        self.assertEqual(
            mock_req.call_args.kwargs["url"],
            "https://api.apify.com/v2/acts/everlasting_card~ats-hiring-intent-mcp/run-sync-get-dataset-items",
        )
        self.assertEqual(mock_req.call_args.kwargs["json"]["locationContains"], "Amsterdam")
        self.assertEqual(mock_req.call_args.kwargs["json"]["postedWithinDays"], 7)

    @patch("requests.Session.request")
    def test_appstore_tool_dual_platform_actions(self, mock_req: MagicMock) -> None:
        tool = AppStoreReviewsTool(self.CREDS)

        # Dual-store search when platform='both'
        mock_req.side_effect = [
            _mock_response(200, {"store": "apple", "apps": [{"appId": "1232780281"}]}),
            _mock_response(200, {"store": "google_play", "apps": [{"appId": "notion.id"}]}),
        ]
        msgs = list(tool._invoke({"action": "search", "query_or_apps": "Notion", "platform": "both", "countries": "us,gb"}))
        self.assertEqual(msgs[0].payload["platform"], "both")
        self.assertEqual(mock_req.call_count, 2)
        self.assertEqual(mock_req.call_args_list[0].kwargs["params"]["store"], "apple")
        self.assertEqual(mock_req.call_args_list[1].kwargs["params"]["store"], "google_play")

        # Reviews with google_play + rating/keyword filters
        mock_req.side_effect = None
        mock_req.return_value = _mock_response(200, {"reviewsCount": 5, "reviews": []})
        list(
            tool._invoke(
                {
                    "action": "reviews",
                    "query_or_apps": "com.openai.chatgpt",
                    "platform": "google_play",
                    "countries": "us,de",
                    "min_rating": 1,
                    "max_rating": 3,
                    "keyword": "crash",
                }
            )
        )
        call = mock_req.call_args.kwargs
        self.assertEqual(call["url"], "https://everlasting-card--appstore-reviews-mcp.apify.actor/api/reviews")
        self.assertEqual(call["params"]["store"], "google_play")
        self.assertEqual(call["params"]["maxRating"], 3)
        self.assertEqual(call["params"]["keyword"], "crash")

        # Pain points & version-regression alerts with platform='both' -> store='auto'
        mock_req.return_value = _mock_response(
            200, {"reportsCount": 2, "reports": [{"appId": "1232780281", "versionRegressionAlert": {"triggered": False}}]}
        )
        msgs = list(
            tool._invoke(
                {
                    "action": "pain_points",
                    "query_or_apps": "1232780281,com.openai.chatgpt",
                    "platform": "both",
                    "countries": "us,gb",
                }
            )
        )
        self.assertEqual(msgs[0].payload["reportsCount"], 2)
        self.assertEqual(mock_req.call_args.kwargs["params"]["store"], "auto")

        # Batch sync
        mock_req.return_value = _mock_response(200, [{"store": "google_play"}])
        list(tool._invoke({"action": "batch_sync", "query_or_apps": "com.openai.chatgpt", "platform": "google_play"}))
        self.assertEqual(
            mock_req.call_args.kwargs["url"],
            "https://api.apify.com/v2/acts/everlasting_card~appstore-reviews-mcp/run-sync-get-dataset-items",
        )
        self.assertEqual(mock_req.call_args.kwargs["json"]["store"], "google_play")

    @patch("requests.Session.request")
    def test_domain_tool_ai_readiness_and_security_grades(self, mock_req: MagicMock) -> None:
        mock_req.return_value = _mock_response(
            200, {"domain": "stripe.com", "tlsProtocol": "TLSv1.3", "aiReadiness": {"grade": "A"}, "securityGrade": "A"}
        )
        tool = DomainTechstackRdapTool(self.CREDS)

        msgs = list(
            tool._invoke(
                {
                    "action": "analyze",
                    "domains": "stripe.com",
                    "include_ai_readiness": True,
                    "include_http_techstack": True,
                }
            )
        )
        self.assertEqual(msgs[0].payload["tlsProtocol"], "TLSv1.3")
        call = mock_req.call_args.kwargs
        self.assertEqual(call["url"], "https://everlasting-card--domain-techstack-rdap-mcp.apify.actor/api/analyze")
        self.assertEqual(call["params"]["includeAiReadiness"], "true")
        self.assertEqual(call["params"]["includeHttpTechStack"], "true")

        mock_req.return_value = _mock_response(200, {"domains": []})
        list(tool._invoke({"action": "enrich", "domains": "stripe.com,linear.app", "include_ai_readiness": False}))
        self.assertEqual(mock_req.call_args.kwargs["params"]["includeAiReadiness"], "false")
        self.assertEqual(mock_req.call_args.kwargs["params"]["includeDns"], "true")

        mock_req.return_value = _mock_response(200, [{"domain": "linear.app"}])
        list(tool._invoke({"action": "batch_sync", "domains": "linear.app", "include_ai_readiness": True}))
        self.assertEqual(
            mock_req.call_args.kwargs["url"],
            "https://api.apify.com/v2/acts/everlasting_card~domain-techstack-rdap-mcp/run-sync-get-dataset-items",
        )
        self.assertTrue(mock_req.call_args.kwargs["json"]["includeAiReadiness"])

    @patch("requests.Session.request")
    def test_pdf_tool_token_aware_rag_chunks(self, mock_req: MagicMock) -> None:
        mock_req.return_value = _mock_response(200, {"title": "Attention Is All You Need", "tableCount": 3, "ragChunks": []})
        tool = PdfToMarkdownTablesTool(self.CREDS)

        msgs = list(
            tool._invoke(
                {
                    "action": "convert",
                    "urls": "https://arxiv.org/pdf/1706.03762",
                    "max_pages": 8,
                    "chunk_size_tokens": 768,
                    "chunk_overlap_tokens": 96,
                }
            )
        )
        self.assertEqual(msgs[0].payload["tableCount"], 3)
        call = mock_req.call_args.kwargs
        self.assertEqual(call["url"], "https://everlasting-card--pdf-to-markdown-tables-mcp.apify.actor/api/convert")
        self.assertEqual(call["params"]["chunkSizeTokens"], 768)
        self.assertEqual(call["params"]["chunkOverlapTokens"], 96)

        mock_req.return_value = _mock_response(200, {"totalSucceeded": 2, "documents": []})
        list(
            tool._invoke(
                {
                    "action": "batch",
                    "urls": "https://arxiv.org/pdf/1706.03762,https://www.irs.gov/pub/irs-pdf/fw9.pdf",
                    "chunk_size_tokens": 600,
                    "chunk_overlap_tokens": 50,
                }
            )
        )
        self.assertEqual(mock_req.call_args.kwargs["method"], "POST")
        self.assertEqual(mock_req.call_args.kwargs["json"]["chunkSizeTokens"], 600)
        self.assertEqual(mock_req.call_args.kwargs["json"]["chunkOverlapTokens"], 50)

        mock_req.return_value = _mock_response(200, [{"title": "Attention Is All You Need"}])
        list(tool._invoke({"action": "batch_sync", "urls": "https://arxiv.org/pdf/1706.03762", "chunk_size_tokens": 512}))
        self.assertEqual(
            mock_req.call_args.kwargs["url"],
            "https://api.apify.com/v2/acts/everlasting_card~pdf-to-markdown-tables-mcp/run-sync-get-dataset-items",
        )
        self.assertEqual(mock_req.call_args.kwargs["params"]["memory"], 512)
        self.assertEqual(mock_req.call_args.kwargs["json"]["chunkSizeTokens"], 512)

    @patch("requests.Session.request")
    def test_website_contact_schema_v11_actions(self, mock_req: MagicMock) -> None:
        mock_req.return_value = _mock_response(
            200,
            {"domain": "apify.com", "primaryEmail": "support@apify.com", "hasLlmsTxt": True, "socialCount": 4},
        )
        tool = WebsiteContactSchemaTool(self.CREDS)

        msgs = list(tool._invoke({"action": "contacts", "urls": "apify.com", "max_subpages": 3}))
        self.assertEqual([m.kind for m in msgs], ["json", "text"])
        self.assertEqual(msgs[0].payload["socialCount"], 4)
        self.assertEqual(
            mock_req.call_args.kwargs["url"],
            "https://everlasting-card--website-contact-schema-jsonld-mcp.apify.actor/api/contacts",
        )
        self.assertEqual(mock_req.call_args.kwargs["params"]["maxSubpages"], 3)

        mock_req.return_value = _mock_response(200, {"domain": "apify.com", "schemaTypes": ["Organization"]})
        list(tool._invoke({"action": "schema", "urls": "https://apify.com"}))
        self.assertEqual(
            mock_req.call_args.kwargs["url"],
            "https://everlasting-card--website-contact-schema-jsonld-mcp.apify.actor/api/schema",
        )

        mock_req.return_value = _mock_response(200, {"totalSucceeded": 2, "websites": []})
        list(tool._invoke({"action": "enrich", "urls": "stripe.com,apify.com", "max_subpages": 4}))
        self.assertEqual(
            mock_req.call_args.kwargs["url"],
            "https://everlasting-card--website-contact-schema-jsonld-mcp.apify.actor/api/enrich",
        )
        self.assertEqual(mock_req.call_args.kwargs["params"]["maxSubpages"], 4)

        mock_req.return_value = _mock_response(200, [{"domain": "apify.com"}])
        list(
            tool._invoke(
                {
                    "action": "batch_sync",
                    "urls": "apify.com,linear.app",
                    "max_subpages": 3,
                    "check_llms_txt": True,
                    "include_raw_jsonld": False,
                }
            )
        )
        self.assertEqual(
            mock_req.call_args.kwargs["url"],
            "https://api.apify.com/v2/acts/everlasting_card~website-contact-schema-jsonld-mcp/run-sync-get-dataset-items",
        )
        self.assertEqual(mock_req.call_args.kwargs["json"]["maxPagesPerSite"], 4)
        self.assertTrue(mock_req.call_args.kwargs["json"]["checkLlmsTxt"])
        self.assertFalse(mock_req.call_args.kwargs["json"]["includeRawJsonLd"])


class TestDifyMarketplaceCiCompliance(unittest.TestCase):
    """Mirrors langgenius/dify-marketplace-toolkit blocking CI checks."""

    def test_manifest_required_fields_version_020_and_consistent_tags(self) -> None:
        manifest = yaml.safe_load((PLUGIN_ROOT / "manifest.yaml").read_text(encoding="utf-8"))
        for key in ("author", "name", "version", "type", "icon", "plugins", "privacy", "repo", "contact"):
            self.assertTrue(manifest.get(key), f"manifest.yaml missing {key}")
        self.assertEqual(manifest["version"], "0.2.0")
        self.assertEqual(sorted(manifest["tags"]), ["business", "productivity", "utilities"])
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
            for p in tool_yaml.get("parameters", []):
                self.assertIn(p["type"], {"string", "number", "boolean", "select", "secret-input", "file", "files"})
                if p["type"] == "select":
                    self.assertTrue(p.get("options"), f"Select param {p['name']} in {tool_rel} missing options")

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

    def test_readme_and_privacy_keywords_and_zero_prohibited_signals(self) -> None:
        readme = (PLUGIN_ROOT / "README.md").read_text(encoding="utf-8").lower()
        for kw in ("setup", "usage", "api token", "connection", "https://github.com/"):
            self.assertIn(kw, readme)

        privacy = (PLUGIN_ROOT / "PRIVACY.md").read_text(encoding="utf-8").lower()
        self.assertNotIn("please fill in the privacy policy", privacy)
        for kw in ("collect", "store", "third-party", "apify"):
            self.assertIn(kw, privacy)

        # Mirror dify-marketplace-toolkit financial.py prohibited transaction & secret patterns
        prohibited = [
            r"\bplace\s+(?:an?\s+)?orders?\b",
            r"\bbuy\s+(?:stock|crypto|token|asset)s?\b",
            r"\bsell\s+(?:stock|crypto|token|asset)s?\b",
            r"\btransfer\s+(?:funds?|assets?|money|cash|crypto|tokens?)\b",
            r"\bwire\s+transfer\b",
            r"\bwithdraw(?:al|s)?\b",
            r"\bdeposit(?:s)?\b",
            r"\bwallet\s+transfer\b",
            r"apify_api_[A-Za-z0-9]{10,}",
            r"ghp_[A-Za-z0-9]{20,}",
            r"@gmail\.com",
        ]
        for path in PLUGIN_ROOT.rglob("*"):
            if not path.is_file() or "tests" in path.parts or "__pycache__" in path.parts:
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
            for pat in prohibited:
                self.assertIsNone(re.search(pat, text, re.I), f"Prohibited pattern '{pat}' in {path}")


if __name__ == "__main__":
    unittest.main()
