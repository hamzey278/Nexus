import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from apps.api.core.config import settings
from apps.api.core.database import init_db, AsyncSessionLocal
from apps.api.routers import decisions, evaluation
from apps.api.models.decision import Decision
from sqlalchemy import select

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("nexus.main")

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Initializing NEXUS Database...")
    await init_db()
    
    # Ensure flagship decision exists in database
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Decision).where(Decision.id == "dec_flagship_sharepoint"))
        existing_flagship = result.scalar_one_or_none()
        if not existing_flagship:
            flagship = Decision(
                id="dec_flagship_sharepoint",
                title="Migrate Enterprise from Google Drive to SharePoint",
                description="Should our organization migrate 2,500 employees from Google Drive/Workspace to Microsoft SharePoint & OneDrive to consolidate under our existing M365 E5 enterprise agreement?",
                objective="Consolidate enterprise document storage and reduce duplicate licensing costs while preserving team collaboration velocity.",
                context=(
                    "We currently spend $420,000/year on Google Workspace licenses while already paying for Microsoft 365 E5 licenses for Office apps and Teams. "
                    "Moving storage to SharePoint could save $420k in direct licensing. However, our marketing and engineering teams rely heavily on Google Docs collaborative "
                    "real-time editing and have created over 1,200 custom Google Apps Scripts for workflow automation. Our hard deadline is the Google renewal date in 6 months."
                ),
                constraints=[
                    "Must maintain HIPAA & SOC2 compliance throughout data transfer",
                    "No unscheduled downtime during standard business operating hours",
                    "Final cutover must occur before Google contract renewal in 6 months"
                ],
                budget=150000.0,
                timeline_months=6,
                status="pending"
            )
            session.add(flagship)
            await session.commit()
            logger.info("Flagship seed decision created with ID 'dec_flagship_sharepoint'")
            
    yield
    logger.info("NEXUS backend shutting down.")

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="Agentic Decision-Intelligence Platform — See the consequences before they happen.",
    lifespan=lifespan
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    # A wildcard origin with credentials makes Starlette echo back any site's origin
    allow_credentials="*" not in settings.CORS_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(decisions.router, prefix=settings.API_V1_STR)
app.include_router(evaluation.router, prefix=settings.API_V1_STR)

@app.get("/health", tags=["Health"])
async def health_check():
    return {
        "status": "healthy",
        "service": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "environment": settings.ENVIRONMENT,
        "llm_mode": settings.DEFAULT_LLM_PROVIDER
    }

@app.get("/", tags=["Root"])
async def root():
    return {
        "message": "Welcome to NEXUS Decision-Intelligence Platform API",
        "docs_url": "/docs",
        "health_url": "/health"
    }
