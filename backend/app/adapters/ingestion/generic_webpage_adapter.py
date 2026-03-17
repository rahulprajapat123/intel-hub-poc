from __future__ import annotations

import httpx

from app.adapters.ingestion.common import extract_text_from_html, guess_competitor


class GenericWebpageAdapter:
    name = "webpage"

    async def ingest(self, payload: dict) -> list[dict]:
        url = payload.get("source_url")
        if not url:
            return [{
                "source_name": self.name,
                "source_type": "web",
                "source_url": None,
                "evidence_text": "Generic webpage ingestion requires source_url.",
                "raw": payload,
            }]

        timeout = httpx.Timeout(25.0, connect=8.0)
        headers = {
            "User-Agent": payload.get("user_agent", "Mozilla/5.0 (compatible; IntelHubBot/0.1; +https://example.local)")
        }

        async with httpx.AsyncClient(timeout=timeout, follow_redirects=True, headers=headers) as client:
            resp = await client.get(url)
            resp.raise_for_status()
            html = resp.text

        text = extract_text_from_html(html)
        title = payload.get("title")
        if "<title" in html.lower() and not title:
            start = html.lower().find("<title")
            gt = html.find(">", start)
            end = html.lower().find("</title>", gt)
            if gt != -1 and end != -1:
                title = html[gt + 1:end].strip()[:200]

        return [{
            "source_name": self.name,
            "source_type": payload.get("source_type", "web"),
            "source_url": str(resp.url),
            "title": title,
            "competitor": guess_competitor(text),
            "signal_type": payload.get("signal_type", "public evidence"),
            "evidence_text": text or f"Fetched page with no extractable text: {url}",
            "summary": (text or "")[:300],
            "tags": ["webpage", payload.get("tag", "crawl")],
            "raw": {
                "status_code": resp.status_code,
                "final_url": str(resp.url),
                "headers": dict(resp.headers),
                "content_length": len(html),
            },
        }]
