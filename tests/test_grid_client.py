import asyncio
import json

import httpx
import pytest
from ingestion.sources.grid import (
    CENTRAL_DATA_URL,
    SERIES_STATE_URL,
    GRIDClient,
    GRIDClientError,
)


def test_grid_client_requires_api_key(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("ingestion.sources.grid.settings.grid_api_key", None)
    with pytest.raises(GRIDClientError, match="GRID_API_KEY is not configured"):
        GRIDClient(api_key=None)


def test_get_recent_series_uses_x_api_key_header() -> None:
    captured_headers: dict[str, str] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured_headers.update(dict(request.headers))
        assert str(request.url) == CENTRAL_DATA_URL
        return httpx.Response(
            200,
            json={
                "data": {
                    "allSeries": {
                        "totalCount": 1,
                        "edges": [
                            {
                                "node": {
                                    "id": "series-123",
                                    "startTimeScheduled": "2026-01-01T00:00:00Z",
                                    "teams": [],
                                }
                            }
                        ],
                    }
                }
            },
        )

    client = GRIDClient(
        api_key="test-secret-key",
        transport=httpx.MockTransport(handler),
    )
    result = asyncio.run(client.get_recent_series(first=1))

    assert captured_headers.get("x-api-key") == "test-secret-key"
    assert "x-auth-key" not in captured_headers
    assert result["edges"][0]["node"]["id"] == "series-123"


def test_get_series_state_success() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert str(request.url) == SERIES_STATE_URL
        body = json.loads(request.content.decode("utf-8"))
        assert body["variables"] == {"seriesId": "series-123"}
        return httpx.Response(
            200,
            json={
                "data": {
                    "seriesState": {
                        "id": "series-123",
                        "started": True,
                        "finished": False,
                        "valid": True,
                        "teams": [{"name": "Team A", "won": False}],
                        "games": [{"sequenceNumber": 1, "finished": False}],
                    }
                }
            },
        )

    client = GRIDClient(
        api_key="test-secret-key",
        transport=httpx.MockTransport(handler),
    )
    result = asyncio.run(client.get_series_state("series-123"))

    assert result["id"] == "series-123"
    assert result["started"] is True


def test_grid_client_http_error_does_not_leak_key() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(401, json={"message": "Unauthorized"})

    client = GRIDClient(
        api_key="super-secret-do-not-leak",
        transport=httpx.MockTransport(handler),
    )
    with pytest.raises(GRIDClientError) as exc_info:
        asyncio.run(client.get_recent_series(first=1))

    assert "401" in str(exc_info.value)
    assert "super-secret-do-not-leak" not in str(exc_info.value)
