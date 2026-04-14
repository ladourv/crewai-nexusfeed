"""crewai-nexusfeed — CrewAI tools for LTL freight + ABC license data.

The BaseTool subclasses require ``crewai`` installed. Importing this
package top-level performs lazy imports so that ``crewai_nexusfeed.client``
can be used in environments without CrewAI.
"""
from .client import ABC_STATES, CARRIERS, NexusFeedError

__all__ = [
    "ABC_STATES",
    "CARRIERS",
    "NexusFeedError",
    "NexusFeedFreightTool",
    "NexusFeedLicenseTool",
]
__version__ = "0.1.0"


def __getattr__(name: str):
    if name in {"NexusFeedFreightTool", "NexusFeedLicenseTool"}:
        from . import tools

        return getattr(tools, name)
    raise AttributeError(f"module 'crewai_nexusfeed' has no attribute {name!r}")
