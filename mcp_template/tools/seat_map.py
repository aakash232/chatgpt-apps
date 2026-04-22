"""Seat map — data tool (no widget)."""

import json
from pathlib import Path

from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import BaseModel, Field

_FLIGHTS_PATH = Path(__file__).resolve().parents[1] / "data" / "flights.json"
_COLUMNS = ["A", "B", "C", "D", "E", "F"]
_NUM_ROWS = 24


def _seed(s: str) -> int:
    h = 0
    for c in s:
        h = (h * 31 + ord(c)) & 0xFFFFFFFF
    return h


class Seat(BaseModel):
    row: int
    column: str
    seat_class: str  # first | economy_plus | economy
    status: str  # available | occupied | blocked
    price_delta: int


class SeatMap(BaseModel):
    flight_number: str
    rows: int = _NUM_ROWS
    columns: list[str] = Field(default_factory=lambda: list(_COLUMNS))
    seats: list[Seat]


def _load_numbers() -> set[str]:
    with _FLIGHTS_PATH.open(encoding="utf-8") as f:
        return {r["flight_number"].upper() for r in json.load(f)}


def register_seat_map(mcp: FastMCP) -> None:
    valid = _load_numbers()

    @mcp.tool(
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=False),
        structured_output=True,
    )
    def get_seat_map(flight_number: str) -> SeatMap:
        """Return a mock seat grid for a flight. Use after get_flight_details when user picks seats."""
        key = flight_number.strip().upper()
        if key not in valid:
            raise ValueError(f"Unknown flight: {flight_number}")
        seats: list[Seat] = []
        base = _seed(key)
        for row in range(1, _NUM_ROWS + 1):
            for col in _COLUMNS:
                cell = base + row * 17 + ord(col)
                if row <= 2:
                    sclass, pd = "first", 120
                elif row <= 5:
                    sclass, pd = "economy_plus", 35
                else:
                    sclass, pd = "economy", 0
                if (cell % 11) < 3:
                    status = "occupied"
                elif col == "F" and row == 12:
                    status = "blocked"
                else:
                    status = "available"
                seats.append(
                    Seat(
                        row=row,
                        column=col,
                        seat_class=sclass,
                        status=status,
                        price_delta=pd if status == "available" else 0,
                    )
                )
        return SeatMap(flight_number=key, seats=seats)
