from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum

class MessageRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"

class ChatMessage(BaseModel):
    role: MessageRole
    content: str

class ChatRequest(BaseModel):
    user_id: int
    course_id: Optional[int] = None
    lesson_id: Optional[int] = None
    message: str
    conversation_id: Optional[int] = None
    include_context: bool = True

class ChatResponse(BaseModel):
    conversation_id: int
    message_id: int
    response: str
    context_used: Optional[List[Dict[str, Any]]] = None

class ConversationHistory(BaseModel):
    conversation_id: int
    title: str
    messages: List[ChatMessage]
    created_at: datetime
    updated_at: datetime

class RecommendationRequest(BaseModel):
    user_id: int
    limit: int = 5
    include_reasons: bool = True

class CourseRecommendation(BaseModel):
    course_id: int
    course_title: str
    score: float
    reason: Optional[str] = None
    matched_topics: Optional[List[str]] = None

class QuizGenerationRequest(BaseModel):
    user_id: int
    course_id: int
    lesson_id: Optional[int] = None
    topic: Optional[str] = None
    num_questions: int = Field(5, ge=1, le=20)
    difficulty: str = Field("medium", pattern="^(easy|medium|hard)$")

class Question(BaseModel):
    id: int
    text: str
    options: List[str]
    correct_answer: int
    explanation: str

class Quiz(BaseModel):
    id: int
    title: str
    questions: List[Question]
    difficulty: str

class QuizAttemptSubmit(BaseModel):
    quiz_id: int
    answers: List[int]

class QuizResult(BaseModel):
    score: float
    percentage: float
    passed: bool
    feedback: str
    weak_areas: List[str]

class FeedbackRequest(BaseModel):
    user_id: int
    message_id: int
    rating: int = Field(..., ge=1, le=5)
    is_helpful: bool
    comment: Optional[str] = None

class QnAPair(BaseModel):
    question: str
    answer: str
    similarity: float
    