from datetime import datetime

from pydantic import BaseModel


# One row of the styles table.
class Style(BaseModel):
    id: int
    name: str  # 'gothic'
    summary: str
    start_year: int  # negative = BC
    end_year: int
    arches: str
    ceilings: str
    walls: str
    windows: str
    weight_carried_by: str
    built_for: str
    construction: str
    history: str
    image_url: str | None = None
    image_caption: str | None = None
    created_at: datetime  # shown in Singapore time (+08:00)
    updated_at: datetime
