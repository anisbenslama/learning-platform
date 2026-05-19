from sqlalchemy import Column, String, Float, DateTime, Text, Integer
from app.core.database import Base
from datetime import datetime
import uuid

class Course(Base):
    __tablename__ = "courses"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    title = Column(String, nullable=False)
    description = Column(Text)
    price = Column(Float, default=0)
    instructor_id = Column(String, nullable=False)
    thumbnail = Column(String, nullable=True)
    category = Column(String, nullable=True)
    level = Column(String, nullable=True)  # beginner, intermediate, advanced
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Lesson(Base):
    __tablename__ = "lessons"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    course_id = Column(String, nullable=False)
    title = Column(String, nullable=False)
    content = Column(Text)
    video_url = Column(String, nullable=True)
    duration = Column(Integer, default=0)  # en minutes
    order = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

class Enrollment(Base):
    __tablename__ = "enrollments"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, nullable=False)
    course_id = Column(String, nullable=False)
    progress = Column(Float, default=0)  # 0 à 100
    enrolled_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    