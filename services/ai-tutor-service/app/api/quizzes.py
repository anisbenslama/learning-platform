from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
from ..core.database import get_db
from ..models.quiz import GeneratedQuiz, QuizAttempt
from ..schemas.tutor import (
    QuizGenerationRequest, Quiz, QuizAttemptSubmit, QuizResult
)
from ..services.llm_service import llm_service
from ..services.rag_service import rag_service

router = APIRouter(prefix="/quizzes", tags=["ai-tutor"])

@router.post("/generate", response_model=Quiz)
async def generate_quiz(
    request: QuizGenerationRequest,
    db: Session = Depends(get_db)
):
    """Generate a quiz based on course content"""
    
    # Get course content for context
    content = await rag_service.get_course_content(request.course_id)
    
    # If specific lesson, add lesson content
    if request.lesson_id:
        content += f"\nFocus on lesson {request.lesson_id}"
    
    # Generate questions using LLM
    topic = request.topic or "the course material"
    questions_data = await llm_service.generate_quiz_questions(
        topic=topic,
        content=content,
        num_questions=request.num_questions,
        difficulty=request.difficulty
    )
    
    # Save to database
    quiz = GeneratedQuiz(
        user_id=request.user_id,
        course_id=request.course_id,
        lesson_id=request.lesson_id,
        title=f"Quiz on {topic}",
        questions=questions_data,
        difficulty=request.difficulty
    )
    db.add(quiz)
    db.commit()
    db.refresh(quiz)
    
    return Quiz(
        id=quiz.id,
        title=quiz.title,
        questions=questions_data,
        difficulty=quiz.difficulty
    )

@router.post("/submit/{quiz_id}", response_model=QuizResult)
async def submit_quiz(
    quiz_id: int,
    submission: QuizAttemptSubmit,
    user_id: int = Query(...),
    db: Session = Depends(get_db)
):
    """Submit quiz answers and get score"""
    
    # Get quiz
    quiz = db.query(GeneratedQuiz).filter(GeneratedQuiz.id == quiz_id).first()
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")
    
    # Calculate score
    questions = quiz.questions
    correct_count = 0
    weak_areas = []
    
    for i, (question, answer) in enumerate(zip(questions, submission.answers)):
        if question.get('correct_answer') == answer:
            correct_count += 1
        else:
            weak_areas.append(question.get('text', f'Question {i+1}'))
    
    percentage = (correct_count / len(questions)) * 100
    passed = percentage >= 60
    
    # Generate feedback
    if passed:
        feedback = f"Excellent work! You scored {percentage:.1f}%. You've mastered this topic."
    else:
        feedback = f"Good attempt! You scored {percentage:.1f}%. Review {len(weak_areas)} areas and try again."
    
    # Save attempt
    attempt = QuizAttempt(
        quiz_id=quiz_id,
        user_id=user_id,
        answers=submission.answers,
        score=correct_count,
        max_score=len(questions)
    )
    db.add(attempt)
    db.commit()
    
    return QuizResult(
        score=correct_count,
        percentage=percentage,
        passed=passed,
        feedback=feedback,
        weak_areas=weak_areas
    )

@router.get("/history/{user_id}")
async def get_quiz_history(
    user_id: int,
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db)
):
    """Get user's quiz history"""
    attempts = db.query(QuizAttempt).filter(
        QuizAttempt.user_id == user_id
    ).order_by(QuizAttempt.completed_at.desc()).limit(limit).all()
    
    return attempts
