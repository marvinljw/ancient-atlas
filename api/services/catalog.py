# Service: facts about the whole atlas, not one building or one style.
# Combines data from the buildings and styles repositories.
from models.dto.filters_response import FiltersResponse
from models.dto.stats_response import StatsResponse
from models.dto.style_option import StyleOption
from repositories import buildings as buildings_repo
from repositories import styles as styles_repo


def get_filters() -> FiltersResponse:
    """Options for the home page filter bar."""
    return FiltersResponse(
        styles=[StyleOption(id=s.id, name=s.name) for s in styles_repo.list_styles()],
        countries=buildings_repo.list_countries(),
        centuries=buildings_repo.list_centuries(),
    )


def get_stats() -> StatsResponse:
    """Counts, year span and last update for the home page stats row."""
    earliest, latest = buildings_repo.get_year_span()
    return StatsResponse(
        buildings=buildings_repo.count_buildings(),
        styles=styles_repo.count_styles(),
        countries=buildings_repo.count_countries(),
        earliest_year=earliest,
        latest_year=latest,
        last_updated=buildings_repo.get_last_updated(),
    )
