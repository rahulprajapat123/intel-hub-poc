from __future__ import annotations

from app.adapters.ingestion.generic_webpage_adapter import GenericWebpageAdapter


class CRNAdapter(GenericWebpageAdapter):
    name = "crn"

    async def ingest(self, payload: dict) -> list[dict]:
        records = await super().ingest(payload)
        for r in records:
            tags = list(r.get("tags", []))
            tags.extend(["crn", "industry-news"])
            r["tags"] = list(dict.fromkeys(tags))
            r["source_name"] = self.name
            r["source_type"] = payload.get("source_type", "news")
            if "signal_type" not in r or not r["signal_type"]:
                r["signal_type"] = "explicit announcement"
        return records
