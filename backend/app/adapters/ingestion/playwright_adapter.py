from __future__ import annotations

from playwright.async_api import async_playwright

from app.adapters.ingestion.common import extract_text_from_html, guess_competitor


class PlaywrightAdapter:
    name = "playwright"

    async def ingest(self, payload: dict) -> list[dict]:
        url = payload.get("source_url", "")
        if not url:
            return [{
                "source_name": self.name,
                "source_type": "scrape",
                "source_url": None,
                "evidence_text": "Playwright ingestion requires source_url.",
                "raw": payload,
            }]

        wait_ms = int(payload.get("wait_ms", 1500))
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            response = await page.goto(url, wait_until="networkidle", timeout=30000)
            if wait_ms > 0:
                await page.wait_for_timeout(wait_ms)
            html = await page.content()
            page_title = await page.title()
            await browser.close()

        text = extract_text_from_html(html)
        return [{
            "source_name": self.name,
            "source_type": "scrape",
            "source_url": url,
            "title": page_title,
            "competitor": guess_competitor(text),
            "signal_type": "public evidence",
            "evidence_text": text or f"Playwright fetched page with no text: {url}",
            "summary": (text or "")[:300],
            "tags": ["playwright", "dynamic-page"],
            "raw": {
                "status_code": response.status if response else None,
                "html_length": len(html),
                "wait_ms": wait_ms,
            },
        }]
