from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .api import events, dashboard
from .core.database import engine, Base
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create tables
try:
    Base.metadata.create_all(bind=engine)
    logger.info("Analytics database tables created successfully")
except Exception as e:
    logger.error(f"Error creating tables: {e}")

app = FastAPI(
    title="Analytics Service",
    version="1.0.0",
    description="Analytics and tracking service for learning platform"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routes
app.include_router(events.router)
app.include_router(dashboard.router)

@app.get("/health")
async def health_check():
    return {
        "status": "OK",
        "service": "analytics-service",
        "timestamp": "2026-05-09"
    }

@app.get("/")
async def root():
    return {
        "message": "Analytics Service is running",
        "version": "1.0.0",
        "endpoints": [
            "/events/track",
            "/events/realtime",
            "/dashboard/overview",
            "/dashboard/daily",
            "/dashboard/top-courses",
            "/dashboard/report"
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=3003)
    