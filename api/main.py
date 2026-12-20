from fastapi import FastAPI

from controllers import buildings, catalog, health, styles

app = FastAPI(title="Ancient Atlas API")

# Plug each controller's endpoints into the app
app.include_router(health.router)
app.include_router(buildings.router)
app.include_router(styles.router)
app.include_router(catalog.router)
