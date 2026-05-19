from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from app.core.database import get_db
from app.schemas.course import (
    CourseCreate, CourseResponse, CourseUpdate,
    LessonCreate, LessonResponse,
    EnrollmentResponse, EnrollmentCreate
)
from app.services.course_service import CourseService
from app.models.course import Course, Lesson, Enrollment

router = APIRouter()

# ==================== Course Endpoints ====================

@router.get("/", response_model=List[CourseResponse])
def get_courses(
    category: Optional[str] = Query(None),
    level: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """Récupérer tous les cours avec filtres optionnels"""
    courses = CourseService.get_all_courses(db, category, level)
    return courses

@router.get("/{course_id}", response_model=CourseResponse)
def get_course(course_id: str, db: Session = Depends(get_db)):
    """Récupérer un cours par son ID"""
    course = CourseService.get_course_by_id(db, course_id)
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    return course

@router.post("/", response_model=CourseResponse, status_code=status.HTTP_201_CREATED)
def create_course(
    course: CourseCreate,
    instructor_id: str = "instructor_001",  # À remplacer par JWT
    db: Session = Depends(get_db)
):
    """Créer un nouveau cours"""
    return CourseService.create_course(db, course, instructor_id)

@router.put("/{course_id}", response_model=CourseResponse)
def update_course(
    course_id: str,
    course_update: CourseUpdate,
    db: Session = Depends(get_db)
):
    """Mettre à jour un cours"""
    course = CourseService.update_course(db, course_id, course_update)
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    return course

@router.delete("/{course_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_course(course_id: str, db: Session = Depends(get_db)):
    """Supprimer un cours"""
    deleted = CourseService.delete_course(db, course_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Course not found")

# ==================== Lesson Endpoints ====================

@router.get("/{course_id}/lessons", response_model=List[LessonResponse])
def get_lessons(course_id: str, db: Session = Depends(get_db)):
    """Récupérer toutes les leçons d'un cours"""
    return CourseService.get_lessons_by_course(db, course_id)

@router.post("/{course_id}/lessons", response_model=LessonResponse, status_code=status.HTTP_201_CREATED)
def create_lesson(
    course_id: str,
    lesson: LessonCreate,
    db: Session = Depends(get_db)
):
    """Ajouter une leçon à un cours"""
    course = CourseService.get_course_by_id(db, course_id)
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    return CourseService.create_lesson(db, course_id, lesson)

# ==================== Enrollment Endpoints ====================

@router.post("/{course_id}/enroll", response_model=EnrollmentResponse)
def enroll_in_course(
    course_id: str,
    enrollment: EnrollmentCreate,
    db: Session = Depends(get_db)
):
    """Inscrire un utilisateur à un cours"""
    result = CourseService.enroll_user(db, enrollment.user_id, course_id)
    if not result:
        raise HTTPException(status_code=400, detail="Already enrolled")
    return result

@router.get("/user/{user_id}/enrollments", response_model=List[EnrollmentResponse])
def get_user_enrollments(user_id: str, db: Session = Depends(get_db)):
    """Récupérer les inscriptions d'un utilisateur"""
    return CourseService.get_user_enrollments(db, user_id)

@router.put("/{course_id}/progress")
def update_progress(
    course_id: str,
    user_id: str,
    progress: float,
    db: Session = Depends(get_db)
):
    """Mettre à jour la progression d'un utilisateur"""
    result = CourseService.update_progress(db, user_id, course_id, progress)
    if not result:
        raise HTTPException(status_code=404, detail="Enrollment not found")
    return {"message": "Progress updated", "progress": progress}
