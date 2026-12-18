# Service: business logic for styles. Combines each style with its features.
from models.dto.style_response import StyleResponse
from repositories import styles as styles_repo


def list_styles() -> list[StyleResponse]:
    return [
        StyleResponse(**style.model_dump(), features=styles_repo.get_style_features(style.id))
        for style in styles_repo.list_styles()
    ]
