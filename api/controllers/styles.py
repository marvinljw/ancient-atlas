from fastapi import APIRouter

from models.dto.style_response import StyleResponse
from services import styles as styles_service

router = APIRouter(prefix="/styles", tags=["styles"])


# --- Endpoints -------------------------------------------------------------
# Only a list endpoint: there are just 3 styles and the styles page shows
# them all at once, so one call returns everything, features included.
@router.get("")  # GET /styles
def list_styles() -> list[StyleResponse]:
    return styles_service.list_styles()
