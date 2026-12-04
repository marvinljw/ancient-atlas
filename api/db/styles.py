# Data access for styles. Routers call these functions and never touch
# the data directly. When Postgres arrives, only this file changes.
# Text is taken from the styles page design (docs/design/styles.html).
from datetime import datetime

from models.style import Style
from models.style_feature import StyleFeature

# --- Fake data (temporary, replaced by Postgres later) ---------------------
STYLES = [
    Style(
        id=1,
        name="roman",
        summary="The Romans took the column and the temple front from the Greeks and added the arch, the vault and concrete.",
        start_year=-100,  # c. 100 BC
        end_year=400,
        arches="Round",
        ceilings="Concrete vaults and domes",
        walls="Concrete faced with brick or stone",
        windows="Few on temples, large in baths",
        weight_carried_by="Massive walls and piers",
        built_for="Temples, amphitheatres, aqueducts, baths",
        construction=(
            "Roman concrete mixed lime mortar, volcanic ash and rubble. It could be poured into "
            "curved formwork and even set underwater. Builders usually hid it behind a facing of "
            "brick or cut stone."
        ),
        history=(
            "Roman building spread with the empire, from Britain to the Middle East. After the "
            "Western Empire fell in 476, large building projects in the West mostly stopped. Many "
            "Roman buildings survived because they were reused: the Pantheon has been a church since 609."
        ),
        image_url=None,
        image_caption="A temple front on a podium, as on the Maison Carrée",
        created_at=datetime(2026, 12, 3),
        updated_at=datetime(2026, 12, 3),
    ),
    Style(
        id=2,
        name="romanesque",
        summary="Around the year 1000, western Europe began building in stone on a large scale again, reviving the Roman round arch.",
        start_year=1000,
        end_year=1200,
        arches="Round",
        ceilings="Stone barrel and groin vaults",
        walls="Thick masonry",
        windows="Small and few",
        weight_carried_by="Thick walls",
        built_for="Abbeys and pilgrimage churches",
        construction=(
            "Walls were often two faces of cut stone with rubble packed between them. A stone vault "
            "pushes outward along the whole wall, so builders kept walls thick and openings small."
        ),
        history=(
            "Monasteries and pilgrimage drove much of the building. The style varied by region: "
            "banded marble in Pisa, Norman vaults in Durham, imperial scale in Speyer. The name was "
            "coined in the 19th century, for buildings that looked \"Roman-like\"."
        ),
        image_url=None,
        image_caption="Nave, side aisles, crossing tower and a stepped portal",
        created_at=datetime(2026, 12, 3),
        updated_at=datetime(2026, 12, 3),
    ),
    Style(
        id=3,
        name="gothic",
        summary="Pointed arches, rib vaults and flying buttresses let Gothic builders raise taller walls filled with stained glass.",
        start_year=1140,
        end_year=1500,
        arches="Pointed",
        ceilings="Stone rib vaults",
        walls="Thin, between piers",
        windows="Large, filled with stained glass",
        weight_carried_by="Piers and flying buttresses",
        built_for="Cathedrals and royal chapels",
        construction=(
            "Teams of masons worked from drawings and templates, and passed their methods down over "
            "generations. Some cathedrals took centuries: Cologne was begun in 1248 and finished in 1880."
        ),
        history=(
            "Gothic began in the 1140s at the abbey of Saint-Denis, north of Paris, and spread across "
            "Europe until the Renaissance. Renaissance writers called it \"Gothic\" as an insult. "
            "It returned in the 19th-century Gothic Revival."
        ),
        image_url=None,
        image_caption="Twin spires, a rose window and pointed portals",
        created_at=datetime(2026, 12, 3),
        updated_at=datetime(2026, 12, 3),
    ),
]

STYLE_FEATURES = [
    # roman
    StyleFeature(id=1, style_id=1, position=0, title="Round arches",
                 description="Semicircular arches, often repeated in long arcades on amphitheatres and aqueducts."),
    StyleFeature(id=2, style_id=1, position=1, title="Concrete vaults and domes",
                 description="The Pantheon's dome, 43 m across, is still the largest unreinforced concrete dome in the world."),
    StyleFeature(id=3, style_id=1, position=2, title="Classical columns",
                 description="Doric, Ionic and Corinthian columns, often applied as decoration."),
    StyleFeature(id=4, style_id=1, position=3, title="Temple fronts on a podium",
                 description="A raised base, steps at the front only, and a portico of columns."),
    StyleFeature(id=5, style_id=1, position=4, title="Engineering at scale",
                 description="Aqueducts, bridges, baths and amphitheatres built to serve whole cities."),
    # romanesque
    StyleFeature(id=6, style_id=2, position=0, title="Round arches",
                 description="Over doors, windows and the arcades of the nave."),
    StyleFeature(id=7, style_id=2, position=1, title="Thick walls and massive piers",
                 description="The walls carry the weight of the stone vault, so they have to be heavy."),
    StyleFeature(id=8, style_id=2, position=2, title="Small windows",
                 description="Every opening weakens the wall, so interiors are dim and solid."),
    StyleFeature(id=9, style_id=2, position=3, title="Barrel and groin vaults",
                 description="Stone ceilings replace timber roofs."),
    StyleFeature(id=10, style_id=2, position=4, title="Carved portals",
                 description="Doorways stepped back in several arches, with a carved tympanum above."),
    # gothic
    StyleFeature(id=11, style_id=3, position=0, title="Pointed arches",
                 description="They send weight down more steeply than a round arch."),
    StyleFeature(id=12, style_id=3, position=1, title="Rib vaults",
                 description="Stone ribs carry the ceiling's weight down to the piers."),
    StyleFeature(id=13, style_id=3, position=2, title="Flying buttresses",
                 description="External arches that brace the walls from outside."),
    StyleFeature(id=14, style_id=3, position=3, title="Stained glass and rose windows",
                 description="With the walls freed from carrying the roof, they open up into huge windows."),
    StyleFeature(id=15, style_id=3, position=4, title="Height and spires",
                 description="Naves and towers reach upward. Cologne's twin spires stand 157 m tall."),
]


def list_styles() -> list[Style]:
    """Every style, oldest first, each with its features attached."""
    styles = sorted(STYLES, key=lambda s: s.start_year)
    # model_copy makes a copy with features filled in, leaving STYLES unchanged
    return [s.model_copy(update={"features": get_style_features(s.id)}) for s in styles]


def get_style_features(style_id: int) -> list[StyleFeature]:
    """A style's key features, in display order."""
    features = [f for f in STYLE_FEATURES if f.style_id == style_id]
    return sorted(features, key=lambda f: f.position)
