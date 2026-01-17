from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional

app = FastAPI(
    title="CommentCraft API",
    description="AI-powered tool to generate contextual comments from images and descriptions",
    version="1.0.0"
)


class CommentRequest(BaseModel):
    """Request model for generating comments"""
    text: str
    context: Optional[str] = None


class CommentResponse(BaseModel):
    """Response model for generated comments"""
    comment: str
    status: str


@app.get("/")
async def root():
    """Root endpoint - API health check"""
    return {
        "message": "Welcome to CommentCraft API",
        "status": "active",
        "version": "1.0.0"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}


@app.post("/generate-comment", response_model=CommentResponse)
async def generate_comment(request: CommentRequest):
    """
    Generate a contextual comment based on input text and optional context
    
    Args:
        request: CommentRequest with text and optional context
        
    Returns:
        CommentResponse with generated comment and status
    """
    # This is a basic implementation - in production, this would call an AI model
    comment = f"Generated comment for: {request.text}"
    if request.context:
        comment += f" (Context: {request.context})"
    
    return CommentResponse(
        comment=comment,
        status="success"
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
