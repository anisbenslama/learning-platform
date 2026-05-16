from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from ..core.database import get_db
from ..core.redis_client import redis_client
from ..schemas.analytics import AnalyticsEventCreate, AnalyticsEvent
from ..services.tracker import AnalyticsTracker

router = APIRouter(prefix="/events", tags=["analytics"])

@router.post("/track", response_model=AnalyticsEvent)
async def track_event(
    event: AnalyticsEventCreate,
    request: Request,
    db: Session = Depends(get_db)
):
    """Track an analytics event"""
    
    # Add request metadata
    event.ip_address = request.client.host if request.client else None
    event.user_agent = request.headers.get("user-agent")
    
    # Track the event
    tracked_event = AnalyticsTracker.track_event(db, event)
    
    return tracked_event

@router.get("/realtime")
async def get_realtime_stats():
    """Get real-time statistics"""
    return AnalyticsTracker.get_realtime_stats()

@router.post("/page-view")
async def track_page_view(
    page: str,
    user_id: int,
    course_id: int = None,
    db: Session = Depends(get_db)
):
    """Track a page view (simplified)"""
    event = AnalyticsEventCreate(
        event_type="course_view" if course_id else "page_view",
        user_id=user_id,
        course_id=course_id,
        metadata={"page": page}
    )
    return await track_event(event, None, db)
