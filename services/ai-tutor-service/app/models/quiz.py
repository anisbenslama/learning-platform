from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON, Float, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from ..core.database import Base

class GeneratedQuiz(Base):
    __tablename__ = "generated_quizzes"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False, index=True)
    course_id = Column(Integer, nullable=False)
    lesson_id = Column(Integer, nullable=True)
    title = Column(String(200), nullable=False)
    questions = Column(JSON, nullable=False)  # List of question objects
    difficulty = Column(String(20))  # easy, medium, hard
    created_at = Column(DateTime, default=datetime.utcnow)

class QuizAttempt(Base):
    __tablename__ = "quiz_attempts"
    
    id = Column(Integer, primary_key=True, index=True)
    quiz_id = Column(Integer, ForeignKey("generated_quizzes.id"), nullable=False)
    user_id = Column(Integer, nullable=False)
    answers = Column(JSON, nullable=False)
    score = Column(Float)
    max_score = Column(Float)
    completed_at = Column(DateTime, default=datetime.utcnow)
    