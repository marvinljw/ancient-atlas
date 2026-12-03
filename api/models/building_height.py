from datetime import date

from pydantic import BaseModel


# One row of the building_heights table (towers 69 m, spire 90 m, ...).
class BuildingHeight(BaseModel):
    id: int
    building_id: int
    height: float  # metres
    part: str | None = None  # 'tower', 'spire'; None = whole building
    end_date: date | None = None  # when it stopped being true
