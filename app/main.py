from fastapi import FastAPI
from app.api.router import api_router
from app.core.config import settings

app = FastAPI(
    title=settings.APP_NAME,
    description="AI-powered skating coach API",
    version=settings.APP_VERSION,
    debug=settings.DEBUG
)


@app.get("/")
def root():
    return {
        "message": "Welcome to SKI-GHOST",
        "status": "operational"
    }


app.include_router(api_router)