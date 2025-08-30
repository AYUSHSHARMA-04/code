
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
import uvicorn

from app.config import settings
from app.routers import upload, map_changes, summarize, export
from app.utils.logging import setup_logging

# Setup logging
setup_logging()

app = FastAPI(
    title="Smart Charter Party Generator",
    description="Production-ready FastAPI backend for charter party document processing",
    version="1.0.0"
)

# CORS middleware for local frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Include routers
app.include_router(upload.router, prefix="/api", tags=["upload"])
app.include_router(map_changes.router, prefix="/api", tags=["mapping"])
app.include_router(summarize.router, prefix="/api", tags=["summarize"])
app.include_router(export.router, prefix="/api", tags=["export"])

@app.get("/")
async def root():
    """Serve the frontend"""
    from fastapi.responses import FileResponse
    return FileResponse("static/index.html")

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "Smart CP Generator"}

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler"""
    return JSONResponse(
        status_code=500,
        content={"detail": f"Internal server error: {str(exc)}"}
    )

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=5000,
        reload=True
    )
