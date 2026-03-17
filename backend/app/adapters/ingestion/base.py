from typing import Any, Protocol


class IngestionAdapter(Protocol):
    name: str

    async def ingest(self, payload: dict[str, Any]) -> list[dict[str, Any]]: ...
