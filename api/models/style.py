from datetime import datetime
from typing import Literal

from pydantic import BaseModel

# The allowed style names, defined once and reused by the Building model.
# To add a style later (e.g. "greek"), change only this line.
StyleName = Literal["roman", "romanesque", "gothic"]


# Describes one architectural style.
class Style(BaseModel):
    id: int
    name: StyleName
    start_year: int  # roughly when the style began; negative = BC
    end_year: int  # roughly when it faded out; negative = BC
    construction: str  # how buildings in this style were built (techniques, materials)
    history: str  # the story of the style: where it came from, why it mattered
    created_at: datetime  # when this record was added to our atlas (UTC)
