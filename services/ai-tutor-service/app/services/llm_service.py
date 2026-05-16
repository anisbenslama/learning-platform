import httpx
import json
from typing import List, Dict, Any, Optional
from ..core.config import config

class LLMService:
    def __init__(self):
        self.use_local = config.USE_LOCAL_LLM
        
    async def generate_response(
        self, 
        prompt: str, 
        context: str = "",
        temperature: float = 0.7
    ) -> str:
        """Generate a response using LLM"""
        
        if self.use_local:
            return await self._generate_local(prompt, context, temperature)
        else:
            return await self._generate_openai(prompt, context, temperature)
    
    async def _generate_local(self, prompt: str, context: str, temperature: float) -> str:
        """Use local LLM (simulated for now)"""
        # For production, you would use something like Ollama, Llama.cpp, etc.
        # This is a mock response for development
        
        system_prompt = """You are an AI tutor for an online learning platform. 
        Provide helpful, educational responses. Be concise but thorough.
        If you don't know something, say so honestly."""
        
        full_prompt = f"{system_prompt}\n\nContext: {context}\n\nQuestion: {prompt}\n\nAnswer:"
        
        # Simulated response - in production, call actual LLM
        response = f"Based on the course material, {prompt.lower()} is an important concept. " \
                   f"I recommend reviewing the relevant sections and practicing with examples. " \
                   f"Would you like me to explain a specific aspect in more detail?"
        
        return response
    
    async def _generate_openai(self, prompt: str, context: str, temperature: float) -> str:
        """Use OpenAI API"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://api.openai.com/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {config.OPENAI_API_KEY}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": "gpt-3.5-turbo",
                        "messages": [
                            {"role": "system", "content": "You are an AI tutor for an online learning platform."},
                            {"role": "user", "content": f"Context: {context}\n\nQuestion: {prompt}"}
                        ],
                        "temperature": temperature
                    },
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    data = response.json()
                    return data["choices"][0]["message"]["content"]
                else:
                    return "I'm having trouble generating a response right now. Please try again."
        except Exception as e:
            print(f"OpenAI error: {e}")
            return "I encountered an error. Please try again later."
    
    async def generate_quiz_questions(
        self,
        topic: str,
        content: str,
        num_questions: int = 5,
        difficulty: str = "medium"
    ) -> List[Dict[str, Any]]:
        """Generate quiz questions based on content"""
        
        prompt = f"""Generate {num_questions} {difficulty} difficulty quiz questions about: {topic}
        
Content: {content}

Format each question as JSON with:
- text: the question
- options: array of 4 possible answers
- correct_answer: index (0-3) of correct answer
- explanation: explanation of the correct answer

Return as JSON array."""
        
        # Simulated quiz generation
        questions = []
        for i in range(num_questions):
            questions.append({
                "id": i + 1,
                "text": f"What is the main concept of {topic}?",
                "options": [
                    "Option A: Basic understanding",
                    "Option B: Advanced concept",
                    "Option C: Practical application",
                    "Option D: Theoretical foundation"
                ],
                "correct_answer": 0,
                "explanation": f"This is the fundamental concept of {topic}."
            })
        
        return questions
    
    async def generate_recommendation_reason(
        self,
        course_title: str,
        user_history: str
    ) -> str:
        """Generate explanation for course recommendation"""
        
        prompt = f"""Based on user's learning history: {user_history}
        Explain why they should take the course: {course_title}
        Provide a personalized reason in 1-2 sentences."""
        
        return f"Based on your learning patterns, {course_title} aligns with your interests in this subject area."

llm_service = LLMService()
