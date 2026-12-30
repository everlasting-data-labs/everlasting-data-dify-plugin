from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from client import ApifyIntelligenceClient, parse_bool, parse_csv, parse_int

VALID_ATS_FILTERS = {"all", "greenhouse", "ashby", "lever", "smartrecruiters", "workable", "recruitee"}


class AtsHiringIntentTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        client = ApifyIntelligenceClient(str(self.runtime.credentials.get("apify_api_token") or ""))
        action = str(tool_parameters.get("action") or "search_jobs").strip()
        companies_raw = str(tool_parameters.get("companies") or "").strip()
        preset = str(tool_parameters.get("preset") or "").strip()
        ats_filter = str(tool_parameters.get("ats_filter") or "all").strip().lower()
        if ats_filter not in VALID_ATS_FILTERS:
            ats_filter = "all"
        keyword = str(tool_parameters.get("keyword") or "").strip()
        location_contains = str(tool_parameters.get("location_contains") or "").strip()
        posted_within_days = parse_int(tool_parameters.get("posted_within_days"), default=0, min_val=0, max_val=365)
        remote_only = parse_bool(tool_parameters.get("remote_only"), default=False)
        limit = parse_int(tool_parameters.get("limit"), default=25, min_val=1, max_val=200)

        if action == "search_jobs":
            params: dict[str, Any] = {"limit": limit}
            if companies_raw:
                params["companies"] = companies_raw
            if preset and preset != "none":
                params["preset"] = preset
            if keyword:
                params["keyword"] = keyword
            if location_contains:
                params["locationContains"] = location_contains
            if posted_within_days > 0:
                params["postedWithinDays"] = posted_within_days
            if remote_only:
                params["remoteOnly"] = "true"
            result = client.standby_get("ats", "/api/jobs", params=params)
            label = "ATS Live Job Search Results (6 Engines)"
        elif action == "hiring_signals":
            params = {}
            if companies_raw:
                params["companies"] = companies_raw
            elif preset and preset != "none":
                params["preset"] = preset
            else:
                raise ValueError(
                    "Provide 'companies' (e.g. greenhouse:vercel,ashby:linear,smartrecruiters:Wise) "
                    "or a 'preset' for hiring_signals."
                )
            result = client.standby_get("ats", "/api/signals", params=params)
            label = "B2B Company Hiring-Intent Flags & Salary Signals"
        elif action == "detect_ats":
            if not companies_raw:
                raise ValueError("Provide comma-separated domains or company slugs in 'companies' for detect_ats.")
            result = client.standby_get("ats", "/api/detect-ats", params={"query": companies_raw})
            label = "Detected Company ATS Boards (6 Engines)"
        elif action == "curated":
            sector = preset if preset and preset not in ("none", "all_curated") else "all"
            result = client.standby_get("ats", "/api/curated", params={"sector": sector, "ats": ats_filter})
            label = "Curated Verified ATS Boards (35 Companies / 6 Engines)"
        elif action == "batch_sync":
            actor_input: dict[str, Any] = {
                "companies": parse_csv(companies_raw)
                or [
                    "greenhouse:vercel",
                    "ashby:linear",
                    "lever:outreach",
                    "smartrecruiters:Wise",
                    "workable:huggingface",
                    "recruitee:bunq",
                ],
                "remoteOnly": remote_only,
                "computeHiringSignals": True,
                "maxTotalJobs": limit,
            }
            if preset and preset != "none":
                actor_input["preset"] = preset
            if keyword:
                actor_input["keywords"] = [keyword]
            if location_contains:
                actor_input["locationContains"] = location_contains
            if posted_within_days > 0:
                actor_input["postedWithinDays"] = posted_within_days
            items = client.batch_run_sync("ats", actor_input, memory_mbytes=256, timeout_secs=60)
            result = {"mode": "batch_sync", "count": len(items) if isinstance(items, list) else 0, "items": items}
            label = "ATS Batch Sync Dataset Results (6 Engines)"
        else:
            raise ValueError(f"Unsupported action '{action}'.")

        yield self.create_json_message(result if isinstance(result, dict) else {"data": result})
        yield self.create_text_message(client.format_compact_summary(label, result))
