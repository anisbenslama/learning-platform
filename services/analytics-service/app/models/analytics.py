from sqlalchemy import Column, String, Integer, Float, DateTime, Text, Date, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID
from app.core.database import Base
from datetime import datetime
import uuid

class CourseView(Base):
    """Modèle pour les vues de cours"""
    __tablename__ = "course_views"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    course_id = Column(String, nullable=False)
    user_id = Column(String, nullable=True)  # peut être null si non authentifié
    ip_address = Column(String, nullable=True)
    user_agent = Column(String, nullable=True)
    referrer = Column(String, nullable=True)
    viewed_at = Column(DateTime, default=datetime.utcnow)
    
    __table_args__ = (
        Index('idx_course_views_course', 'course_id'),
        Index('idx_course_views_date', 'viewed_at'),
        Index('idx_course_views_user', 'user_id'),
    )

class UserActivity(Base):
    """Modèle pour les activités des utilisateurs"""
    __tablename__ = "user_activities"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, nullable=False)
    activity_type = Column(String, nullable=False)  # login, view_lesson, complete_lesson, etc.
    course_id = Column(String, nullable=True)
    lesson_id = Column(String, nullable=True)
    metadata = Column(Text, nullable=True)  # JSON data
    created_at = Column(DateTime, default=datetime.utcnow)
    
    __table_args__ = (
        Index('idx_user_activities_user', 'user_id'),
        Index('idx_user_activities_type', 'activity_type'),
        Index('idx_user_activities_date', 'created_at'),
    )

class EnrollmentAnalytics(Base):
    """Modèle pour les analytics d'inscription"""
    __tablename__ = "enrollment_analytics"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    course_id = Column(String, nullable=False)
    user_id = Column(String, nullable=False)
    enrolled_at = Column(DateTime, nullable=False)
    completed_at = Column(DateTime, nullable=True)
    completion_time_days = Column(Integer, nullable=True)
    dropped_at = Column(DateTime, nullable=True)
    last_activity_at = Column(DateTime, nullable=True)
    final_grade = Column(Float, nullable=True)
    
    __table_args__ = (
        Index('idx_enrollment_course', 'course_id'),
        Index('idx_enrollment_user', 'user_id'),
        Index('idx_enrollment_completion', 'completed_at'),
    )

class DailyStats(Base):
    """Résumé journalier des statistiques"""
    __tablename__ = "daily_stats"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    date = Column(Date, nullable=False, unique=True)
    total_users = Column(Integer, default=0)
    new_users = Column(Integer, default=0)
    total_courses = Column(Integer, default=0)
    new_courses = Column(Integer, default=0)
    total_enrollments = Column(Integer, default=0)
    new_enrollments = Column(Integer, default=0)
    total_views = Column(Integer, default=0)
    total_completions = Column(Integer, default=0)
    revenue = Column(Float, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    __table_args__ = (
        Index('idx_daily_stats_date', 'date'),
    )

class InstructorPerformance(Base):
    """Performance des instructeurs"""
    __tablename__ = "instructor_performance"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    instructor_id = Column(String, nullable=False)
    course_id = Column(String, nullable=False)
    total_enrollments = Column(Integer, default=0)
    completions = Column(Integer, default=0)
    avg_rating = Column(Float, default=0)
    total_reviews = Column(Integer, default=0)
    total_revenue = Column(Float, default=0)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    __table_args__ = (
        Index('idx_instructor_perf_instructor', 'instructor_id'),
        Index('idx_instructor_perf_course', 'course_id'),
    )
    