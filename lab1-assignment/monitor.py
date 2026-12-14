#!/usr/bin/env python3
"""Checks three local services every two seconds."""
import asyncio
import time
from dataclasses import dataclass

import httpx

URLS = {
    "8001": "http://127.0.0.1:8001/health",
    "8002": "http://127.0.0.1:8002/health",
    "8003": "http://127.0.0.1:8003/health",
}

INTERVAL_SECONDS = 2.0
TIMEOUT_SECONDS = 1.5
SLOW_THRESHOLD_SECONDS = 0.5
FAILURES_TO_DECLARE_DOWN = 3


@dataclass
class ServiceState:
    consecutive_failures: int = 0
    is_down: bool = False


async def check_service(client: httpx.AsyncClient, name: str, url: str,
                        state: ServiceState) -> str:
    started = time.perf_counter()
    try:
        response = await client.get(url)
        elapsed = time.perf_counter() - started
        response.raise_for_status()
        data = response.json()
        if data.get("status") != "ok":
            raise ValueError("unexpected health response")

        state.consecutive_failures = 0
        state.is_down = False
        label = "SLOW" if elapsed > SLOW_THRESHOLD_SECONDS else "UP"
        return f"{name}: {label} ({elapsed * 1000:.0f} ms)"
    except (httpx.HTTPError, ValueError):
        state.consecutive_failures += 1
        if state.consecutive_failures >= FAILURES_TO_DECLARE_DOWN:
            state.is_down = True

        if state.is_down:
            return (f"{name}: DOWN "
                    f"({state.consecutive_failures} consecutive failures)")
        return (f"{name}: CHECK FAILED "
                f"({state.consecutive_failures}/"
                f"{FAILURES_TO_DECLARE_DOWN}; not DOWN yet)")


async def main():
    states = {name: ServiceState() for name in URLS}
    timeout = httpx.Timeout(TIMEOUT_SECONDS)

    async with httpx.AsyncClient(timeout=timeout) as client:
        round_number = 1
        try:
            while True:
                round_started = time.perf_counter()
                results = await asyncio.gather(*(
                    check_service(client, name, url, states[name])
                    for name, url in URLS.items()
                ))
                stamp = time.strftime("%H:%M:%S")
                print(f"[{stamp}] Round {round_number}: " + " | ".join(results),
                      flush=True)
                round_number += 1

                # Keep approximately two seconds between round starts.
                elapsed = time.perf_counter() - round_started
                await asyncio.sleep(max(0.0, INTERVAL_SECONDS - elapsed))
        except KeyboardInterrupt:
            print("\nMonitor stopped.")


if __name__ == "__main__":
    asyncio.run(main())
