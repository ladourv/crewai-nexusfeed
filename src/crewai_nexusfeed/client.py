"""HTTP client for NexusFeed.

Pure httpx — no CrewAI dependency. Keeps HTTP logic testable without
pulling in CrewAI's full runtime.
"""
from __future__ import annotations

import os
from typing import Any

import httpx

API_BASE_DEFAULT = "https://api.nexusfeed.dev"
USER_AGENT = "crewai-nexusfeed/0.1.0"

CARRIERS = (
    "ODFL",
    "SAIA",
    "ESTES",
    "ABF",
    "RLC",
    "TFORCE",
    "XPO",
    "SEFL",
    "AVERITT",
    "FEDEX",
)

ABC_STATES = ("CA", "TX", "NY", "FL", "IL")


class NexusFeedError(RuntimeError):
    """Raised when a NexusFeed API call fails."""


def _resolve_api_key(explicit: str | None) -> str:
    key = explicit or os.environ.get("NEXUSFEED_API_KEY")
    if not key:
        raise NexusFeedError(
            "NexusFeed API key required. Pass api_key= to the tool or set "
            "NEXUSFEED_API_KEY. Get a free key at https://nexusfeed.dev."
        )
    return key


def _headers(api_key: str) -> dict[str, str]:
    return {"X-API-Key": api_key, "User-Agent": USER_AGENT}


def _raise_for_status(resp: httpx.Response) -> None:
    if resp.status_code >= 400:
        raise NexusFeedError(f"NexusFeed {resp.status_code}: {resp.text[:300]}")


def fetch_fuel_surcharge(
    carrier: str,
    weeks: int = 1,
    *,
    api_key: str | None = None,
    api_base: str = API_BASE_DEFAULT,
    timeout: float = 15.0,
) -> dict[str, Any]:
    """Call NexusFeed and return the raw LTL fuel surcharge JSON."""
    if carrier not in CARRIERS:
        raise NexusFeedError(
            f"Unknown carrier {carrier!r}. Supported: {', '.join(CARRIERS)}"
        )
    key = _resolve_api_key(api_key)
    with httpx.Client(timeout=timeout) as client:
        resp = client.get(
            f"{api_base}/v1/ltl/fuel-surcharge",
            params={"carriers": carrier, "weeks": weeks},
            headers=_headers(key),
        )
    _raise_for_status(resp)
    return resp.json()


def search_abc_licenses(
    state: str,
    *,
    dba_name: str | None = None,
    owner_name: str | None = None,
    address: str | None = None,
    api_key: str | None = None,
    api_base: str = API_BASE_DEFAULT,
    timeout: float = 30.0,
) -> dict[str, Any]:
    """Call NexusFeed and return the raw ABC license search JSON."""
    if state not in ABC_STATES:
        raise NexusFeedError(
            f"Unsupported state {state!r}. Supported: {', '.join(ABC_STATES)}"
        )
    filters = {k: v for k, v in {
        "dba_name": dba_name,
        "owner_name": owner_name,
        "address": address,
    }.items() if v}
    if not filters:
        raise NexusFeedError(
            "At least one of dba_name, owner_name, or address is required."
        )
    key = _resolve_api_key(api_key)
    with httpx.Client(timeout=timeout) as client:
        resp = client.get(
            f"{api_base}/v1/abc/search",
            params={"state": state, **filters},
            headers=_headers(key),
        )
    _raise_for_status(resp)
    return resp.json()
