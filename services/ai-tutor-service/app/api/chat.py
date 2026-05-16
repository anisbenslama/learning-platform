from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from ..core.database import get_db
from ..core.config import config
from ..models.conversation import Conversation, Message, UserFeedback
from ..schemas.tutor import (
    ChatRequest, ChatResponse, ConversationHistory, 
    ChatMessage, FeedbackRequest
)
from ..services.llm_service import llm_service
from ..services.rag_service import rag_service

router = APIRouter(prefix="/chat", tags=["ai-tutor"])

@router.post("/send", response_model=ChatResponse)
async def send_message(
    request: ChatRequest,
    db: Session = Depends(get_db)
):
    """Send a message to the AI tutor"""
    
    # Get or create conversation
    if request.conversation_id:
        conversation = db.query(Conversation).filter(
            Conversation.id == request.conversation_id,
            Conversation.user_id == request.user_id
        ).first()
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")
    else:
        conversation = Conversation(
            user_id=request.user_id,
            course_id=request.course_id,
            title=request.message[:50]
        )
        db.add(conversation)
        db.commit()
        db.refresh(conversation)
    
    # Save user message
    user_message = Message(
        conversation_id=conversation.id,
        role="user",
        content=request.message
    )
    db.add(user_message)
    db.commit()
    
    # Get context if needed
    context = ""
    context_used = None
    if request.include_context and request.course_id:
        context_used = await rag_service.get_relevant_context(
            request.message,
            request.course_id
        )
        if context_used:
            context = "\n\n".join([c['content'] for c in context_used])
    
    # Generate response
    response_text = await llm_service.generate_response(
        request.message,
        context
    )
    
    # Save assistant message
    assistant_message = Message(
        conversation_id=conversation.id,
        role="assistant",
        content=response_text,
        context_used=context_used
    )
    db.add(assistant_message)
    db.commit()
    db.refresh(assistant_message)
    
    # Update conversation timestamp
    conversation.updated_at = datetime.utcnow()
    db.commit()
    
    return ChatResponse(
        conversation_id=conversation.id,
        message_id=assistant_message.id,
        response=response_text,
        context_used=context_used
    )

@router.get("/conversations/{user_id}", response_model=List[ConversationHistory])
async def get_conversations(
    user_id: int,
    db: Session = Depends(get_db)
):
    """Get all conversations for a user"""
    conversations = db.query(Conversation).filter(
        Conversation.user_id == user_id
    ).order_by(Conversation.updated_at.desc()).all()
    
    result = []
    for conv in conversations:
        messages = db.query(Message).filter(
            Message.conversation_id == conv.id
        ).order_by(Message.created_at).all()
        
        result.append(ConversationHistory(
            conversation_id=conv.id,
            title=conv.title,
            messages=[ChatMessage(role=m.role, content=m.content) for m in messages],
            created_at=conv.created_at,
            updated_at=conv.updated_at
        ))
    
    return result

@router.post("/feedback")
async def submit_feedback(
    feedback: FeedbackRequest,
    db: Session = Depends(get_db)
):
    """Submit feedback on AI response"""
    
    # Check if message exists
    message = db.query(Message).filter(Message.id == feedback.message_id).first()
    if not message:
        raise HTTPException(status_code=404, detail="Message not found")
    
    # Save feedback
    user_feedback = UserFeedback(
        user_id=feedback.user_id,
        message_id=feedback.message_id,
        rating=feedback.rating,
        is_helpful=feedback.is_helpful,
        comment=feedback.comment
    )
    db.add(user_feedback)
    db.commit()
    
    return {"message": "Feedback submitted successfully"}
