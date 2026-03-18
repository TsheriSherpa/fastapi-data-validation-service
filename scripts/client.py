"""Async stress-test client for the /validate endpoint.

Usage:
    python scripts/client.py [--url URL] [--csv PATH] [--concurrency N]

Defaults:
    --url         http://127.0.0.1:8000/validate
    --csv         scripts/mock_data.csv
    --concurrency 50
"""

import argparse
import asyncio
import csv
import time
from collections import Counter
from pathlib import Path

import httpx


def parse_args() -> argparse.Namespace:
    """Parse and return command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Async stress-test client for the validation API."
    )
    parser.add_argument(
        "--url",
        default="http://127.0.0.1:8000/validate",
        help="Full URL of the /validate endpoint.",
    )
    parser.add_argument(
        "--csv",
        default=str(Path(__file__).parent / "mock_data.csv"),
        help="Path to the CSV file containing test records.",
    )
    parser.add_argument(
        "--concurrency",
        type=int,
        default=50,
        help="Maximum number of in-flight requests at a time.",
    )
    return parser.parse_args()


def load_csv(path: str) -> list[dict]:
    """Read all rows from the CSV into a list of dicts."""
    records = []
    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            records.append(
                {
                    "full_name": row["full_name"],
                    "email": row["email"],
                    "phone": row["phone"],
                }
            )
    return records


async def send_request(
    client: httpx.AsyncClient,
    url: str,
    payload: dict,
    semaphore: asyncio.Semaphore,
    results: list,
) -> None:
    """Send one POST request, respecting the concurrency semaphore."""
    async with semaphore:
        try:
            response = await client.post(url, json=payload, timeout=30.0)
            results.append(
                {
                    "status": response.status_code,
                    "success": response.json().get("success", False),
                }
            )
        except httpx.RequestError as exc:
            results.append(
                {"status": "error", "success": False, "error": str(exc)}
            )


async def run(
    url: str,
    records: list[dict],
    concurrency: int,
) -> list[dict]:
    """Send all records concurrently and return the collected results."""
    semaphore = asyncio.Semaphore(concurrency)
    results: list = []

    limits = httpx.Limits(
        max_connections=concurrency,
        max_keepalive_connections=concurrency,
    )
    async with httpx.AsyncClient(limits=limits) as client:
        tasks = [
            asyncio.create_task(
                send_request(client, url, record, semaphore, results)
            )
            for record in records
        ]
        completed = 0
        for coro in asyncio.as_completed(tasks):
            await coro
            completed += 1
            if completed % 100 == 0 or completed == len(tasks):
                print(
                    f"\r  Progress: {completed}/{len(tasks)} requests…",
                    end="",
                    flush=True,
                )
    print()
    return results


def main() -> None:
    """Entry point: load CSV, send requests, print summary."""
    args = parse_args()

    csv_path = Path(args.csv)
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")

    records = load_csv(str(csv_path))
    total = len(records)
    print(f"Loaded {total} records from {csv_path}")
    print(f"Target URL  : {args.url}")
    print(f"Concurrency : {args.concurrency} simultaneous requests")
    print("-" * 50)

    start = time.perf_counter()
    results = asyncio.run(run(args.url, records, args.concurrency))
    elapsed = time.perf_counter() - start

    status_counts: Counter = Counter(r["status"] for r in results)
    success_count = sum(1 for r in results if r.get("success"))
    error_count = sum(1 for r in results if not r.get("success"))
    network_errors = sum(
        1 for r in results if r.get("status") == "error"
    )

    print("-" * 50)
    print(f"Total records   : {total}")
    print(f"Elapsed time    : {elapsed:.2f}s")
    print(f"Throughput      : {total / elapsed:.1f} req/s")
    print()
    print("HTTP status breakdown:")
    for code, count in sorted(
        status_counts.items(), key=lambda x: str(x[0])
    ):
        print(f"  {code}: {count}")
    print()
    print(f"Validation passed : {success_count}")
    print(f"Validation failed : {error_count - network_errors}")
    print(f"Network errors    : {network_errors}")


if __name__ == "__main__":
    main()
