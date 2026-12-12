import asyncio

import pytest
from ingestion.sources.grid import GRIDClient

from app.core.config import settings

HAS_GRID_KEY = bool(
    settings.grid_api_key and settings.grid_api_key.get_secret_value().strip()
)


@pytest.mark.skipif(not HAS_GRID_KEY, reason="GRID_API_KEY is not configured")
def test_grid_open_access_connectivity_manual() -> None:
    """Manual integration test: Central Data -> Series State connectivity."""

    async def _run() -> None:
        client = GRIDClient()
        series_data = await client.get_recent_series(first=1)
        edges = series_data.get("edges", [])
        assert len(edges) > 0, "Expected at least one series from Central Data"

        series_id = edges[0]["node"]["id"]
        state_data = await client.get_series_state(series_id)
        assert state_data.get("id") == series_id

    asyncio.run(_run())
