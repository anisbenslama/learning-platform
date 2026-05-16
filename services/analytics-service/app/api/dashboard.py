from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import date, timedelta
from ..core.database import get_db
from ..schemas.analytics import (
    DashboardOverview, TimeSeriesData, TopCoursesResponse, 
    DateRange, UserEngagement, AnalyticsReport
)
from ..services.aggregator import AnalyticsAggregator

router = APIRouter(prefix="/dashboard", tags=["dashboard"])

@router.get("/overview", response_model=DashboardOverview)
async def get_overview_stats(db: Session = Depends(get_db)):
    """Get overall platform statistics"""
    return AnalyticsAggregator.get_overview_stats(db)

@router.get("/daily", response_model=list[TimeSeriesData])
async def get_daily_stats(
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db)
):
    """Get daily statistics for charts"""
    return AnalyticsAggregator.get_daily_stats(db, days)

@router.get("/top-courses", response_model=TopCoursesResponse)
async def get_top_courses(
    limit: int = Query(5, ge=1, le=20),
    db: Session = Depends(get_db)
):
    """Get top performing courses"""
    return AnalyticsAggregator.get_top_courses(db, limit)

@router.get("/report", response_model=AnalyticsReport)
async def get_full_report(
    days: int = Query(30, ge=1, le=90),
    db: Session = Depends(get_db)
):
    """Get comprehensive analytics report"""
    return AnalyticsReport(
        overview=AnalyticsAggregator.get_overview_stats(db),
        daily_stats=AnalyticsAggregator.get_daily_stats(db, days),
        top_courses=AnalyticsAggregator.get_top_courses(db),
        category_distribution={"DevOps": 40, "Cloud": 30, "Programming": 30},
        level_distribution={"beginner": 45, "intermediate": 35, "advanced": 20}
    )

@router.get("/course/{course_id}")
async def get_course_analytics(
    course_id: int,
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db)
):
    """Get analytics for a specific course"""
    from ..services.tracker import redis_client
    
    course_stats = redis_client.get_stats(f"course_stats:{course_id}")
    
    return {
        "course_id": course_id,
        "views": int(course_stats.get("course_view", 0)),
        "enrollments": int(course_stats.get("course_enrollment", 0)),
        "completions": int(course_stats.get("course_completion", 0)),
        "period_days": days
    }
