from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from client import ApifyIntelligenceClient, parse_csv, parse_int


class AppStoreReviewsTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        client = ApifyIntelligenceClient(str(self.runtime.credentials.get("apify_api_token") or ""))
        action = str(tool_parameters.get("action") or "pain_points").strip()
        target = str(tool_parameters.get("query_or_apps") or "").strip()
        countries = str(tool_parameters.get("countries") or "us").strip() or "us"
        sort_by = str(tool_parameters.get("sort_by") or "mostRecent").strip()
        limit = parse_int(tool_parameters.get("limit"), default=30, min_val=1, max_val=200)

        if not target:
            raise ValueError("'query_or_apps' is required (search term or comma-separated App Store IDs/names).")

        if action == "search":
            first_cc = parse_csv(countries)[0].lower() if parse_csv(countries) else "us"
            result = client.standby_get(
                "appstore",
                "/api/search",
                params={"term": target, "country": first_cc, "limit": min(limit, 30)},
            )
            label = f"iOS App Store Search Results ({target})"
        elif action == "reviews":
            result = client.standby_get(
                "appstore",
                "/api/reviews",
                params={"apps": target, "countries": countries, "sortBy": sort_by, "maxReviews": limit},
            )
            label = "Enriched iOS App Store Reviews"
        elif action == "pain_points":
            result = client.standby_get(
                "appstore",
                "/api/pain-points",
                params={
                    "apps": target,
                    "countries": countries,
                    "sampleSize": max(10, limit),
                    "includeHistogram": "true",
                },
            )
            label = "iOS App Store Pain-Point & 5-Star Histogram Report"
        elif action == "batch_sync":
            actor_input = {
                "apps": parse_csv(target),
                "countries": parse_csv(countries) or ["us"],
                "sortBy": sort_by,
                "includeRatingHistogram": True,
                "generatePainPointReport": True,
                "maxReviewsPerAppCountry": limit,
                "maxTotalReviews": min(limit * 4, 250),
            }
            items = client.batch_run_sync("appstore", actor_input, memory_mbytes=256, timeout_secs=60)
            result = {"mode": "batch_sync", "count": len(items) if isinstance(items, list) else 0, "items": items}
            label = "iOS App Store Batch Sync Dataset Results"
        else:
            raise ValueError(f"Unsupported action '{action}'.")

        yield self.create_json_message(result if isinstance(result, dict) else {"data": result})
        yield self.create_text_message(client.format_compact_summary(label, result))
