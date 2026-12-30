from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from client import ApifyIntelligenceClient, parse_bool, parse_csv, parse_int


class PdfToMarkdownTablesTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        client = ApifyIntelligenceClient(str(self.runtime.credentials.get("apify_api_token") or ""))
        action = str(tool_parameters.get("action") or "convert").strip()
        urls_raw = str(tool_parameters.get("urls") or "").strip()
        max_pages = parse_int(tool_parameters.get("max_pages"), default=15, min_val=1, max_val=150)
        extract_tables = parse_bool(tool_parameters.get("extract_tables"), default=True)
        generate_chunks = parse_bool(tool_parameters.get("generate_chunks"), default=True)
        chunk_size_tokens = parse_int(tool_parameters.get("chunk_size_tokens"), default=512, min_val=100, max_val=4000)
        chunk_overlap_tokens = parse_int(
            tool_parameters.get("chunk_overlap_tokens"), default=64, min_val=0, max_val=500
        )

        url_list = parse_csv(urls_raw)
        if not url_list:
            raise ValueError("'urls' is required (provide one or more public http/https PDF URLs).")

        if action == "convert":
            params: dict[str, Any] = {
                "url": url_list[0],
                "maxPages": max_pages,
                "extractTables": str(extract_tables).lower(),
                "generateChunks": str(generate_chunks).lower(),
            }
            if generate_chunks:
                params["chunkSizeTokens"] = chunk_size_tokens
                params["chunkOverlapTokens"] = chunk_overlap_tokens
            result = client.standby_get("pdf", "/api/convert", params=params)
            label = f"PDF to Markdown, Citations & Semantic RAG Chunks ({url_list[0]})"
        elif action == "tables":
            result = client.standby_get(
                "pdf",
                "/api/tables",
                params={"url": url_list[0], "maxPages": max_pages},
            )
            label = f"Extracted PDF Tables ({url_list[0]})"
        elif action == "batch":
            payload: dict[str, Any] = {
                "urls": url_list[:10],
                "maxPagesPerPdf": min(max_pages, 100),
                "extractTables": extract_tables,
                "generateChunks": generate_chunks,
            }
            if generate_chunks:
                payload["chunkSizeTokens"] = chunk_size_tokens
                payload["chunkOverlapTokens"] = chunk_overlap_tokens
            result = client.standby_post("pdf", "/api/batch", payload=payload)
            label = "Batch PDF Conversion & Semantic RAG Results"
        elif action == "batch_sync":
            actor_input: dict[str, Any] = {
                "urls": url_list[:10],
                "extractTables": extract_tables,
                "stripRepeatingHeadersFooters": True,
                "includePageSeparators": True,
                "generateChunks": generate_chunks,
                "chunkSizeTokens": chunk_size_tokens,
                "chunkOverlapTokens": chunk_overlap_tokens,
                "maxPagesPerPdf": min(max_pages, 100),
                "maxFileSizeMb": 15,
            }
            items = client.batch_run_sync("pdf", actor_input, memory_mbytes=512, timeout_secs=90)
            result = {"mode": "batch_sync", "count": len(items) if isinstance(items, list) else 0, "items": items}
            label = "PDF Batch Sync Dataset Results"
        else:
            raise ValueError(f"Unsupported action '{action}'.")

        yield self.create_json_message(result if isinstance(result, dict) else {"data": result})
        yield self.create_text_message(client.format_compact_summary(label, result))
