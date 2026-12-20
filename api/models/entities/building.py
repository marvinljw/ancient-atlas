from datetime import datetime

from pydantic import BaseModel


# One row of the buildings table. FastAPI uses it to validate data
# and to turn Python objects into JSON.
class Building(BaseModel):
    id: int
    style_id: int
    name: str
    building_type: str | None = None  # 'cathedral', 'amphitheatre'
    substyle: str | None = None  # 'French Gothic'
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
    wikidata_id: str | None = None  # 'Q2981'
    wikipedia_url: str | None = None
    created_at: datetime  # shown in Singapore time (+08:00)
    updated_at: datetime
