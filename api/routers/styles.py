from fastapi import APIRouter

from db import styles as styles_db
from models.style import Style

router = APIRouter(prefix="/styles", tags=["styles"])


# --- Endpoints -------------------------------------------------------------
# Only a list endpoint: there are just 3 styles and the styles page shows
# them all at once, so one call returns everything, features included.
@router.get("")  # GET /styles
def list_styles() -> list[Style]:
    return styles_db.list_styles()
