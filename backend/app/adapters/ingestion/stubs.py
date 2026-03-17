class StubAdapter:
    def __init__(self, name: str):
        self.name = name

    async def ingest(self, payload: dict) -> list[dict]:
        return [{
            "source_name": self.name,
            "source_type": payload.get("source_type", "manual"),
            "source_url": payload.get("source_url"),
            "title": payload.get("title", f"Stub ingestion for {self.name}"),
            "evidence_text": payload.get("text", f"Stub content for {self.name}. Replace with live integration."),
            "raw": payload,
        }]


def get_stubbed_connectors() -> dict[str, StubAdapter]:
    names = [
        "scrapy",
        "generic_crawler",
        "pdf_report",
    ]
    return {name: StubAdapter(name) for name in names}
