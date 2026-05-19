from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from prometheus_client import make_asgi_app
import redis
import os
from dotenv import load_dotenv

from app.api import analytics
from app.core.database import engine, Base

load_dotenv()

# Créer les tables
Base.metadata.create_all(bind=engine)

# Configuration Redis
REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379")
redis_client = redis.from_url(REDIS_URL)

app = FastAPI(
    title="Analytics Service",
    description="Service de métriques et analytics pour la plateforme",
    version="1.0.0"
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Prometheus metrics
metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)

# Routes
app.include_router(analytics.router, prefix="/api/analytics", tags=["Analytics"])

# ==================== HEALTH CHECK ====================
@app.get("/health")
async def health_check():
    # Vérifier Redis
    redis_status = "healthy"
    try:
        redis_client.ping()
    except:
        redis_status = "unhealthy"
    
    # Vérifier Database
    db_status = "healthy"
    try:
        from sqlalchemy import text
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
    except:
        db_status = "unhealthy"
    
    return {
        "status": "healthy" if redis_status == "healthy" and db_status == "healthy" else "degraded",
        "service": "analytics-service",
        "timestamp": __import__('datetime').datetime.now().isoformat(),
        "checks": {
            "redis": redis_status,
            "database": db_status
        }
    }

@app.get("/")
async def root():
    return {"message": "Analytics Service is running"}

# ==================== SHUTDOWN ====================
@app.on_event("shutdown")
async def shutdown_event():
    redis_client.close()
    