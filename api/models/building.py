from datetime import datetime

from pydantic import BaseModel

from models.style import StyleName


# Describes the shape of one building. FastAPI uses it to validate data
# and to turn Python objects into JSON.
class Building(BaseModel):
    id: int
    name: str
    style: StyleName  # only the style names listed in models/style.py
    country: str
    year_built: int  # negative = BC, e.g. -16 for 16 BC
    created_at: datetime  # when this record was added to our atlas (UTC)
