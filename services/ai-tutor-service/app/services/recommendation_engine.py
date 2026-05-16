import httpx
from typing import List, Dict, Any, Optional
from collections import Counter
from ..core.config import config
from .llm_service import llm_service

class RecommendationEngine:
    def __init__(self):
        self.course_service_url = config.COURSE_SERVICE_URL
        self.user_service_url = config.USER_SERVICE_URL
        
    async def get_user_interests(self, user_id: int) -> List[str]:
        """Extract user interests from enrolled courses and activity"""
        try:
            async with httpx.AsyncClient() as client:
                # Get user enrollments
                response = await client.get(
                    f"{self.course_service_url}/courses/my-enrollments?user_id={user_id}",
                    timeout=10.0
                )
                
                if response.status_code == 200:
                    enrollments = response.json()
                    # Extract categories or tags from courses
                    interests = []
                    for enrollment in enrollments:
                        if enrollment.get('course_title'):
                            interests.append(enrollment['course_title'])
                    return interests
        except Exception as e:
            print(f"Error getting user interests: {e}")
        
        return []
    
    async def recommend_courses(
        self,
        user_id: int,
        limit: int = 5,
        include_reasons: bool = True
    ) -> List[Dict[str, Any]]:
        """Get personalized course recommendations"""
        
        # Get user interests
        interests = await self.get_user_interests(user_id)
        
        # Fetch all courses
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.course_service_url}/courses/",
                    timeout=10.0
                )
                
                if response.status_code == 200:
                    courses = response.json()
                    
                    # Simple recommendation based on keyword matching
                    recommendations = []
                    for course in courses:
                        if not course.get('is_published'):
                            continue
                            
                        # Calculate relevance score
                        score = 0
                        course_text = f"{course.get('title', '')} {course.get('description', '')}".lower()
                        
                        for interest in interests:
                            if interest.lower() in course_text:
                                score += 25
                        
                        # Add popularity factor
                        score += min(course.get('total_students', 0) / 100, 25)
                        
                        if score > 0:
                            recommendation = {
                                "course_id": course['id'],
                                "course_title": course['title'],
                                "score": score
                            }
                            
                            if include_reasons and score > 0:
                                reason = await llm_service.generate_recommendation_reason(
                                    course['title'],
                                    ", ".join(interests[:3])
                                )
                                recommendation["reason"] = reason
                            
                            recommendations.append(recommendation)
                    
                    # Sort by score and limit
                    recommendations.sort(key=lambda x: x['score'], reverse=True)
                    return recommendations[:limit]
                    
        except Exception as e:
            print(f"Error recommending courses: {e}")
        
        return []

recommendation_engine = RecommendationEngine()
