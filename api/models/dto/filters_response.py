from pydantic import BaseModel

from models.dto.style_option import StyleOption


# What GET /filters returns: the options for the home page filter bar.
# Countries and centuries come from the buildings themselves, so every option
# has at least one result.
class FiltersResponse(BaseModel):
    styles: list[StyleOption]  # oldest style first
    countries: list[str]  # A to Z, no duplicates
    centuries: list[int]  # oldest first; negative = BC, e.g. -1 = 1st century BC
