from bs4 import BeautifulSoup

from app.adapters.ingestion.common import guess_competitor


class BS4Adapter:
    name = "beautifulsoup"

    async def ingest(self, payload: dict) -> list[dict]:
        soup = BeautifulSoup(payload.get("html", ""), "lxml")
        title_tag = soup.find("title")
        text = " ".join(soup.stripped_strings)[:2000]
        evidence = text or "No content extracted."
        return [{
            "source_name": self.name,
            "source_type": "scrape",
            "source_url": payload.get("source_url"),
            "title": title_tag.text.strip() if title_tag else None,
            "competitor": guess_competitor(evidence),
            "signal_type": "public evidence",
            "evidence_text": evidence,
            "summary": evidence[:300],
            "tags": ["bs4"],
            "raw": {"html_length": len(payload.get("html", ""))},
        }]
