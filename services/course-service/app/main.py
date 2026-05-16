from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .api import courses
from .core.database import engine, Base

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Course Service", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(courses.router)

@app.get("/health")
async def health_check():
    return {"status": "OK", "service": "course-service", "timestamp": "2026-05-09"}

@app.get("/")
async def root():
    return {"message": "Course Service is running"}
