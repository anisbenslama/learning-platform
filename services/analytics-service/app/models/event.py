from sqlalchemy import Column, Integer, String, DateTime, Float, JSON, Index
from datetime import datetime
from ..core.database import Base

class AnalyticsEvent(Base):
    __tablename__ = "analytics_events"
    
    id = Column(Integer, primary_key=True, index=True)
    event_type = Column(String(50), nullable=False, index=True)  # view, enrollment, completion, etc.
    user_id = Column(Integer, nullable=False, index=True)
    course_id = Column(Integer, index=True)
    lesson_id = Column(Integer, nullable=True)
    metadata = Column(JSON, default=dict)
    ip_address = Column(String(45), nullable=True)
    user_agent = Column(String(500), nullable=True)
    session_id = Column(String(100), index=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    __table_args__ = (
        Index('idx_event_type_created', 'event_type', 'created_at'),
        Index('idx_user_course', 'user_id', 'course_id'),
    )

class DailyStats(Base):
    __tablename__ = "daily_stats"
    
    id = Column(Integer, primary_key=True, index=True)
    date = Column(DateTime, nullable=False, index=True)
    metric_type = Column(String(50), nullable=False)  # views, enrollments, completions, revenue
    value = Column(Integer, default=0)
    course_id = Column(Integer, nullable=True, index=True)
    category = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    __table_args__ = (
        Index('idx_date_metric_course', 'date', 'metric_type', 'course_id'),
    )
    