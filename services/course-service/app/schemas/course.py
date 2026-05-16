from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

class LessonBase(BaseModel):
    title: str
    content_type: str
    content_url: Optional[str] = None
    duration_minutes: int
    order: int
    is_free: bool = False

class LessonCreate(LessonBase):
    pass

class Lesson(LessonBase):
    id: int
    course_id: int
    
    class Config:
        from_attributes = True

class CourseBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    price: float = 0
    level: str
    category: str
    thumbnail_url: Optional[str] = None
    duration_hours: float

class CourseCreate(CourseBase):
    pass

class Course(CourseBase):
    id: int
    instructor_id: int
    is_published: bool
    created_at: datetime
    updated_at: datetime
    lessons: List[Lesson] = []
    
    class Config:
        from_attributes = True

class EnrollmentCreate(BaseModel):
    course_id: int

class Enrollment(BaseModel):
    id: int
    user_id: int
    course_id: int
    enrolled_at: datetime
    progress: float
    completed_at: Optional[datetime]
    
    class Config:
        from_attributes = True
        