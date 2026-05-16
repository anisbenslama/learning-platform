from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from datetime import datetime, timedelta, date
from typing import List, Dict, Optional
from ..models.event import AnalyticsEvent, DailyStats
from ..schemas.analytics import (
    DashboardOverview, TimeSeriesData, CourseStats, 
    TopCoursesResponse, DateRange
)

class AnalyticsAggregator:
    
    @staticmethod
    def get_overview_stats(db: Session) -> DashboardOverview:
        """Get overall platform statistics"""
        
        # Get date range (last 30 days)
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)
        
        # Query statistics
        total_users = db.query(AnalyticsEvent.user_id).distinct().count()
        total_enrollments = db.query(AnalyticsEvent).filter(
            AnalyticsEvent.event_type == "course_enrollment"
        ).count()
        total_views = db.query(AnalyticsEvent).filter(
            AnalyticsEvent.event_type.in_(["course_view", "lesson_view"])
        ).count()
        total_completions = db.query(AnalyticsEvent).filter(
            AnalyticsEvent.event_type == "course_completion"
        ).count()
        
        # Active users today
        today = datetime.utcnow().replace(hour=0, minute=0, second=0)
        active_users_today = db.query(AnalyticsEvent.user_id).filter(
            AnalyticsEvent.created_at >= today
        ).distinct().count()
        
        # Conversion rate (enrollments / views)
        course_views = db.query(AnalyticsEvent).filter(
            AnalyticsEvent.event_type == "course_view"
        ).count()
        conversion_rate = (total_enrollments / course_views * 100) if course_views > 0 else 0
        
        # Get unique courses
        total_courses = db.query(AnalyticsEvent.course_id).distinct().count()
        
        # Mock revenue (in real app, would come from payment service)
        total_revenue = total_enrollments * 49.99  # Average course price
        
        return DashboardOverview(
            total_users=total_users,
            total_courses=total_courses,
            total_enrollments=total_enrollments,
            total_views=total_views,
            total_completions=total_completions,
            total_revenue=total_revenue,
            average_rating=4.5,  # From course service
            active_users_today=active_users_today,
            conversion_rate=round(conversion_rate, 2)
        )
    
    @staticmethod
    def get_daily_stats(db: Session, days: int = 30) -> List[TimeSeriesData]:
        """Get daily statistics for charts"""
        end_date = datetime.utcnow().date()
        start_date = end_date - timedelta(days=days)
        
        stats = db.query(
            func.date(DailyStats.date).label('date'),
            func.sum(DailyStats.value).label('value')
        ).filter(
            DailyStats.date.between(start_date, end_date),
            DailyStats.metric_type.in_(["course_view", "course_enrollment"])
        ).group_by(func.date(DailyStats.date)).order_by(func.date(DailyStats.date)).all()
        
        return [
            TimeSeriesData(date=stat.date, value=stat.value, metric="activity")
            for stat in stats
        ]
    
    @staticmethod
    def get_top_courses(db: Session, limit: int = 5) -> TopCoursesResponse:
        """Get top performing courses"""
        
        # Most viewed courses
        most_viewed = db.query(
            AnalyticsEvent.course_id,
            func.count(AnalyticsEvent.id).label('count')
        ).filter(
            AnalyticsEvent.event_type == "course_view",
            AnalyticsEvent.course_id.isnot(None)
        ).group_by(AnalyticsEvent.course_id).order_by(func.count().desc()).limit(limit).all()
        
        # Most enrolled courses
        most_enrolled = db.query(
            AnalyticsEvent.course_id,
            func.count(AnalyticsEvent.id).label('count')
        ).filter(
            AnalyticsEvent.event_type == "course_enrollment",
            AnalyticsEvent.course_id.isnot(None)
        ).group_by(AnalyticsEvent.course_id).order_by(func.count().desc()).limit(limit).all()
        
        def to_course_stats(courses, metric):
            result = []
            for course_id, count in courses:
                result.append(CourseStats(
                    course_id=course_id,
                    course_title=f"Course {course_id}",  # Would fetch from course service
                    views=count if metric == 'views' else 0,
                    enrollments=count if metric == 'enrollments' else 0,
                    completions=0,
                    average_progress=0,
                    revenue=0
                ))
            return result
        
        return TopCoursesResponse(
            most_viewed=to_course_stats(most_viewed, 'views'),
            most_enrolled=to_course_stats(most_enrolled, 'enrollments'),
            highest_rated=[]  # Would come from course service
        )
    