from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from ..core.database import get_db
from ..models.course import Course, Lesson, Enrollment
from ..schemas.course import (
    CourseCreate, Course as CourseSchema, 
    LessonCreate, EnrollmentCreate
)

router = APIRouter(prefix="/courses", tags=["courses"])

@router.post("/", response_model=CourseSchema, status_code=status.HTTP_201_CREATED)
async def create_course(
    course: CourseCreate,
    instructor_id: int = Query(...),
    db: Session = Depends(get_db)
):
    db_course = Course(**course.dict(), instructor_id=instructor_id)
    db.add(db_course)
    db.commit()
    db.refresh(db_course)
    return db_course

@router.get("/", response_model=List[CourseSchema])
async def get_courses(
    skip: int = 0,
    limit: int = 100,
    category: Optional[str] = None,
    level: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Course).filter(Course.is_published == True)
    
    if category:
        query = query.filter(Course.category == category)
    if level:
        query = query.filter(Course.level == level)
    
    courses = query.offset(skip).limit(limit).all()
    return courses

@router.get("/{course_id}", response_model=CourseSchema)
async def get_course(course_id: int, db: Session = Depends(get_db)):
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    return course

@router.post("/{course_id}/lessons", response_model=LessonCreate)
async def add_lesson(
    course_id: int,
    lesson: LessonCreate,
    instructor_id: int = Query(...),
    db: Session = Depends(get_db)
):
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course or course.instructor_id != instructor_id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    db_lesson = Lesson(**lesson.dict(), course_id=course_id)
    db.add(db_lesson)
    db.commit()
    db.refresh(db_lesson)
    return db_lesson

@router.post("/enroll")
async def enroll_course(
    enrollment: EnrollmentCreate,
    user_id: int = Query(...),
    db: Session = Depends(get_db)
):
    existing = db.query(Enrollment).filter(
        Enrollment.user_id == user_id,
        Enrollment.course_id == enrollment.course_id
    ).first()
    
    if existing:
        raise HTTPException(status_code=400, detail="Already enrolled")
    
    db_enrollment = Enrollment(user_id=user_id, **enrollment.dict())
    db.add(db_enrollment)
    db.commit()
    db.refresh(db_enrollment)
    return {"message": "Successfully enrolled", "enrollment_id": db_enrollment.id}

@router.get("/my-enrollments", response_model=List[Enrollment])
async def get_my_enrollments(
    user_id: int = Query(...),
    db: Session = Depends(get_db)
):
    enrollments = db.query(Enrollment).filter(Enrollment.user_id == user_id).all()
    return enrollments
