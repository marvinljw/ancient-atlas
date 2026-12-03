from pydantic import BaseModel


# One row of the style_features table ("Pointed arches", "Rib vaults", ...).
class StyleFeature(BaseModel):
    id: int
    style_id: int
    title: str
    description: str
    position: int  # display order, 0 first
