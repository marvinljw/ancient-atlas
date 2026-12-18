# Service: business logic for buildings. Controllers call these functions;
# these call the repository and turn its entities (table rows) into DTOs.
# No HTTP here (no status codes, no HTTPException): that stays in the controller.
from models.entities.building import Building
from repositories import buildings as buildings_repo


def list_buildings(query=None, style_id=None, country=None, century=None) -> list[Building]:
    return buildings_repo.search_buildings(query, style_id, country, century)


def get_building(building_id: int) -> Building | None:
    """The building with this id, or None if not found."""
    return buildings_repo.get_building(building_id)
