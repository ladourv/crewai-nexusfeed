# crewai-nexusfeed

> [!WARNING]
> **NexusFeed is discontinued (December 2026).** The hosted API at `api.nexusfeed.dev` is offline and the `nexusfeed.dev` domain will not be renewed. This repository is archived for reference only — do not point it at any `nexusfeed.dev` URL.

CrewAI tools for **LTL fuel surcharges** and **ABC liquor license compliance**, powered by [NexusFeed](https://nexusfeed.dev).

```python
from crewai import Agent, Task, Crew
from crewai_nexusfeed import NexusFeedFreightTool, NexusFeedLicenseTool

freight_auditor = Agent(
    role="Freight Invoice Auditor",
    goal="Verify fuel surcharge line items on LTL invoices.",
    backstory="Ten years auditing freight invoices for 3PLs.",
    tools=[NexusFeedFreightTool()],
)

compliance_officer = Agent(
    role="Beverage Alcohol Compliance Officer",
    goal="Confirm retailer and bar liquor licenses are active before distribution.",
    backstory="Former state ABC investigator.",
    tools=[NexusFeedLicenseTool()],
)
```

## Why this exists

**Zero freight and zero compliance tools exist in the CrewAI ecosystem today.** Every freight broker, factoring company, distributor, and marketplace eventually needs:

- Real-time LTL fuel surcharges across 10 US carriers (ODFL, SAIA, ESTES, ABF, RLC, TFORCE, XPO, SEFL, AVERITT, FEDEX)
- Liquor license verification for CA, TX, NY, FL, IL

This package drops both into any CrewAI agent.

## Install

```bash
pip install crewai-nexusfeed
```

## API key

Get a free key (100 calls/day) at [nexusfeed.dev](https://nexusfeed.dev). Pass explicitly or via `NEXUSFEED_API_KEY` env var:

```python
tool = NexusFeedFreightTool(api_key="sk_live_...")
# or
import os; os.environ["NEXUSFEED_API_KEY"] = "sk_live_..."
tool = NexusFeedFreightTool()
```

## `NexusFeedFreightTool`

| | |
|---|---|
| **Tool name** | `nexusfeed_freight_fuel_surcharge` |
| **Args** | `carrier: Literal["ODFL","SAIA","ESTES","ABF","RLC","TFORCE","XPO","SEFL","AVERITT","FEDEX"]`, `weeks: int = 1` |
| **Returns (str)** | JSON: `{carrier, weeks: [{effective_date, fuel_surcharge_pct, doe_diesel_price_usd}], _verifiability: {...}}` |

## `NexusFeedLicenseTool`

| | |
|---|---|
| **Tool name** | `nexusfeed_abc_license_search` |
| **Args** | `state: Literal["CA","TX","NY","FL","IL"]`, at least one of `dba_name`, `owner_name`, `address` |
| **Returns (str)** | JSON: `{state, results: [{license_number, status, expiration_date, owner_name, address, ...}], _verifiability: {...}}` |

## Example: freight audit crew

```python
from crewai import Agent, Task, Crew, Process
from crewai_nexusfeed import NexusFeedFreightTool

auditor = Agent(
    role="Freight Invoice Auditor",
    goal="Detect invoice mismatches between charged and published fuel surcharge.",
    backstory="Audits ~200 LTL invoices per week.",
    tools=[NexusFeedFreightTool()],
    verbose=True,
)

task = Task(
    description="Look up ODFL's current fuel surcharge and flag if the invoice rate (42.1%) is overstated.",
    expected_output="A short verdict: OK or OVERCHARGE with the official rate and source URL.",
    agent=auditor,
)

Crew(agents=[auditor], tasks=[task], process=Process.sequential).kickoff()
```

## Provenance

Every response includes `_verifiability`:

- `source_timestamp` (when extraction ran)
- `extraction_confidence` (0.0–1.0)
- `raw_data_evidence_url` (upstream page)
- `extraction_method` (`api_mirror` / `structured_parse` / `playwright_dom`)

Agents should check `extraction_confidence >= 0.9` before acting on a value.

## Direct HTTP client

If you want the HTTP calls without CrewAI installed, import from `crewai_nexusfeed.client`:

```python
from crewai_nexusfeed.client import fetch_fuel_surcharge, search_abc_licenses

fetch_fuel_surcharge("ODFL", weeks=4, api_key="sk_live_...")
```

## License

MIT.
