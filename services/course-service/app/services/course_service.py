from sqlalchemy.orm import Session
from typing import Optional
from ..models.course import Course, Enrollment

class CourseService:
    @staticmethod
    def get_course_with_progress(db: Session, course_id: int, user_id: int):
        course = db.query(Course).filter(Course.id == course_id).first()
        if not course:
            return None
        
        enrollment = db.query(Enrollment).filter(
            Enrollment.course_id == course_id,
            Enrollment.user_id == user_id
        ).first()
        
        return {
            "course": course,
            "enrolled": enrollment is not None,
            "progress": enrollment.progress if enrollment else 0
        }                                                 
    