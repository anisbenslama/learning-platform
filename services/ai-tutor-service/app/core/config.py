import os
from typing import Optional

class Config:
    # Database
    DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://admin:admin123@postgres:5432/learning_platform")
    REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")
    
    # Service URLs
    COURSE_SERVICE_URL = os.getenv("COURSE_SERVICE_URL", "http://course-service:3002")
    USER_SERVICE_URL = os.getenv("USER_SERVICE_URL", "http://user-service:3001")
    
    # LLM Configuration
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    USE_LOCAL_LLM = os.getenv("USE_LOCAL_LLM", "true").lower() == "true"
    
    # Model settings
    EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
    CHUNK_SIZE = 500
    CHUNK_OVERLAP = 50
    
    # Redis TTL (seconds)
    SESSION_TTL = 3600  # 1 hour
    CACHE_TTL = 86400   # 24 hours

config = Config()
