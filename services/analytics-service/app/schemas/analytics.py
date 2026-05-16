from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime, date
from enum import Enum

class EventType(str, Enum):
    COURSE_VIEW = "course_view"
    LESSON_VIEW = "lesson_view"
    COURSE_ENROLLMENT = "course_enrollment"
    LESSON_COMPLETION = "lesson_completion"
    COURSE_COMPLETION = "course_completion"
    SEARCH = "search"
    REVIEW = "review"
    AI_CHAT = "ai_chat"
    QUIZ_ATTEMPT = "quiz_attempt"

class AnalyticsEventCreate(BaseModel):
    event_type: EventType
    user_id: int
    course_id: Optional[int] = None
    lesson_id: Optional[int] = None
    metadata: Optional[Dict[str, Any]] = {}
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    session_id: Optional[str] = None

class AnalyticsEvent(AnalyticsEventCreate):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

# Dashboard Schemas
class DateRange(BaseModel):
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    period: Optional[str] = Field(None, pattern="^(day|week|month|year)$")

class CourseStats(BaseModel):
    course_id: int
    course_title: str
    views: int
    enrollments: int
    completions: int
    average_progress: float
    revenue: float

class DashboardOverview(BaseModel):
    total_users: int
    total_courses: int
    total_enrollments: int
    total_views: int
    total_completions: int
    total_revenue: float
    average_rating: float
    active_users_today: int
    conversion_rate: float

class TimeSeriesData(BaseModel):
    date: date
    value: int
    metric: str

class TopCoursesResponse(BaseModel):
    most_viewed: List[CourseStats]
    most_enrolled: List[CourseStats]
    highest_rated: List[CourseStats]

class UserEngagement(BaseModel):
    user_id: int
    user_name: str
    total_views: int
    total_time_spent: int
    courses_enrolled: int
    courses_completed: int
    last_active: datetime

class AnalyticsReport(BaseModel):
    overview: DashboardOverview
    daily_stats: List[TimeSeriesData]
    top_courses: TopCoursesResponse
    category_distribution: Dict[str, int]
    level_distribution: Dict[str, int]
    