from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging
from app.config import settings
from app.api.health import router as health_router
from app.api.chat import router as chat_router

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] [%(levelname)s] [%(name)s]: %(message)s"
)
logger = logging.getLogger("smartpark-ai-service")

app = FastAPI(
    title="SmartPark AI Operations & Support Agent",
    description="Enterprise AI Operations, RAG Policy & Support Orchestrator for SmartPark",
    version="1.0.0",
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled Exception: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "message": "Internal AI Service Error. Please try again or create a support ticket.",
            "error": str(exc),
        }
    )

# Include Routers
app.include_router(health_router, tags=["Health & Telemetry"])
app.include_router(chat_router, prefix="/api", tags=["AI Operations & Support"])

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host=settings.HOST, port=settings.PORT, reload=True)
