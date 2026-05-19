from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import courses
from app.core.database import engine, Base

# Créer les tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Course Service",
    description="Microservice de gestion des cours",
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

# Routes
app.include_router(courses.router, prefix="/api/courses", tags=["Courses"])

# Health check
@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "course-service"}

@app.get("/")
async def root():
    return {"message": "Course Service is running"}
