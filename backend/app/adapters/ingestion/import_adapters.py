from __future__ import annotations

from pathlib import Path

import feedparser

from app.adapters.ingestion.common import guess_competitor


class GoogleAlertsAdapter:
    name = "google_alerts"

    async def ingest(self, payload: dict) -> list[dict]:
        rss_xml = payload.get("rss_xml")
        rss_url = payload.get("rss_url")
        if not rss_xml and not rss_url:
            return [{
                "source_name": self.name,
                "source_type": "alert",
                "source_url": None,
                "evidence_text": "Stub: provide rss_xml or rss_url from Google Alerts email/RSS export.",
                "raw": payload,
            }]
        feed = feedparser.parse(rss_xml or rss_url)
        records = []
        for e in feed.entries:
            text = f"{getattr(e, 'title', '')}\n{getattr(e, 'summary', '')}".strip()
            records.append({
                "source_name": self.name,
                "source_type": "alert",
                "source_url": getattr(e, "link", None),
                "title": getattr(e, "title", None),
                "competitor": guess_competitor(text),
                "signal_type": "public evidence",
                "evidence_text": text[:4000],
                "summary": text[:300],
                "tags": ["google-alerts", "rss"],
                "raw": {"published": getattr(e, "published", None)},
            })
        return records or [{"source_name": self.name, "source_type": "alert", "source_url": rss_url, "evidence_text": "No entries parsed.", "raw": payload}]


class TalkwalkerAlertsAdapter:
    name = "talkwalker_alerts"

    async def ingest(self, payload: dict) -> list[dict]:
        rss_xml = payload.get("rss_xml")
        rss_url = payload.get("rss_url")
        if not rss_xml and not rss_url:
            return [{
                "source_name": self.name,
                "source_type": "alert",
                "source_url": None,
                "evidence_text": "Stub: provide rss_xml or rss_url from Talkwalker Alerts.",
                "raw": payload,
            }]
        feed = feedparser.parse(rss_xml or rss_url)
        records = []
        for e in feed.entries:
            text = f"{getattr(e, 'title', '')}\n{getattr(e, 'summary', '')}".strip()
            records.append({
                "source_name": self.name,
                "source_type": "alert",
                "source_url": getattr(e, "link", None),
                "title": getattr(e, "title", None),
                "competitor": guess_competitor(text),
                "signal_type": "public evidence",
                "evidence_text": text[:4000],
                "summary": text[:300],
                "tags": ["talkwalker-alerts", "rss"],
                "raw": {"published": getattr(e, "published", None)},
            })
        return records or [{"source_name": self.name, "source_type": "alert", "source_url": rss_url, "evidence_text": "No entries parsed.", "raw": payload}]


class VisualpingAdapter:
    name = "visualping"

    async def ingest(self, payload: dict) -> list[dict]:
        current_text = payload.get("current_text", "")
        previous_text = payload.get("previous_text", "")
        delta = payload.get("delta_text", "")
        evidence = delta or f"Visual change observed. Current excerpt: {current_text[:500]}"
        return [{
            "source_name": self.name,
            "source_type": "monitoring",
            "source_url": payload.get("source_url"),
            "title": payload.get("title", "Visualping change"),
            "competitor": guess_competitor(evidence),
            "signal_type": "historical change",
            "evidence_text": evidence[:4000],
            "summary": evidence[:300],
            "tags": ["visualping", "change-monitor"],
            "raw": {
                "current_text": current_text,
                "previous_text": previous_text,
                "change_score": payload.get("change_score"),
            },
        }]


class BrowseAIAdapter:
    name = "browse_ai"

    async def ingest(self, payload: dict) -> list[dict]:
        rows = payload.get("rows", [])
        if not rows:
            return [{
                "source_name": self.name,
                "source_type": "automation",
                "source_url": payload.get("source_url"),
                "evidence_text": "Stub: provide Browse AI rows or API export payload.",
                "raw": payload,
            }]
        records = []
        for row in rows:
            text = row.get("text") or row.get("description") or str(row)
            records.append({
                "source_name": self.name,
                "source_type": "automation",
                "source_url": row.get("url") or payload.get("source_url"),
                "title": row.get("title"),
                "competitor": guess_competitor(text),
                "signal_type": "public evidence",
                "evidence_text": text[:4000],
                "summary": text[:300],
                "tags": ["browse-ai"],
                "raw": row,
            })
        return records


class LinkedInImportAdapter:
    name = "linkedin"

    async def ingest(self, payload: dict) -> list[dict]:
        path = payload.get("import_path")
        entries = payload.get("entries", [])
        if path and not entries:
            file_path = Path(path)
            if file_path.exists():
                import json
                entries = json.loads(file_path.read_text(encoding="utf-8"))
        if not entries:
            return [{
                "source_name": self.name,
                "source_type": "manual_import",
                "source_url": None,
                "evidence_text": "Stub: provide LinkedIn event/newsletter entries JSON via payload.entries or payload.import_path.",
                "raw": payload,
            }]
        records = []
        for e in entries:
            text = f"{e.get('title', '')}\n{e.get('description', '')}".strip()
            records.append({
                "source_name": self.name,
                "source_type": "manual_import",
                "source_url": e.get("url"),
                "title": e.get("title"),
                "competitor": guess_competitor(text),
                "signal_type": "event signal",
                "evidence_text": text[:4000],
                "summary": text[:300],
                "tags": ["linkedin", e.get("kind", "event")],
                "raw": e,
            })
        return records


class YouTubeImportAdapter:
    name = "youtube"

    async def ingest(self, payload: dict) -> list[dict]:
        videos = payload.get("videos", [])
        if not videos:
            return [{
                "source_name": self.name,
                "source_type": "manual_import",
                "source_url": None,
                "evidence_text": "Stub: provide YouTube metadata/transcript snippets in payload.videos.",
                "raw": payload,
            }]
        records = []
        for video in videos:
            text = f"{video.get('title', '')}\n{video.get('transcript', '') or video.get('description', '')}".strip()
            records.append({
                "source_name": self.name,
                "source_type": "manual_import",
                "source_url": video.get("url"),
                "title": video.get("title"),
                "competitor": guess_competitor(text),
                "signal_type": "event signal",
                "evidence_text": text[:4000],
                "summary": text[:300],
                "tags": ["youtube", "event-recording"],
                "raw": video,
            })
        return records
