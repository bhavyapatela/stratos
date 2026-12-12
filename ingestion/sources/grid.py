"""Asynchronous client for GRID x Riot Open Access GraphQL APIs."""

from __future__ import annotations

import logging
from typing import Any

import httpx

from app.core.config import settings

logger = logging.getLogger(__name__)

CENTRAL_DATA_URL = "https://api-op.grid.gg/central-data/graphql"
SERIES_STATE_URL = "https://api-op.grid.gg/live-data-feed/series-state/graphql"

ALL_SERIES_QUERY = """
query AllSeries($first: Int!) {
  allSeries(first: $first, orderBy: StartTimeScheduled) {
    totalCount
    edges {
      node {
        id
        startTimeScheduled
        teams {
          baseInfo {
            id
            name
          }
        }
      }
    }
  }
}
""".strip()

SERIES_STATE_QUERY = """
query GetSeriesState($seriesId: ID!) {
  seriesState(id: $seriesId) {
    id
    started
    finished
    valid
    teams {
      name
      won
    }
    games {
      sequenceNumber
      finished
    }
  }
}
""".strip()


class GRIDClientError(Exception):
    """Raised when a GRID API request fails or is misconfigured."""


class GRIDClient:
    """Minimal, secure async client for GRID Open Access endpoints."""

    def __init__(
        self,
        api_key: str | None = None,
        timeout: float = 15.0,
        central_data_url: str = CENTRAL_DATA_URL,
        series_state_url: str = SERIES_STATE_URL,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        resolved_key = api_key or (
            settings.grid_api_key.get_secret_value() if settings.grid_api_key else None
        )
        if not resolved_key:
            raise GRIDClientError("GRID_API_KEY is not configured.")

        self._api_key = resolved_key
        self._timeout = httpx.Timeout(timeout, connect=5.0)
        self.central_data_url = central_data_url
        self.series_state_url = series_state_url
        self._transport = transport

    def _headers(self) -> dict[str, str]:
        return {
            "Content-Type": "application/json",
            "x-api-key": self._api_key,
        }

    async def _execute_graphql(
        self,
        url: str,
        query: str,
        variables: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {"query": query}
        if variables is not None:
            payload["variables"] = variables

        logger.info("Sending GRID GraphQL request", extra={"endpoint": url})

        try:
            async with httpx.AsyncClient(
                timeout=self._timeout,
                transport=self._transport,
            ) as client:
                response = await client.post(url, json=payload, headers=self._headers())
                response.raise_for_status()
        except httpx.TimeoutException as exc:
            logger.error("GRID request timed out", extra={"endpoint": url})
            raise GRIDClientError(f"GRID request timed out for {url}") from exc
        except httpx.HTTPStatusError as exc:
            status_code = exc.response.status_code
            logger.error(
                "GRID HTTP error",
                extra={"endpoint": url, "status_code": status_code},
            )
            raise GRIDClientError(
                f"GRID API returned HTTP {status_code} for {url}"
            ) from exc
        except httpx.RequestError as exc:
            logger.error("GRID network error", extra={"endpoint": url})
            raise GRIDClientError(f"GRID network error for {url}") from exc

        body = response.json()
        if body.get("errors"):
            logger.error(
                "GRID GraphQL error",
                extra={"endpoint": url, "error_count": len(body["errors"])},
            )
            raise GRIDClientError("GRID GraphQL query returned errors.")

        return body.get("data", {})

    async def execute_query(
        self,
        url: str,
        query: str,
        variables: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Execute a documented GraphQL query against a GRID endpoint."""
        return await self._execute_graphql(url, query, variables=variables)

    async def get_recent_series(self, first: int = 5) -> dict[str, Any]:
        """Fetch a small batch of recent series from Central Data."""
        data = await self._execute_graphql(
            self.central_data_url,
            ALL_SERIES_QUERY,
            variables={"first": first},
        )
        return data.get("allSeries", {})

    async def get_series_state(self, series_id: str) -> dict[str, Any]:
        """Fetch state snapshot for a specific series ID from Series State."""
        data = await self._execute_graphql(
            self.series_state_url,
            SERIES_STATE_QUERY,
            variables={"seriesId": series_id},
        )
        return data.get("seriesState", {})
