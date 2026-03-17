from __future__ import annotations

import asyncio

import praw

from app.adapters.ingestion.common import guess_competitor
from app.core.config import settings


class RedditAdapter:
    name = "reddit_praw"

    async def ingest(self, payload: dict) -> list[dict]:
        subreddit_name = payload.get("subreddit", "hardware")
        limit = int(payload.get("limit", 20))
        listing = payload.get("listing", "hot")

        if not (settings.reddit_client_id and settings.reddit_client_secret):
            return [{
                "source_name": self.name,
                "source_type": "community",
                "source_url": None,
                "evidence_text": "Reddit stub: missing REDDIT_CLIENT_ID/REDDIT_CLIENT_SECRET.",
                "raw": payload,
            }]

        def _fetch() -> list[dict]:
            reddit = praw.Reddit(
                client_id=settings.reddit_client_id,
                client_secret=settings.reddit_client_secret,
                user_agent=settings.reddit_user_agent,
            )
            subreddit = reddit.subreddit(subreddit_name)
            iterator = subreddit.hot(limit=limit)
            if listing == "new":
                iterator = subreddit.new(limit=limit)
            elif listing == "top":
                iterator = subreddit.top(limit=limit, time_filter=payload.get("time_filter", "week"))

            records = []
            for post in iterator:
                text = f"{post.title}\n{post.selftext or ''}".strip()
                records.append({
                    "source_name": self.name,
                    "source_type": "community",
                    "source_url": f"https://reddit.com{post.permalink}",
                    "title": post.title[:255],
                    "competitor": guess_competitor(text),
                    "signal_type": "community complaint" if any(k in text.lower() for k in ["issue", "problem", "pain", "friction"]) else "public evidence",
                    "evidence_text": text[:4000] or post.title,
                    "summary": text[:300],
                    "tags": ["reddit", subreddit_name, listing],
                    "raw": {
                        "id": post.id,
                        "score": post.score,
                        "num_comments": post.num_comments,
                        "created_utc": post.created_utc,
                        "author": str(post.author) if post.author else None,
                    },
                })
            return records

        records = await asyncio.to_thread(_fetch)
        if not records:
            records.append({
                "source_name": self.name,
                "source_type": "community",
                "source_url": f"https://reddit.com/r/{subreddit_name}",
                "evidence_text": f"No posts found for r/{subreddit_name}.",
                "raw": payload,
            })
        return records
