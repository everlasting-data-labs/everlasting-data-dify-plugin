from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from client import ApifyIntelligenceClient, parse_bool, parse_csv


class DomainTechstackRdapTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        client = ApifyIntelligenceClient(str(self.runtime.credentials.get("apify_api_token") or ""))
        action = str(tool_parameters.get("action") or "analyze").strip()
        domains_raw = str(tool_parameters.get("domains") or "").strip()
        include_rdap = parse_bool(tool_parameters.get("include_rdap"), default=True)
        include_dns = parse_bool(tool_parameters.get("include_dns"), default=True)
        include_tls = parse_bool(tool_parameters.get("include_tls"), default=True)
        include_http_techstack = parse_bool(tool_parameters.get("include_http_techstack"), default=True)
        include_ai_readiness = parse_bool(tool_parameters.get("include_ai_readiness"), default=True)

        domains_list = parse_csv(domains_raw)
        if not domains_list:
            raise ValueError("'domains' is required (e.g. stripe.com or stripe.com,linear.app).")

        if action == "analyze":
            result = client.standby_get(
                "domain",
                "/api/analyze",
                params={
                    "domain": domains_list[0],
                    "includeRdap": str(include_rdap).lower(),
                    "includeDns": str(include_dns).lower(),
                    "includeTls": str(include_tls).lower(),
                    "includeHttpTechStack": str(include_http_techstack).lower(),
                    "includeAiReadiness": str(include_ai_readiness).lower(),
                },
            )
            label = f"Domain 5-Layer Intelligence & AI-Crawler Audit ({domains_list[0]})"
        elif action == "rdap":
            result = client.standby_get(
                "domain",
                "/api/rdap",
                params={
                    "domains": ",".join(domains_list[:20]),
                    "includeDns": str(include_dns).lower(),
                },
            )
            label = "Authoritative IANA RDAP & DNS Lookup"
        elif action == "enrich":
            result = client.standby_get(
                "domain",
                "/api/enrich",
                params={
                    "domains": ",".join(domains_list[:25]),
                    "includeRdap": str(include_rdap).lower(),
                    "includeDns": str(include_dns).lower(),
                    "includeTls": str(include_tls).lower(),
                    "includeHttpTechStack": str(include_http_techstack).lower(),
                    "includeAiReadiness": str(include_ai_readiness).lower(),
                },
            )
            label = "Batch Domain Technographics, AI-Crawler & Security Enrichment"
        elif action == "batch_sync":
            actor_input = {
                "domains": domains_list[:25],
                "includeRdap": include_rdap,
                "includeDns": include_dns,
                "includeTls": include_tls,
                "includeHttpTechStack": include_http_techstack,
                "includeAiReadiness": include_ai_readiness,
                "maxDomains": min(len(domains_list), 25),
                "concurrency": 5,
            }
            items = client.batch_run_sync("domain", actor_input, memory_mbytes=256, timeout_secs=60)
            result = {"mode": "batch_sync", "count": len(items) if isinstance(items, list) else 0, "items": items}
            label = "Domain Technographics Batch Sync Results"
        else:
            raise ValueError(f"Unsupported action '{action}'.")

        yield self.create_json_message(result if isinstance(result, dict) else {"data": result})
        yield self.create_text_message(client.format_compact_summary(label, result))
