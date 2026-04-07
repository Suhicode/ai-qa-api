import os
import logging
from typing import Dict, Any
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from groq import Groq
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="AI Q&A API",
    description="AI-powered question answering API using Groq",
    version="1.0.0"
)

# Configure CORS for all origins (APEX compatibility)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Get Groq API key from environment variable
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    logger.warning("GROQ_API_KEY not set in environment variables")

# Initialize Groq client
client = Groq(api_key=GROQ_API_KEY) if GROQ_API_KEY else None


class Question(BaseModel):
    question: str = Field(..., min_length=1, max_length=5000, description="The question to ask the AI")


class Answer(BaseModel):
    answer: str


class ErrorResponse(BaseModel):
    error: str
    detail: str


@app.get("/")
async def root() -> Dict[str, str]:
    """Root endpoint to check API status"""
    return {
        "status": "online",
        "service": "AI Q&A API",
        "version": "1.0.0",
        "endpoints": {
            "ask": "/ask"
        }
    }


@app.get("/health")
async def health_check() -> Dict[str, str]:
    """Health check endpoint"""
    return {
        "status": "healthy",
        "groq_configured": bool(GROQ_API_KEY)
    }


@app.post(
    "/ask",
    response_model=Answer,
    responses={
        200: {"description": "Successful response"},
        400: {"model": ErrorResponse, "description": "Bad request"},
        500: {"model": ErrorResponse, "description": "Internal server error"}
    }
)
async def ask_ai(question: Question) -> Answer:
    """
    Ask a question and get an AI-powered answer.
    
    Args:
        question: The question to ask the AI
        
    Returns:
        Answer: The AI's response
    """
    try:
        if not client:
            logger.error("Groq client not initialized - missing API key")
            raise HTTPException(
                status_code=500,
                detail="AI service not configured properly. Missing API key."
            )
        
        logger.info(f"Processing question: {question.question[:100]}...")
        
        # Call Groq API
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "user", "content": question.question}
            ],
            temperature=0.7,
            max_tokens=2048
        )
        
        # Extract answer
        answer_text = response.choices[0].message.content.strip()
        
        logger.info("Successfully generated response")
        return Answer(answer=answer_text)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing request: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process request: {str(e)}"
        )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception) -> Dict[str, Any]:
    """Global exception handler"""
    logger.error(f"Unhandled exception: {str(exc)}")
    return {
        "error": "Internal server error",
        "detail": str(exc)
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=int(os.getenv("PORT", 10000)),
        reload=False
    )