"""
Text Detection Service

This service detects and extracts text from video frames using advanced OCR techniques.
It provides comprehensive text analysis including:
- Text detection and recognition
- Text region localization
- Font size and style analysis
- Text readability scoring
- Language detection
- Text density analysis

Used for understanding textual content in videos and ensuring text visibility
in edited segments.
"""

from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import uvicorn


class TextDetectionRequest(BaseModel):
    """Request model for text detection analysis"""
    video_path: str
    frame_indices: Optional[List[int]] = None
    detection_config: Dict[str, Any] = {}
    languages: List[str] = ["en"]


class TextRegion(BaseModel):
    """Model for detected text regions"""
    text: str
    confidence: float
    bbox: List[int]  # [x, y, width, height]
    font_size: Optional[float] = None
    language: Optional[str] = None


class TextDetectionResponse(BaseModel):
    """Response model for text detection results"""
    text_regions: List[TextRegion]
    total_text_count: int
    avg_confidence: float
    readability_score: float
    text_density: float
    processing_time: float


app = FastAPI(title="Text Detection Service")


@app.post("/detect", response_model=TextDetectionResponse)
async def detect_text(request: TextDetectionRequest):
    """Detect and extract text from video frames"""
    # Implementation placeholder
    pass


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "text-detection"}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8010)