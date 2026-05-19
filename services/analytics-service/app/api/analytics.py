from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from app.core.database import get_db
from app.schemas.analytics import (
    CourseViewCreate,
    UserActivityCreate,
    DashboardResponse,
    CourseAnalyticsResponse,
    DailyStatsResponse
)
from app.services.analytics_service import AnalyticsService

router = APIRouter()

# ==================== TRACKING ENDPOINTS ====================

@router.post("/track/view")
def track_course_view(view_data: CourseViewCreate, db: Session = Depends(get_db)):
    """Enregistrer une vue de cours"""
    return AnalyticsService.track_course_view(db, view_data)

@router.post("/track/activity")
def track_user_activity(activity: UserActivityCreate, db: Session = Depends(get_db)):
    """Enregistrer une activité utilisateur"""
    return AnalyticsService.track_activity(db, activity)

@router.post("/track/enrollment")
def track_enrollment(user_id: str, course_id: str, db: Session = Depends(get_db)):
    """Enregistrer une inscription"""
    return AnalyticsService.track_enrollment(db, user_id, course_id)

@router.post("/track/completion")
def track_completion(user_id: str, course_id: str, db: Session = Depends(get_db)):
    """Enregistrer une complétion"""
    return AnalyticsService.track_completion(db, user_id, course_id)

# ==================== QUERY ENDPOINTS ====================

@router.get("/dashboard", response_model=DashboardResponse)
def get_dashboard_stats(db: Session = Depends(get_db)):
    """Obtenir les statistiques du dashboard"""
    return AnalyticsService.get_dashboard_stats(db)

@router.get("/course/{course_id}")
def get_course_analytics(course_id: str, db: Session = Depends(get_db)):
    """Obtenir les analytics d'un cours"""
    return AnalyticsService.get_course_analytics(db, course_id)

@router.get("/course/{course_id}/views")
def get_course_views(
    course_id: str,
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db)
):
    """Obtenir les vues d'un cours"""
    return AnalyticsService.get_course_views(db, course_id, days)

@router.get("/user/{user_id}/activities")
def get_user_activities(
    user_id: str,
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db)
):
    """Obtenir les activités d'un utilisateur"""
    return AnalyticsService.get_user_activities(db, user_id, limit)

@router.get("/report/daily")
def get_daily_report(db: Session = Depends(get_db)):
    """Obtenir le rapport journalier"""
    return AnalyticsService.generate_daily_report(db)

# ==================== HEALTH ====================

@router.get("/ping")
def ping():
    return {"message": "pong", "service": "analytics-service"}
