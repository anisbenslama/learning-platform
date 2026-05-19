from sqlalchemy.orm import Session
from sqlalchemy import func, and_, desc
from datetime import datetime, timedelta, date
import json
import redis
import os
from typing import List, Dict, Any

from app.models.analytics import (
    CourseView, UserActivity, EnrollmentAnalytics, 
    DailyStats, InstructorPerformance
)
from app.schemas.analytics import (
    CourseViewCreate, UserActivityCreate
)

REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379")
redis_client = redis.from_url(REDIS_URL)

class AnalyticsService:
    
    # ==================== COURSE VIEWS ====================
    @staticmethod
    def track_course_view(db: Session, view_data: CourseViewCreate):
        """Enregistrer une vue de cours"""
        view = CourseView(
            course_id=view_data.course_id,
            user_id=view_data.user_id,
            ip_address=view_data.ip_address,
            user_agent=view_data.user_agent,
            referrer=view_data.referrer
        )
        db.add(view)
        db.commit()
        
        # Invalider le cache
        redis_client.delete(f"course_analytics:{view_data.course_id}")
        redis_client.delete("dashboard_stats")
        
        return view
    
    @staticmethod
    def get_course_views(db: Session, course_id: str, days: int = 30):
        """Obtenir les vues d'un cours"""
        cache_key = f"course_views:{course_id}:{days}"
        cached = redis_client.get(cache_key)
        
        if cached:
            return json.loads(cached)
        
        since_date = datetime.utcnow() - timedelta(days=days)
        
        views = db.query(CourseView).filter(
            CourseView.course_id == course_id,
            CourseView.viewed_at >= since_date
        ).all()
        
        result = {
            "total": len(views),
            "daily": [
                {"date": v.viewed_at.date().isoformat(), "count": 1}
                for v in views
            ]
        }
        
        redis_client.setex(cache_key, 300, json.dumps(result, default=str))
        
        return result
    
    # ==================== USER ACTIVITIES ====================
    @staticmethod
    def track_activity(db: Session, activity: UserActivityCreate):
        """Enregistrer une activité utilisateur"""
        user_activity = UserActivity(
            user_id=activity.user_id,
            activity_type=activity.activity_type,
            course_id=activity.course_id,
            lesson_id=activity.lesson_id,
            metadata=activity.metadata
        )
        db.add(user_activity)
        db.commit()
        
        # Invalider le cache
        redis_client.delete(f"user_activity:{activity.user_id}")
        redis_client.delete("dashboard_stats")
        
        return user_activity
    
    @staticmethod
    def get_user_activities(db: Session, user_id: str, limit: int = 50):
        """Obtenir les activités d'un utilisateur"""
        cache_key = f"user_activity:{user_id}:{limit}"
        cached = redis_client.get(cache_key)
        
        if cached:
            return json.loads(cached)
        
        activities = db.query(UserActivity).filter(
            UserActivity.user_id == user_id
        ).order_by(desc(UserActivity.created_at)).limit(limit).all()
        
        result = [
            {
                "id": a.id,
                "activity_type": a.activity_type,
                "course_id": a.course_id,
                "lesson_id": a.lesson_id,
                "created_at": a.created_at.isoformat()
            }
            for a in activities
        ]
        
        redis_client.setex(cache_key, 300, json.dumps(result, default=str))
        
        return result
    
    # ==================== ENROLLMENT ANALYTICS ====================
    @staticmethod
    def track_enrollment(db: Session, user_id: str, course_id: str):
        """Enregistrer une inscription"""
        enrollment = EnrollmentAnalytics(
            course_id=course_id,
            user_id=user_id,
            enrolled_at=datetime.utcnow(),
            last_activity_at=datetime.utcnow()
        )
        db.add(enrollment)
        db.commit()
        
        # Mettre à jour les stats journalières
        AnalyticsService._update_daily_stats(db, "new_enrollments", 1)
        
        # Invalider cache
        redis_client.delete("dashboard_stats")
        redis_client.delete(f"course_analytics:{course_id}")
        
        return enrollment
    
    @staticmethod
    def track_completion(db: Session, user_id: str, course_id: str):
        """Enregistrer une complétion de cours"""
        enrollment = db.query(EnrollmentAnalytics).filter(
            EnrollmentAnalytics.user_id == user_id,
            EnrollmentAnalytics.course_id == course_id
        ).first()
        
        if enrollment and not enrollment.completed_at:
            enrollment.completed_at = datetime.utcnow()
            completion_time = (enrollment.completed_at - enrollment.enrolled_at).days
            enrollment.completion_time_days = completion_time
            db.commit()
            
            # Mettre à jour les stats journalières
            AnalyticsService._update_daily_stats(db, "total_completions", 1)
            
            # Invalider cache
            redis_client.delete("dashboard_stats")
            redis_client.delete(f"course_analytics:{course_id}")
        
        return enrollment
    
    # ==================== DASHBOARD STATISTICS ====================
    @staticmethod
    def get_dashboard_stats(db: Session) -> Dict[str, Any]:
        """Obtenir les statistiques pour le dashboard"""
        cache_key = "dashboard_stats"
        cached = redis_client.get(cache_key)
        
        if cached:
            return json.loads(cached)
        
        # Statistiques globales
        total_users = db.query(UserActivity.user_id).distinct().count()
        total_courses = db.query(CourseView.course_id).distinct().count()
        total_enrollments = db.query(EnrollmentAnalytics).count()
        total_completions = db.query(EnrollmentAnalytics).filter(
            EnrollmentAnalytics.completed_at.isnot(None)
        ).count()
        
        completion_rate = (total_completions / total_enrollments * 100) if total_enrollments > 0 else 0
        
        # Activité des dernières 24h
        last_24h = datetime.utcnow() - timedelta(days=1)
        daily_active_users = db.query(UserActivity.user_id).filter(
            UserActivity.created_at >= last_24h
        ).distinct().count()
        
        # Top 5 cours
        top_courses = db.query(
            CourseView.course_id,
            func.count(CourseView.id).label('views')
        ).group_by(CourseView.course_id).order_by(desc('views')).limit(5).all()
        
        top_courses_list = [{"course_id": c[0], "views": c[1]} for c in top_courses]
        
        # Dernières activités
        recent_activities = db.query(UserActivity).order_by(
            desc(UserActivity.created_at)
        ).limit(10).all()
        
        result = {
            "total_users": total_users,
            "total_courses": total_courses,
            "total_enrollments": total_enrollments,
            "total_revenue": 0,  # À implémenter avec payment service
            "completion_rate": round(completion_rate, 2),
            "daily_active_users": daily_active_users,
            "top_courses": top_courses_list,
            "recent_activities": [
                {
                    "id": a.id,
                    "user_id": a.user_id,
                    "activity_type": a.activity_type,
                    "created_at": a.created_at.isoformat()
                }
                for a in recent_activities
            ]
        }
        
        redis_client.setex(cache_key, 300, json.dumps(result, default=str))
        
        return result
    
    @staticmethod
    def get_course_analytics(db: Session, course_id: str) -> Dict[str, Any]:
        """Analytics spécifiques pour un cours"""
        cache_key = f"course_analytics:{course_id}"
        cached = redis_client.get(cache_key)
        
        if cached:
            return json.loads(cached)
        
        # Statistiques du cours
        total_views = db.query(CourseView).filter(
            CourseView.course_id == course_id
        ).count()
        
        total_enrollments = db.query(EnrollmentAnalytics).filter(
            EnrollmentAnalytics.course_id == course_id
        ).count()
        
        completions = db.query(EnrollmentAnalytics).filter(
            EnrollmentAnalytics.course_id == course_id,
            EnrollmentAnalytics.completed_at.isnot(None)
        ).count()
        
        completion_rate = (completions / total_enrollments * 100) if total_enrollments > 0 else 0
        
        # Vues par jour (30 derniers jours)
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)
        daily_views = db.query(
            func.date(CourseView.viewed_at).label('date'),
            func.count(CourseView.id).label('count')
        ).filter(
            CourseView.course_id == course_id,
            CourseView.viewed_at >= thirty_days_ago
        ).group_by(func.date(CourseView.viewed_at)).all()
        
        # Inscriptions par jour
        daily_enrollments = db.query(
            func.date(EnrollmentAnalytics.enrolled_at).label('date'),
            func.count(EnrollmentAnalytics.id).label('count')
        ).filter(
            EnrollmentAnalytics.course_id == course_id,
            EnrollmentAnalytics.enrolled_at >= thirty_days_ago
        ).group_by(func.date(EnrollmentAnalytics.enrolled_at)).all()
        
        result = {
            "course_id": course_id,
            "total_views": total_views,
            "total_enrollments": total_enrollments,
            "completions": completions,
            "completion_rate": round(completion_rate, 2),
            "avg_rating": 0,  # À implémenter avec feedback service
            "total_revenue": 0,  # À implémenter
            "daily_views": [{"date": str(d[0]), "count": d[1]} for d in daily_views],
            "daily_enrollments": [{"date": str(d[0]), "count": d[1]} for d in daily_enrollments]
        }
        
        redis_client.setex(cache_key, 300, json.dumps(result, default=str))
        
        return result
    
    # ==================== PRIVATE METHODS ====================
    @staticmethod
    def _update_daily_stats(db: Session, field: str, increment: int = 1):
        """Mettre à jour les stats journalières"""
        today = date.today()
        
        stats = db.query(DailyStats).filter(DailyStats.date == today).first()
        if not stats:
            stats = DailyStats(date=today)
            db.add(stats)
        
        if hasattr(stats, field):
            current = getattr(stats, field) or 0
            setattr(stats, field, current + increment)
        
        db.commit()
    
    @staticmethod
    def generate_daily_report(db: Session) -> Dict[str, Any]:
        """Générer un rapport journalier"""
        today = date.today()
        yesterday = today - timedelta(days=1)
        
        stats = db.query(DailyStats).filter(DailyStats.date == yesterday).first()
        
        if not stats:
            return {"message": "No data available for yesterday"}
        
        return {
            "date": stats.date.isoformat(),
            "new_users": stats.new_users,
            "new_enrollments": stats.new_enrollments,
            "total_views": stats.total_views,
            "total_completions": stats.total_completions,
            "revenue": stats.revenue
        }
    