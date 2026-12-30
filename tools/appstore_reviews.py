from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from client import ApifyIntelligenceClient, parse_csv, parse_int

VALID_PLATFORMS = {"both", "auto", "apple", "google_play"}


class AppStoreReviewsTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        client = ApifyIntelligenceClient(str(self.runtime.credentials.get("apify_api_token") or ""))
        action = str(tool_parameters.get("action") or "pain_points").strip()
        target = str(tool_parameters.get("query_or_apps") or "").strip()
        platform = str(tool_parameters.get("platform") or "both").strip().lower()
        if platform not in VALID_PLATFORMS:
            platform = "both"
        store_param = "auto" if platform in ("both", "auto") else platform

        countries = str(tool_parameters.get("countries") or "us,gb").strip() or "us,gb"
        sort_by = str(tool_parameters.get("sort_by") or "mostRecent").strip()
        min_rating = parse_int(tool_parameters.get("min_rating"), default=1, min_val=1, max_val=5)
        max_rating = parse_int(tool_parameters.get("max_rating"), default=5, min_val=1, max_val=5)
        if min_rating > max_rating:
            min_rating, max_rating = max_rating, min_rating
        keyword = str(tool_parameters.get("keyword") or "").strip()
        limit = parse_int(tool_parameters.get("limit"), default=30, min_val=1, max_val=200)

        if not target:
            raise ValueError(
                "'query_or_apps' is required (search term or comma-separated Apple IDs / Google Play package IDs)."
            )

        if action == "search":
            first_cc = parse_csv(countries)[0].lower() if parse_csv(countries) else "us"
            if platform in ("both", "auto"):
                per_store_limit = min(limit, 15)
                apple_res = client.standby_get(
                    "appstore",
                    "/api/search",
                    params={"term": target, "store": "apple", "country": first_cc, "limit": per_store_limit},
                )
                play_res = client.standby_get(
                    "appstore",
                    "/api/search",
                    params={"term": target, "store": "google_play", "country": first_cc, "limit": per_store_limit},
                )
                result: Any = {
                    "platform": "both",
                    "country": first_cc,
                    "apple": apple_res,
                    "google_play": play_res,
                }
                label = f"Apple App Store & Google Play Search Results ({target})"
            else:
                result = client.standby_get(
                    "appstore",
                    "/api/search",
                    params={"term": target, "store": platform, "country": first_cc, "limit": min(limit, 30)},
                )
                store_label = "Google Play" if platform == "google_play" else "Apple App Store"
                label = f"{store_label} Search Results ({target})"
        elif action == "reviews":
            params: dict[str, Any] = {
                "apps": target,
                "store": store_param,
                "countries": countries,
                "sortBy": sort_by,
                "minRating": min_rating,
                "maxRating": max_rating,
                "maxReviews": limit,
            }
            if keyword:
                params["keyword"] = keyword
            result = client.standby_get("appstore", "/api/reviews", params=params)
            label = "Enriched Multi-Country App Reviews (Apple & Google Play)"
        elif action == "pain_points":
            result = client.standby_get(
                "appstore",
                "/api/pain-points",
                params={
                    "apps": target,
                    "store": store_param,
                    "countries": countries,
                    "sortBy": sort_by,
                    "sampleSize": max(10, limit),
                    "includeHistogram": "true",
                },
            )
            label = "App Store & Google Play Pain-Point, 5-Star Histogram & Version-Regression Report"
        elif action == "batch_sync":
            actor_input: dict[str, Any] = {
                "apps": parse_csv(target),
                "store": store_param,
                "countries": parse_csv(countries) or ["us", "gb"],
                "sortBy": sort_by,
                "minRating": min_rating,
                "maxRating": max_rating,
                "includeRatingHistogram": True,
                "generatePainPointReport": True,
                "maxReviewsPerAppCountry": limit,
                "maxTotalReviews": min(limit * 4, 250),
            }
            if keyword:
                actor_input["keywords"] = [keyword]
            items = client.batch_run_sync("appstore", actor_input, memory_mbytes=256, timeout_secs=60)
            result = {"mode": "batch_sync", "count": len(items) if isinstance(items, list) else 0, "items": items}
            label = "App Store & Google Play Batch Sync Dataset Results"
        else:
            raise ValueError(f"Unsupported action '{action}'.")

        yield self.create_json_message(result if isinstance(result, dict) else {"data": result})
        yield self.create_text_message(client.format_compact_summary(label, result))
