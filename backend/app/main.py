from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routers import shopping

app = FastAPI(title="LifeDashboard API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(shopping.router)


@app.get("/api/health", tags=["Sistema"])
def health():
    return {"status": "ok"}
