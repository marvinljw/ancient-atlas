from fastapi import APIRouter

from db import styles as styles_db
from models.dto.style import StyleResponse

router = APIRouter(prefix="/styles", tags=["styles"])


# --- Endpoints -------------------------------------------------------------
# Only a list endpoint: there are just 3 styles and the styles page shows
# them all at once, so one call returns everything, features included.
@router.get("")  # GET /styles
def list_styles() -> list[StyleResponse]:
    # db layer returns entities (table rows); here we combine them into DTOs
    return [
        StyleResponse(**style.model_dump(), features=styles_db.get_style_features(style.id))
        for style in styles_db.list_styles()
    ]
