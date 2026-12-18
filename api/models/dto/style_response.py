from datetime import datetime

from pydantic import BaseModel

from models.entities.style_feature import StyleFeature


# What GET /styles returns for each style. Fields are listed out in full
# (not inherited from the Style entity) so the API response is visible here
# and can change without touching the table model.
class StyleResponse(BaseModel):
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
    created_at: datetime
    updated_at: datetime
    features: list[StyleFeature]  # from the style_features table
