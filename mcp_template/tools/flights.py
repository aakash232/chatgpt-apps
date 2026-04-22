"""Flight search MCP tool — reads raw data from ``mcp_template/data/``."""

import json
from pathlib import Path

from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import BaseModel

from mcp_template.resources.flights_widget import WIDGET_URI

_FLIGHTS_PATH = Path(__file__).resolve().parents[1] / "data" / "flights.json"


class Flight(BaseModel):
    flight_number: str
    airline: str
    origin: str
    destination: str
    departure_time: str
    arrival_time: str
    status: str
    price: int


class FlightResult(BaseModel):
    flights: list[Flight]
    count: int
    message: str = ""


def _load_flights() -> list[dict]:
    with _FLIGHTS_PATH.open(encoding="utf-8") as f:
        return json.load(f)


def register_flights(mcp: FastMCP) -> None:
    rows = _load_flights()

    @mcp.tool(
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=False),
        structured_output=True,
        meta={"ui": {"resourceUri": WIDGET_URI}},
    )
    def get_flights(
        origin: str | None = None,
        destination: str | None = None,
    ) -> FlightResult:
        """Search for available flights. Optionally filter by origin and/or destination (e.g. ATL, MIA). For one flight's extras use get_flight_details; for seat grid use get_seat_map."""
        results = list(rows)

        if origin:
            results = [f for f in results if f["origin"].upper() == origin.upper()]
        if destination:
            results = [f for f in results if f["destination"].upper() == destination.upper()]

        if not results:
            return FlightResult(flights=[], count=0, message="No flights found matching your criteria.")

        return FlightResult(flights=[Flight(**f) for f in results], count=len(results))
