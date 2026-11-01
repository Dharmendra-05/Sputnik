"""
FastAPI Application Factory for Sputnik Campus Companion.
Manages model lifecycle, middleware, and route mounting.
"""

from __future__ import annotations
import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.sputnik.api.routes import router
from src.sputnik.chatbot.engine import SputnikChatbot
from src.sputnik.navigation.router import CampusRouter

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("sputnik.api")

ROOT_DIR = Path(__file__).resolve().parents[3]
DATASET_PATH = ROOT_DIR / "data" / "processed" / "sputnik_ml_dataset.csv"
CORPUS_PATH = ROOT_DIR / "data" / "interim" / "cleaned_corpus.json"


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan manager: Loads and pre-fits ML models into RAM once at startup."""
    logger.info("Initializing Sputnik ML Engine and Campus Router...")
    os.chdir(ROOT_DIR)

    bot = SputnikChatbot(
        dataset_path=DATASET_PATH,
        corpus_path=CORPUS_PATH,
        use_svm=False,
    )
    bot.initialize()
    router_engine = CampusRouter()

    app.state.bot = bot
    app.state.router = router_engine
    logger.info("Sputnik FastAPI server is fully initialized and model-resident in memory.")

    yield

    logger.info("Shutting down Sputnik API...")


def create_app() -> FastAPI:
    """Factory creating the configured FastAPI application instance."""
    app = FastAPI(
        title="Sputnik — ABV-IIITM Gwalior Campus Companion API",
        description="Deterministic classical ML intent classification, grounded TF-IDF retrieval, and Dijkstra navigation microservice.",
        version="2.4.0",
        lifespan=lifespan,
    )

    # Enable wide-open CORS so local Vite and Vercel cloud frontend can communicate
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(router)

    from fastapi.staticfiles import StaticFiles
    from fastapi.responses import HTMLResponse, FileResponse

    static_dir = Path(__file__).resolve().parent / "static"
    if static_dir.exists():
        app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

    @app.get("/map", response_class=HTMLResponse, tags=["Navigation"])
    def campus_map_page():
        """Serves the interactive Leaflet satellite campus map."""
        map_file = static_dir / "campus_map.html"
        if map_file.exists():
            return FileResponse(map_file)
        return HTMLResponse("<h1>Campus map file not found.</h1>", status_code=404)

    @app.get("/", tags=["Root"])
    def root():
        return {
            "name": "Sputnik ABV-IIITM Gwalior Campus Companion API",
            "status": "online",
            "endpoints": ["/api/health", "/api/chat", "/api/navigate", "/api/landmarks", "/map", "/api/map/geojson"],
            "docs": "/docs",
        }

    return app


app = create_app()
