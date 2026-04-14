"""CrewAI BaseTool wrappers. Requires `crewai` installed at runtime.

Imports of this module pull in CrewAI. If you only need the raw HTTP
client, import from ``crewai_nexusfeed.client`` instead.
"""
from __future__ import annotations

import json
from typing import Literal

from crewai.tools import BaseTool
from pydantic import BaseModel, Field

from .client import (
    API_BASE_DEFAULT,
    NexusFeedError,
    fetch_fuel_surcharge,
    search_abc_licenses,
)


class FreightToolInput(BaseModel):
    carrier: Literal[
        "ODFL", "SAIA", "ESTES", "ABF", "RLC",
        "TFORCE", "XPO", "SEFL", "AVERITT", "FEDEX",
    ] = Field(
        description="LTL carrier code. One of: ODFL, SAIA, ESTES, ABF, RLC, TFORCE, XPO, SEFL, AVERITT, FEDEX."
    )
    weeks: int = Field(
        default=1,
        ge=1,
        le=26,
        description="Number of weeks of history to return (1–26).",
    )


class LicenseToolInput(BaseModel):
    state: Literal["CA", "TX", "NY", "FL", "IL"] = Field(
        description="Two-letter US state code. Supported: CA, TX, NY, FL, IL."
    )
    dba_name: str | None = Field(default=None, description="Trade name / DBA (partial match).")
    owner_name: str | None = Field(default=None, description="License owner name (partial match).")
    address: str | None = Field(default=None, description="Street address or city.")


class NexusFeedFreightTool(BaseTool):
    """CrewAI tool to look up real-time LTL fuel surcharge rates by carrier."""

    name: str = "nexusfeed_freight_fuel_surcharge"
    description: str = (
        "Get the current fuel surcharge percentage for a US LTL freight carrier "
        "(ODFL, SAIA, ESTES, ABF, RLC, TFORCE, XPO, SEFL, AVERITT, FEDEX). "
        "Returns effective date, surcharge %, DOE diesel price, and a verifiable "
        "source URL. Use this before confirming any LTL freight invoice or quote."
    )
    args_schema: type[BaseModel] = FreightToolInput

    api_key: str | None = None
    api_base: str = API_BASE_DEFAULT
    timeout: float = 15.0

    def _run(self, carrier: str, weeks: int = 1) -> str:
        try:
            payload = fetch_fuel_surcharge(
                carrier,
                weeks,
                api_key=self.api_key,
                api_base=self.api_base,
                timeout=self.timeout,
            )
        except NexusFeedError as exc:
            return json.dumps({"error": str(exc)})
        return json.dumps(payload)


class NexusFeedLicenseTool(BaseTool):
    """CrewAI tool to verify ABC liquor license status in CA, TX, NY, FL, IL."""

    name: str = "nexusfeed_abc_license_search"
    description: str = (
        "Verify a business's liquor license status by searching the state ABC "
        "database (CA, TX, NY, FL, IL). Returns license number, type, status "
        "(ACTIVE/SUSPENDED/EXPIRED/REVOKED), expiration, and owner. Provide at "
        "least one of dba_name, owner_name, or address."
    )
    args_schema: type[BaseModel] = LicenseToolInput

    api_key: str | None = None
    api_base: str = API_BASE_DEFAULT
    timeout: float = 30.0

    def _run(
        self,
        state: str,
        dba_name: str | None = None,
        owner_name: str | None = None,
        address: str | None = None,
    ) -> str:
        try:
            payload = search_abc_licenses(
                state,
                dba_name=dba_name,
                owner_name=owner_name,
                address=address,
                api_key=self.api_key,
                api_base=self.api_base,
                timeout=self.timeout,
            )
        except NexusFeedError as exc:
            return json.dumps({"error": str(exc)})
        return json.dumps(payload)
