"""CLI entrypoint for bounded VCT ingestion into PostgreSQL."""

from __future__ import annotations

import argparse
import asyncio
import logging
from datetime import UTC, datetime

from app.db.session import SessionLocal
from ingestion.pipeline import run_ingestion
from ingestion.sources.grid import GRIDClient

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
)


def main() -> None:
    parser = argparse.ArgumentParser(description="Ingest VCT series from GRID Open Access.")
    parser.add_argument("--start", default="2026-01-01T00:00:00Z", help="ISO start UTC")
    parser.add_argument("--end", default="2026-12-31T23:59:59Z", help="ISO end UTC")
    parser.add_argument("--max-series", type=int, default=0, help="Max series to ingest (0 = unlimited)")
    args = parser.parse_args()

    start_dt = datetime.fromisoformat(args.start.replace("Z", "+00:00")).astimezone(UTC)
    end_dt = datetime.fromisoformat(args.end.replace("Z", "+00:00")).astimezone(UTC)

    client = GRIDClient()
    with SessionLocal() as db:
        stats = asyncio.run(
            run_ingestion(
                db=db,
                client=client,
                start_date=start_dt,
                end_date=end_dt,
                max_series=args.max_series or None,
            )
        )
    print(
        f"Ingestion complete: inserted={stats.inserted}, updated={stats.updated}, "
        f"skipped={stats.skipped}, failed={stats.failed}"
    )


if __name__ == "__main__":
    main()
