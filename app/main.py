import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, status

from app.database import db
from app.embedding_client import embedding_service
from app.routers.ingest import router as ingest_router
from app.routers.search import router as search_router

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("grid_intelligence")

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manages application startup and shutdown infrastructure events."""
    await db.connect()
    logger.info("Database connectivity pool initialized successfully.")

    try:
        embeddings = await embedding_service.generate_embeddings(["startup validation"])
        dimension = len(embeddings[0])
        if dimension != 768:
            raise RuntimeError(f"Vector alignment mismatch! Expected 768, got {dimension}.")
        
        logger.info(f"Gemini embedding engine validated. Dimension: ({dimension},)")
        yield
    except Exception as e:
        logger.critical(f"Application failed to initialize: {str(e)}")
        raise e
    finally:
        await db.disconnect()
        logger.info("Database connectivity pool dropped cleanly.")


app = FastAPI(
    title="Grid Intelligence Platform Engine",
    version="1.0.0",
    lifespan=lifespan,
)

# 1. Mount Modular Routers with Uniform API Version Prefixing
app.include_router(ingest_router, prefix="/api/v1")
app.include_router(search_router, prefix="/api/v1")


# 2. Base Heartbeat Route
@app.get("/health", status_code=status.HTTP_200_OK, tags=["System Infrastructure"])
async def health_check():
    """Simple heartbeat check for load balancers and container orchestrators."""
    return {"status": "healthy"}