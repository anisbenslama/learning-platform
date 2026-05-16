from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .api import chat, recommendations, quizzes
from .core.database import engine, Base
from .core.config import config
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create tables
try:
    Base.metadata.create_all(bind=engine)
    logger.info("AI Tutor database tables created successfully")
except Exception as e:
    logger.error(f"Error creating tables: {e}")

app = FastAPI(
    title="AI Tutor Service",
    version="1.0.0",
    description="AI-powered tutor for personalized learning assistance"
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
app.include_router(chat.router)
app.include_router(recommendations.router)
app.include_router(quizzes.router)

@app.get("/health")
async def health_check():
    return {
        "status": "OK",
        "service": "ai-tutor-service",
        "config": {
            "use_local_llm": config.USE_LOCAL_LLM,
            "openai_configured": bool(config.OPENAI_API_KEY)
        },
        "timestamp": "2026-05-10"
    }

@app.get("/")
async def root():
    return {
        "message": "AI Tutor Service is running",
        "version": "1.0.0",
        "endpoints": [
            "/chat/send",
            "/chat/conversations/{user_id}",
            "/recommendations/courses/{user_id}",
            "/quizzes/generate",
            "/quizzes/submit/{quiz_id}"
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=3004)
    