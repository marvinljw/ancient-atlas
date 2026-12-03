from pydantic import BaseModel


# One row of the building_images table. position 0 = hero photo.
class BuildingImage(BaseModel):
    id: int
    building_id: int
    url: str  # Wikimedia Commons link
    caption: str | None = None
    author: str | None = None
    licence: str | None = None
    position: int
