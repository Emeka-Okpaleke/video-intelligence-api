"""
Pydantic schemas for video-related data.

Schemas define the shape of request/response data and provide:
- Automatic validation
- Clear documentation
- Type safety
"""

from pydantic import Field, BaseModel
from typing import Optional, List
from datetime import datetime
from enum import Enum


class VideoStatus(str, Enum):
    """Possible states of a video in the processing pipeline."""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class VideoUploadResponse(BaseModel):
    """Response returned after a successful video upload."""
    
    video_id: str = Field(..., description="Unique identifier for the video")
    filename: str = Field(..., description="Original filename")
    size_bytes: int = Field(..., description="File size in bytes")
    content_type: str = Field(default="video/mp4", description="MIME type of the file")
    status: VideoStatus = Field(default=VideoStatus.PENDING, description="Processing status")
    upload_time: datetime = Field(default_factory=datetime.utcnow, description="When the video was uploaded")
    message: str = Field(default="Video uploaded successfully", description="Human-readable status message")

    class Config:
    # This generates example values in the documentation
        json_schema_extra = {
            "example": {
                "video_id": "vid_abc123",
                "filename": "office_footage.mp4",
                "size_bytes": 15728640,
                "upload_time": "2024-01-15T10:30:00",
                "status": "pending"
            }
        }


class VideoInfo(BaseModel):
    """Complete information about a video."""
    
    video_id: str
    filename: str
    size_bytes: int
    duration_seconds: Optional[float] = None
    frame_count: Optional[int] = None
    fps: Optional[float] = None
    width: Optional[int] = None
    height: Optional[int] = None
    status: VideoStatus
    total_detections: Optional[int] = None
    max_people_in_frame: Optional[int] = None
    avg_people_per_frame: Optional[float] = None
    created_at: datetime
    processed_at: Optional[datetime] = None


class ProcessingResponse(BaseModel):
    """Response when starting video processing."""
    message: str
    video_id: str
    status: str


class AnalyticsResponse(BaseModel):
    """Analytics data for a video."""
    video_id: str
    total_frames: int
    total_detections: int
    max_people_in_frame: int
    avg_people_per_frame: float
    duration_seconds: float
    processing_time_seconds: Optional[float] = None


class TimelinePoint(BaseModel):
    """Single point in detection timeline."""
    frame: int
    time: float
    count: int


class DetectionResult(BaseModel):
    """Single detection bounding box."""
    bbox: List[float]
    confidence: float
    class_id: int = 0
    class_name: str = "person"

class ErrorResponse(BaseModel):
    details: str = Field(..., description="Error description")
    error_code : Optional[str] = Field(None, description="Machine-readable error code")
