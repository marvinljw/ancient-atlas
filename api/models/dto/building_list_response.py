from pydantic import BaseModel

from models.dto.building_summary_response import BuildingSummaryResponse


# What GET /buildings returns: one page of buildings plus what the frontend
# needs to draw a pager ("< 1 2 [3] 4 ... 13 >") and "312 buildings".
class BuildingListResponse(BaseModel):
    page: int  # this page, 1 = first
    page_size: int  # buildings per page
    total: int  # all matches, not just this page
    total_pages: int  # 0 when nothing matches
    items: list[BuildingSummaryResponse]  # this page, oldest first
