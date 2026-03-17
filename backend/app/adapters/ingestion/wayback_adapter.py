from __future__ import annotations

import difflib
import httpx
import waybackpy

from app.adapters.ingestion.common import extract_text_from_html, guess_competitor


class WaybackAdapter:
    name = "wayback"

    async def ingest(self, payload: dict) -> list[dict]:
        target_url = payload.get("source_url")
        user_agent = payload.get("user_agent", "IntelHubWaybackBot/0.1")
        if not target_url:
            return [{
                "source_name": self.name,
                "source_type": "historical",
                "source_url": None,
                "evidence_text": "Wayback ingestion requires source_url.",
                "raw": payload,
            }]

        try:
            archive = waybackpy.Url(target_url, user_agent)
            latest = archive.newest()
            try:
                previous = archive.near(
                    year=latest.timestamp.year,
                    month=latest.timestamp.month,
                    day=max(1, latest.timestamp.day - 30),
                    hour=latest.timestamp.hour,
                    minute=latest.timestamp.minute,
                )
            except Exception:
                previous = None
        except Exception as exc:
            return [{
                "source_name": self.name,
                "source_type": "historical",
                "source_url": target_url,
                "evidence_text": f"Wayback lookup failed: {exc}",
                "raw": payload,
            }]

        async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:
            latest_html = (await client.get(latest.archive_url)).text
            prev_html = (await client.get(previous.archive_url)).text if previous else ""

        latest_text = extract_text_from_html(latest_html)
        prev_text = extract_text_from_html(prev_html)

        diff_lines = list(difflib.unified_diff(
            prev_text.splitlines(),
            latest_text.splitlines(),
            fromfile="previous",
            tofile="latest",
            lineterm="",
            n=2,
        ))
        diff_excerpt = "\n".join(diff_lines[:200])

        evidence = diff_excerpt or "No material textual diff detected in sampled snapshots."
        return [{
            "source_name": self.name,
            "source_type": "historical",
            "source_url": target_url,
            "title": f"Wayback comparison for {target_url}",
            "competitor": guess_competitor(latest_text),
            "signal_type": "historical change",
            "evidence_text": evidence[:4000],
            "summary": evidence[:300],
            "tags": ["wayback", "change-detection"],
            "raw": {
                "latest_archive_url": latest.archive_url,
                "previous_archive_url": previous.archive_url if previous else None,
                "latest_timestamp": str(latest.timestamp),
                "previous_timestamp": str(previous.timestamp) if previous else None,
            },
        }]
