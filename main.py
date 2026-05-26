"""
=============================================================================
 FastAPI Application — Main Entry Point
 Freshness-Based Dynamic Pricing API
=============================================================================
"""

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

import config
from database import init_db
from routes.auth_routes import router as auth_router
from routes.analyze_routes import router as analyze_router
from routes.chat_routes import router as history_router
from routes.mobile_routes import router as mobile_router

# Initialize database tables
init_db()

app = FastAPI(
    title=config.APP_TITLE,
    description=(
        "REST API for Automated Freshness Detection & Dynamic Pricing. "
        "Uses Qwen3-VL via DashScope API for produce analysis."
    ),
    version="1.0.0",
)

# CORS — allow web clients to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve static assets (CSS, JS, images)
app.mount("/static", StaticFiles(directory="static"), name="static")

# Register routers
app.include_router(auth_router)
app.include_router(analyze_router)
app.include_router(history_router)
app.include_router(mobile_router)


@app.get("/", tags=["UI"])
def serve_ui():
    """Serve the main web UI."""
    return FileResponse("static/ui.html", media_type="text/html")


@app.get("/health", tags=["Health"])
def health_check():
    return {
        "status": "ok",
        "service": config.APP_TITLE,
        "model": config.QWEN_MODEL,
    }


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=config.SERVER_HOST,
        port=config.SERVER_PORT,
        reload=True,
    )
