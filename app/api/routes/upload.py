"""
Video upload endpoints.

This module handles all video upload operations including:
- File validation
- Unique ID generation
- Secure file storage
- YOLO detection testing
"""

import uuid
import shutil
import cv2
from pathlib import Path
from datetime import datetime
from fastapi import APIRouter, UploadFile, File, HTTPException, status

from app.config import UPLOAD_DIR, ALLOWED_EXTENSIONS, MAX_FILE_SIZE
from app.schemas.video import VideoUploadResponse, VideoStatus
from app.core.detector import PeopleDetector

# Create a router for upload-related endpoints
router = APIRouter(
    prefix="/videos",
    tags=["videos"]
)

# Initialize detector (lazy loaded)
detector = PeopleDetector(confidence_threshold=0.5)


def generate_video_id() -> str:
    """Generate a unique video identifier."""
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    unique_id = uuid.uuid4().hex[:8]
    return f"vid_{unique_id}_{timestamp}"


def validate_file_extension(filename: str) -> str:
    """Validate that the file has an allowed extension."""
    if not filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Filename is required"
        )
    
    extension = Path(filename).suffix.lower()
    
    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File type '{extension}' not allowed. Allowed types: {', '.join(ALLOWED_EXTENSIONS)}"
        )
    
    return extension


def validate_file_size(file: UploadFile) -> int:
    """Validate file size by reading the file."""
    file.file.seek(0, 2)
    size = file.file.tell()
    file.file.seek(0)
    
    if size > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File too large. Maximum size: {MAX_FILE_SIZE / (1024*1024):.0f} MB"
        )
    
    return size


def save_upload_file(file: UploadFile, destination: Path) -> None:
    """Save an uploaded file to disk."""
    with open(destination, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)


# =============================================================================
# Upload Endpoints
# =============================================================================

@router.post(
    "/upload",
    response_model=VideoUploadResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Upload a video for processing"
)
async def upload_video(
    file: UploadFile = File(..., description="Video file to upload (mp4, avi, mov, mkv, webm)")
):
    """
    Upload a video file for AI-powered analysis.
    
    **Supported formats:** MP4, AVI, MOV, MKV, WebM
    **Maximum file size:** 500 MB
    """
    extension = validate_file_extension(file.filename)
    file_size = validate_file_size(file)
    video_id = generate_video_id()
    
    safe_filename = f"{video_id}{extension}"
    file_path = UPLOAD_DIR / safe_filename
    
    try:
        save_upload_file(file, file_path)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to save file: {str(e)}"
        )
    finally:
        file.file.close()
    
    return VideoUploadResponse(
        video_id=video_id,
        filename=safe_filename,
        size_bytes=file_size,
        content_type=file.content_type or "video/mp4",
        status=VideoStatus.PENDING,
        upload_time=datetime.utcnow(),
        message="Video uploaded successfully. Processing will begin shortly."
    )


@router.get(
    "/{video_id}/status",
    summary="Get video processing status"
)
async def get_video_status(video_id: str):
    """Check the processing status of an uploaded video."""
    video_files = list(UPLOAD_DIR.glob(f"{video_id}*"))
    
    if not video_files:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Video '{video_id}' not found"
        )
    
    video_path = video_files[0]
    
    return {
        "video_id": video_id,
        "filename": video_path.name,
        "size_bytes": video_path.stat().st_size,
        "status": "pending",
        "message": "Video is waiting to be processed"
    }


@router.delete(
    "/{video_id}",
    summary="Delete a video"
)
async def delete_video(video_id: str):
    """Delete an uploaded video and its processed output."""
    video_files = list(UPLOAD_DIR.glob(f"{video_id}*"))
    
    if not video_files:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Video '{video_id}' not found"
        )
    
    for file_path in video_files:
        file_path.unlink()
    
    return {"message": f"Video '{video_id}' deleted successfully"}


# =============================================================================
# YOLO Detection Endpoints
# =============================================================================

@router.post(
    "/{video_id}/detect-sample",
    summary="Run detection on first frame (test)"
)
async def detect_sample(video_id: str):
    """
    Extract first frame from video and run people detection.
    
    This is a test endpoint to verify YOLO integration.
    Full video processing will be added in Phase 5.
    """
    video_files = list(UPLOAD_DIR.glob(f"{video_id}*"))
    
    if not video_files:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Video '{video_id}' not found"
        )
    
    video_path = video_files[0]
    
    # Open video and extract first frame
    cap = cv2.VideoCapture(str(video_path))
    
    if not cap.isOpened():
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to open video file"
        )
    
    ret, frame = cap.read()
    cap.release()
    
    if not ret:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to read video frame"
        )
    
    # Run detection
    detections = detector.detect_frame(frame)
    
    return {
        "video_id": video_id,
        "frame_analyzed": "first",
        "people_count": len(detections),
        "detections": [d.to_dict() for d in detections]
    }
