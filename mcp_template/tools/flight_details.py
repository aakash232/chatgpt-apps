"""Flight details — data tool (no widget)."""

import json
from pathlib import Path

from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import BaseModel, Field

from mcp_template.tools.flights import Flight

_FLIGHTS_PATH = Path(__file__).resolve().parents[1] / "data" / "flights.json"


def _seed(s: str) -> int:
    h = 0
    for c in s:
        h = (h * 31 + ord(c)) & 0xFFFFFFFF
    return h


class FlightDetails(Flight):
    aircraft: str
    duration_min: int
    gate: str
    terminal: str
    baggage_allowance: str
    amenities: list[str] = Field(default_factory=list)


def _load_rows() -> list[dict]:
    with _FLIGHTS_PATH.open(encoding="utf-8") as f:
        return json.load(f)


def _extras(flight_number: str) -> dict:
    s = _seed(flight_number)
    aircraft = ["737-800", "737 MAX 8", "A320neo"][s % 3]
    duration_min = 75 + (s % 90)
    gate = f"{chr(65 + (s % 20))}{(s % 18) + 1}"
    terminal = ["A", "B", "C", "D"][s % 4]
    baggage = ["1 carry-on", "2 checked bags included", "1 personal + 1 carry-on"][s % 3]
    pool = ["Wi-Fi", "Power outlets", "Complimentary snacks", "Extra legroom rows", "Live TV"]
    amenities = [pool[(s + i) % len(pool)] for i in range(3)]
    return {
        "aircraft": aircraft,
        "duration_min": duration_min,
        "gate": gate,
        "terminal": terminal,
        "baggage_allowance": baggage,
        "amenities": amenities,
    }


def register_flight_details(mcp: FastMCP) -> None:
    rows = _load_rows()
    by_fn = {r["flight_number"].upper(): r for r in rows}

    @mcp.tool(
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=False),
        structured_output=True,
    )
    def get_flight_details(flight_number: str) -> FlightDetails:
        """Return extended details for one flight (aircraft, gate, amenities). Use after get_flights."""
        key = flight_number.strip().upper()
        base = by_fn.get(key)
        if not base:
            raise ValueError(f"Unknown flight: {flight_number}")
        return FlightDetails(**base, **_extras(key))
