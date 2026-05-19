from pydantic import BaseModel
from datetime import datetime, date
from typing import Optional, List

class CourseViewCreate(BaseModel):
    course_id: str
    user_id: Optional[str] = None
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    referrer: Optional[str] = None

class CourseViewResponse(BaseModel):
    id: str
    course_id: str
    user_id: Optional[str]
    viewed_at: datetime
    
    class Config:
        from_attributes = True

class UserActivityCreate(BaseModel):
    user_id: str
    activity_type: str
    course_id: Optional[str] = None
    lesson_id: Optional[str] = None
    metadata: Optional[str] = None

class UserActivityResponse(BaseModel):
    id: str
    user_id: str
    activity_type: str
    course_id: Optional[str]
    lesson_id: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True

class DailyStatsResponse(BaseModel):
    id: str
    date: date
    total_users: int
    new_users: int
    total_courses: int
    new_courses: int
    total_enrollments: int
    new_enrollments: int
    total_views: int
    total_completions: int
    revenue: float
    
    class Config:
        from_attributes = True

class InstructorPerformanceResponse(BaseModel):
    id: str
    instructor_id: str
    course_id: str
    total_enrollments: int
    completions: int
    avg_rating: float
    total_reviews: int
    total_revenue: float
    updated_at: datetime
    
    class Config:
        from_attributes = True

class CourseAnalyticsResponse(BaseModel):
    course_id: str
    title: str
    total_views: int
    total_enrollments: int
    completions: int
    completion_rate: float
    avg_rating: float
    total_revenue: float
    daily_views: List[dict]
    daily_enrollments: List[dict]

class DashboardResponse(BaseModel):
    total_users: int
    total_courses: int
    total_enrollments: int
    total_revenue: float
    completion_rate: float
    daily_active_users: int
    top_courses: List[dict]
    recent_activities: List[UserActivityResponse]
    