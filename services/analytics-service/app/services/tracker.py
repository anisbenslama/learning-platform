from sqlalchemy.orm import Session
from datetime import datetime, date
from ..models.event import AnalyticsEvent, DailyStats
from ..schemas.analytics import AnalyticsEventCreate, EventType
from ..core.redis_client import redis_client

class AnalyticsTracker:
    
    @staticmethod
    def track_event(db: Session, event: AnalyticsEventCreate) -> AnalyticsEvent:
        """Track an analytics event"""
        # Save to database
        db_event = AnalyticsEvent(**event.dict())
        db.add(db_event)
        db.commit()
        db.refresh(db_event)
        
        # Update Redis counters
        redis_key = f"stats:{event.event_type}:{date.today()}"
        redis_client.incr(redis_key)
        
        if event.course_id:
            redis_client.hincrby(f"course_stats:{event.course_id}", event.event_type, 1)
        
        # Update daily stats
        AnalyticsTracker._update_daily_stats(db, event)
        
        return db_event
    
    @staticmethod
    def _update_daily_stats(db: Session, event: AnalyticsEventCreate):
        """Aggregate daily statistics"""
        today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        
        # Check if stats exist for today
        stats = db.query(DailyStats).filter(
            DailyStats.date == today,
            DailyStats.metric_type == event.event_type,
            DailyStats.course_id == event.course_id
        ).first()
        
        if stats:
            stats.value += 1
        else:
            stats = DailyStats(
                date=today,
                metric_type=event.event_type,
                value=1,
                course_id=event.course_id
            )
            db.add(stats)
        
        db.commit()
    
    @staticmethod
    def get_realtime_stats() -> dict:
        """Get real-time statistics from Redis"""
        today = date.today()
        return {
            "course_views_today": int(redis_client.get(f"stats:{EventType.COURSE_VIEW}:{today}") or 0),
            "enrollments_today": int(redis_client.get(f"stats:{EventType.COURSE_ENROLLMENT}:{today}") or 0),
            "lesson_completions_today": int(redis_client.get(f"stats:{EventType.LESSON_COMPLETION}:{today}") or 0),
        }
    