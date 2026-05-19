from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List

# Course Schemas
class CourseCreate(BaseModel):
    title: str
    description: str
    price: float = 0
    category: Optional[str] = None
    level: Optional[str] = None
    thumbnail: Optional[str] = None

class CourseUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    category: Optional[str] = None
    level: Optional[str] = None
    thumbnail: Optional[str] = None

class CourseResponse(BaseModel):
    id: str
    title: str
    description: str
    price: float
    instructor_id: str
    thumbnail: Optional[str]
    category: Optional[str]
    level: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True

# Lesson Schemas
class LessonCreate(BaseModel):
    title: str
    content: str
    video_url: Optional[str] = None
    duration: int = 0
    order: int = 0

class LessonResponse(BaseModel):
    id: str
    course_id: str
    title: str
    content: str
    video_url: Optional[str]
    duration: int
    order: int
    created_at: datetime
    
    class Config:
        from_attributes = True

# Enrollment Schemas
class EnrollmentCreate(BaseModel):
    user_id: str
    course_id: str

class EnrollmentResponse(BaseModel):
    id: str
    user_id: str
    course_id: str
    progress: float
    enrolled_at: datetime
    completed_at: Optional[datetime]
    
    class Config:
        from_attributes = True
        