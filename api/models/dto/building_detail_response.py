from datetime import datetime

from pydantic import BaseModel

from models.entities.building_feature import BuildingFeature
from models.entities.building_height import BuildingHeight
from models.entities.building_image import BuildingImage


# What GET /buildings/{id} returns: the building plus its child rows,
# everything the detail page needs in one request. Fields are listed out in
# full (not inherited from the Building entity), like StyleResponse.
class BuildingDetailResponse(BaseModel):
    id: int
    style_id: int
    name: str
    building_type: str | None = None
    substyle: str | None = None
    summary: str | None = None
    history: str | None = None
    city: str
    country: str
    year_built: int  # negative = BC
    is_year_built_approx: bool = False  # true = shown as "c. 128"
    materials: list[str] = []
    architects: list[str] = []
    latitude: float
    longitude: float
    wikidata_id: str | None = None
    wikipedia_url: str | None = None
    created_at: datetime
    updated_at: datetime
    images: list[BuildingImage]  # hero photo (position 0) first
    heights: list[BuildingHeight]  # tallest first; may be empty
    features: list[BuildingFeature]  # from Wikidata parts, or AI-drafted
