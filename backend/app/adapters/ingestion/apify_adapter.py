from __future__ import annotations

import httpx

from app.adapters.ingestion.common import guess_competitor
from app.core.config import settings


class ApifyAdapter:
    name = "apify"

    async def ingest(self, payload: dict) -> list[dict]:
        # Check if items are already provided (manual dataset upload)
        if "items" in payload:
            items = payload.get("items", [])
            if not isinstance(items, list):
                items = [items]
            
            records: list[dict] = []
            for item in items:
                text = item.get("text") or item.get("description") or item.get("title") or str(item)[:500]
                url = item.get("url") or item.get("sourceUrl")
                records.append({
                    "source_name": self.name,
                    "source_type": "api",
                    "source_url": url,
                    "title": item.get("title"),
                    "competitor": guess_competitor(text),
                    "signal_type": "public evidence",
                    "evidence_text": text,
                    "summary": text[:300] if text else "",
                    "tags": ["apify", "manual"],
                    "raw": item,
                })
            
            return records if records else [{
                "source_name": self.name,
                "source_type": "api",
                "source_url": None,
                "evidence_text": "No valid items in provided dataset.",
                "raw": payload,
            }]
        
        # Otherwise, fetch from Apify API
        actor_id = payload.get("actor_id", "")
        run_id = payload.get("run_id")
        max_items = int(payload.get("max_items", 25))
        token = settings.apify_api_token

        if not token or (not actor_id and not run_id):
            return [{
                "source_name": self.name,
                "source_type": "api",
                "source_url": None,
                "signal_type": "public evidence",
                "evidence_text": "Apify stub: provide APIFY_API_TOKEN and actor_id or run_id.",
                "raw": payload,
            }]

        headers = {"Authorization": f"Bearer {token}"}
        timeout = httpx.Timeout(40.0, connect=10.0)
        async with httpx.AsyncClient(timeout=timeout, headers=headers) as client:
            dataset_id = payload.get("dataset_id")
            if run_id and not dataset_id:
                run_resp = await client.get(f"https://api.apify.com/v2/actor-runs/{run_id}")
                run_resp.raise_for_status()
                dataset_id = run_resp.json().get("data", {}).get("defaultDatasetId")

            if actor_id and not dataset_id:
                run_input = payload.get("run_input", {})
                start_resp = await client.post(f"https://api.apify.com/v2/acts/{actor_id}/runs", json=run_input)
                start_resp.raise_for_status()
                run_data = start_resp.json().get("data", {})
                run_id = run_data.get("id")
                dataset_id = run_data.get("defaultDatasetId")

            if not dataset_id:
                return [{
                    "source_name": self.name,
                    "source_type": "api",
                    "source_url": None,
                    "evidence_text": "Apify run started but dataset_id missing.",
                    "raw": {"actor_id": actor_id, "run_id": run_id},
                }]

            items_resp = await client.get(
                f"https://api.apify.com/v2/datasets/{dataset_id}/items",
                params={"limit": max_items, "clean": "true", "desc": "true"},
            )
            items_resp.raise_for_status()
            items = items_resp.json() if isinstance(items_resp.json(), list) else []

        records: list[dict] = []
        for item in items:
            text = item.get("text") or item.get("description") or item.get("title") or str(item)[:500]
            url = item.get("url") or item.get("sourceUrl")
            records.append({
                "source_name": self.name,
                "source_type": "api",
                "source_url": url,
                "title": item.get("title"),
                "competitor": guess_competitor(text),
                "signal_type": "public evidence",
                "evidence_text": text,
                "summary": text[:300],
                "tags": ["apify"],
                "raw": item,
            })

        if not records:
            records.append({
                "source_name": self.name,
                "source_type": "api",
                "source_url": None,
                "signal_type": "public evidence",
                "evidence_text": "Apify returned no items.",
                "raw": {"actor_id": actor_id, "run_id": run_id, "dataset_id": dataset_id},
            })
        return records
