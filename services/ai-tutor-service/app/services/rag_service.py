import httpx
from typing import List, Dict, Any, Optional
from ..core.config import config

class RAGService:
    def __init__(self):
        self.course_service_url = config.COURSE_SERVICE_URL
        
    async def get_course_content(self, course_id: int) -> str:
        """Fetch course content for RAG context"""
        try:
            async with httpx.AsyncClient() as client:
                # Get course details
                course_response = await client.get(
                    f"{self.course_service_url}/courses/{course_id}",
                    timeout=10.0
                )
                
                if course_response.status_code == 200:
                    course = course_response.json()
                    
                    # Get lessons
                    lessons_response = await client.get(
                        f"{self.course_service_url}/courses/{course_id}/lessons",
                        timeout=10.0
                    )
                    
                    content = f"Course: {course.get('title', '')}\n"
                    content += f"Description: {course.get('description', '')}\n\n"
                    
                    if lessons_response.status_code == 200:
                        lessons = lessons_response.json()
                        for lesson in lessons[:5]:  # Limit to first 5 lessons
                            content += f"Lesson: {lesson.get('title', '')}\n"
                            if lesson.get('content_text'):
                                content += f"Content: {lesson.get('content_text')}\n\n"
                    
                    return content
                else:
                    return "Course content not available"
        except Exception as e:
            print(f"Error fetching course content: {e}")
            return "Unable to retrieve course content"
    
    async def get_relevant_context(
        self,
        query: str,
        course_id: Optional[int] = None,
        top_k: int = 3
    ) -> List[Dict[str, Any]]:
        """Retrieve relevant context for the query"""
        
        contexts = []
        
        if course_id:
            # Get course content
            content = await self.get_course_content(course_id)
            
            # Simple keyword matching for relevance
            # In production, use vector embeddings and semantic search
            query_terms = set(query.lower().split())
            
            # Split content into chunks
            chunks = content.split('\n\n')
            
            for chunk in chunks:
                chunk_terms = set(chunk.lower().split())
                relevance = len(query_terms.intersection(chunk_terms))
                
                if relevance > 0:
                    contexts.append({
                        "content": chunk[:500],
                        "relevance_score": relevance,
                        "source": "course_content"
                    })
            
            # Sort by relevance and limit
            contexts.sort(key=lambda x: x['relevance_score'], reverse=True)
            contexts = contexts[:top_k]
        
        return contexts

rag_service = RAGService()
