from datetime import datetime

from pydantic import BaseModel


# What GET /stats returns: facts about the whole atlas for the home page
# ("Buildings 30 · Styles 3 · Countries 5 · Span 16 BC – 1386 · Last updated ...").
# Unlike GET /buildings total, these never change when the user filters.
class StatsResponse(BaseModel):
    buildings: int
    styles: int
    countries: int
    earliest_year: int | None  # negative = BC; None when there are no buildings
    latest_year: int | None
    last_updated: datetime | None  # newest updated_at of any building
