from pydantic import BaseModel

from models.entities.building_image import BuildingImage


# What GET /buildings returns for each building: only what a browse card and
# a map pin need. The long text (history, architects, ...) and the child
# lists stay on BuildingDetailResponse, so the list stays small.
class BuildingSummaryResponse(BaseModel):
    id: int
    style_id: int
    name: str
    building_type: str | None = None  # 'cathedral'
    city: str
    country: str
    year_built: int  # negative = BC; the card shows the century
    latitude: float  # map pins
    longitude: float
    is_featured: bool = False
    hero_image: BuildingImage | None = None  # photo at position 0; None if no photos yet
