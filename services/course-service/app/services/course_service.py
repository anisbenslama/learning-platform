from sqlalchemy.orm import Session
from sqlalchemy import and_
from app.models.course import Course, Lesson, Enrollment
from app.schemas.course import CourseCreate, CourseUpdate, LessonCreate
import redis
import json
import os

# Configuration Redis
REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379")
redis_client = redis.from_url(REDIS_URL)

class CourseService:
    
    @staticmethod
    def get_all_courses(db: Session, category: str = None, level: str = None):
        cache_key = f"courses:{category}:{level}"
        cached = redis_client.get(cache_key)
        
        if cached:
            return json.loads(cached)
        
        query = db.query(Course)
        if category:
            query = query.filter(Course.category == category)
        if level:
            query = query.filter(Course.level == level)
        
        courses = query.all()
        redis_client.setex(cache_key, 300, json.dumps([c.__dict__ for c in courses], default=str))
        
        return courses
    
    @staticmethod
    def get_course_by_id(db: Session, course_id: str):
        cache_key = f"course:{course_id}"
        cached = redis_client.get(cache_key)
        
        if cached:
            return json.loads(cached)
        
        course = db.query(Course).filter(Course.id == course_id).first()
        if course:
            redis_client.setex(cache_key, 300, json.dumps(course.__dict__, default=str))
        
        return course
    
    @staticmethod
    def create_course(db: Session, course: CourseCreate, instructor_id: str):
        new_course = Course(
            title=course.title,
            description=course.description,
            price=course.price,
            category=course.category,
            level=course.level,
            thumbnail=course.thumbnail,
            instructor_id=instructor_id
        )
        db.add(new_course)
        db.commit()
        db.refresh(new_course)
        
        # Invalidate cache
        redis_client.delete("courses:None:None")
        
        return new_course
    
    @staticmethod
    def update_course(db: Session, course_id: str, course_update: CourseUpdate):
        course = db.query(Course).filter(Course.id == course_id).first()
        if not course:
            return None
        
        for key, value in course_update.model_dump(exclude_unset=True).items():
            setattr(course, key, value)
        
        db.commit()
        db.refresh(course)
        
        # Invalidate cache
        redis_client.delete(f"course:{course_id}")
        redis_client.delete("courses:None:None")
        
        return course
    
    @staticmethod
    def delete_course(db: Session, course_id: str):
        course = db.query(Course).filter(Course.id == course_id).first()
        if not course:
            return False
        
        # Delete lessons first
        db.query(Lesson).filter(Lesson.course_id == course_id).delete()
        # Delete enrollments
        db.query(Enrollment).filter(Enrollment.course_id == course_id).delete()
        # Delete course
        db.delete(course)
        db.commit()
        
        # Invalidate cache
        redis_client.delete(f"course:{course_id}")
        redis_client.delete("courses:None:None")
        
        return True
    
    # ==================== Lesson Methods ====================
    
    @staticmethod
    def get_lessons_by_course(db: Session, course_id: str):
        cache_key = f"lessons:{course_id}"
        cached = redis_client.get(cache_key)
        
        if cached:
            return json.loads(cached)
        
        lessons = db.query(Lesson).filter(Lesson.course_id == course_id).order_by(Lesson.order).all()
        redis_client.setex(cache_key, 300, json.dumps([l.__dict__ for l in lessons], default=str))
        
        return lessons
    
    @staticmethod
    def create_lesson(db: Session, course_id: str, lesson: LessonCreate):
        new_lesson = Lesson(
            course_id=course_id,
            title=lesson.title,
            content=lesson.content,
            video_url=lesson.video_url,
            duration=lesson.duration,
            order=lesson.order
        )
        db.add(new_lesson)
        db.commit()
        db.refresh(new_lesson)
        
        # Invalidate cache
        redis_client.delete(f"lessons:{course_id}")
        
        return new_lesson
    
    # ==================== Enrollment Methods ====================
    
    @staticmethod
    def enroll_user(db: Session, user_id: str, course_id: str):
        existing = db.query(Enrollment).filter(
            and_(Enrollment.user_id == user_id, Enrollment.course_id == course_id)
        ).first()
        
        if existing:
            return None
        
        enrollment = Enrollment(user_id=user_id, course_id=course_id)
        db.add(enrollment)
        db.commit()
        db.refresh(enrollment)
        
        return enrollment
    
    @staticmethod
    def get_user_enrollments(db: Session, user_id: str):
        cache_key = f"enrollments:{user_id}"
        cached = redis_client.get(cache_key)
        
        if cached:
            return json.loads(cached)
        
        enrollments = db.query(Enrollment).filter(Enrollment.user_id == user_id).all()
        redis_client.setex(cache_key, 300, json.dumps([e.__dict__ for e in enrollments], default=str))
        
        return enrollments
    
    @staticmethod
    def update_progress(db: Session, user_id: str, course_id: str, progress: float):
        enrollment = db.query(Enrollment).filter(
            and_(Enrollment.user_id == user_id, Enrollment.course_id == course_id)
        ).first()
        
        if not enrollment:
            return None
        
        enrollment.progress = progress
        if progress >= 100:
            enrollment.completed_at = datetime.utcnow()
        
        db.commit()
        
        # Invalidate cache
        redis_client.delete(f"enrollments:{user_id}")
        
        return enrollment
    