# Service: business logic for buildings. Controllers call these functions;
# these call the repository and turn its entities (table rows) into DTOs.
# No HTTP here (no status codes, no HTTPException): that stays in the controller.
from models.dto.building_detail_response import BuildingDetailResponse
from models.dto.building_summary_response import BuildingSummaryResponse
from repositories import buildings as buildings_repo


def list_buildings(query=None, style_id=None, country=None, century=None) -> list[BuildingSummaryResponse]:
    """Buildings matching the filters, each with only its hero photo (not the full gallery)."""
    return [
        BuildingSummaryResponse(
            **building.model_dump(include=set(BuildingSummaryResponse.model_fields)),
            hero_image=buildings_repo.get_hero_image(building.id),
        )
        for building in buildings_repo.search_buildings(query, style_id, country, century)
    ]


def get_building(building_id: int) -> BuildingDetailResponse | None:
    """The building with its photos, heights and features, or None if not found."""
    building = buildings_repo.get_building(building_id)
    if building is None:
        return None
    return BuildingDetailResponse(
        **building.model_dump(),
        images=buildings_repo.get_images(building_id),
        heights=buildings_repo.get_heights(building_id),
        features=buildings_repo.get_features(building_id),
    )
