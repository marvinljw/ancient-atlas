from pydantic import BaseModel


# One style in the filter bar: just enough to show its name and filter by id.
# The full style (history, features, ...) is on GET /styles.
class StyleOption(BaseModel):
    id: int
    name: str  # 'gothic'
