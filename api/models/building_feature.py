from typing import Literal

from pydantic import BaseModel


# One row of the building_features table.
# From Wikidata parts when available, otherwise AI-drafted.
class BuildingFeature(BaseModel):
    id: int
    building_id: int
    title: str
    description: str | None = None
    image_url: str | None = None
    source: Literal["wikidata", "ai"]
    wikidata_id: str | None = None  # the part's own item, e.g. 'Q63170328'
