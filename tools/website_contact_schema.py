from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from client import ApifyIntelligenceClient, parse_bool, parse_csv, parse_int


class WebsiteContactSchemaTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        client = ApifyIntelligenceClient(str(self.runtime.credentials.get("apify_api_token") or ""))
        action = str(tool_parameters.get("action") or "contacts").strip()
        urls_raw = str(tool_parameters.get("urls") or "").strip()
        max_subpages = parse_int(tool_parameters.get("max_subpages"), default=3, min_val=0, max_val=14)
        check_llms_txt = parse_bool(tool_parameters.get("check_llms_txt"), default=True)
        include_raw_jsonld = parse_bool(tool_parameters.get("include_raw_jsonld"), default=True)
        respect_robots_txt = parse_bool(tool_parameters.get("respect_robots_txt"), default=True)

        targets = parse_csv(urls_raw)
        if not targets:
            raise ValueError("'urls' is required (e.g. apify.com or stripe.com,apify.com,linear.app).")

        if action == "contacts":
            result = client.standby_get(
                "contacts",
                "/api/contacts",
                params={"url": targets[0], "maxSubpages": max_subpages},
            )
            label = f"Website Contacts, Cloudflare Emails, /llms.txt & CRM Fields ({targets[0]})"
        elif action == "schema":
            result = client.standby_get(
                "contacts",
                "/api/schema",
                params={"url": targets[0]},
            )
            label = f"Schema.org JSON-LD & OpenGraph ({targets[0]})"
        elif action == "enrich":
            result = client.standby_get(
                "contacts",
                "/api/enrich",
                params={"urls": ",".join(targets[:15]), "maxSubpages": max_subpages},
            )
            label = "Batch Website Contact, /llms.txt & CRM Enrichment"
        elif action == "batch_sync":
            actor_input = {
                "urls": targets[:25],
                "maxPagesPerSite": max_subpages + 1,
                "respectRobotsTxt": respect_robots_txt,
                "checkLlmsTxt": check_llms_txt,
                "includeRawJsonLd": include_raw_jsonld,
                "maxWebsites": min(len(targets), 25),
                "concurrency": 4,
            }
            items = client.batch_run_sync("contacts", actor_input, memory_mbytes=256, timeout_secs=60)
            result = {"mode": "batch_sync", "count": len(items) if isinstance(items, list) else 0, "items": items}
            label = "Website Contacts Batch Sync Dataset Results"
        else:
            raise ValueError(f"Unsupported action '{action}'.")

        yield self.create_json_message(result if isinstance(result, dict) else {"data": result})
        yield self.create_text_message(client.format_compact_summary(label, result))
