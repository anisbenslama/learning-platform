from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List
from ..schemas.tutor import RecommendationRequest, CourseRecommendation
from ..services.recommendation_engine import recommendation_engine

router = APIRouter(prefix="/recommendations", tags=["ai-tutor"])

@router.get("/courses/{user_id}", response_model=List[CourseRecommendation])
async def recommend_courses(
    user_id: int,
    limit: int = Query(5, ge=1, le=20),
    include_reasons: bool = Query(True)
):
    """Get personalized course recommendations"""
    recommendations = await recommendation_engine.recommend_courses(
        user_id=user_id,
        limit=limit,
        include_reasons=include_reasons
    )
    return recommendations

@router.get("/trending")
async def get_trending_courses(
    limit: int = Query(5, ge=1, le=20)
):
    """Get trending courses based on enrollments"""
    # This would integrate with analytics service
    return {
        "trending_courses": [],
        "message": "Integrate with analytics service for real trending data"
    }
