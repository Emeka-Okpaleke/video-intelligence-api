"""
Video processing endpoints.

Handles triggering and monitoring video processing jobs.
"""

from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from datetime import datetime
from pathlib import Path

from app.models.database import get_db
from app.models.detection import Video, FrameDetection
from app.core.video_processor import VideoProcessor
from app.core.detector import PeopleDetector
from app.config import UPLOAD_DIR, PROCESSED_DIR

router = APIRouter(
    prefix="/videos",
    tags=["processing"]
)

# Shared detector instance
detector = PeopleDetector(confidence_threshold=0.5)
processor = VideoProcessor(detector=detector)


def process_video_task(video_id: str, db_session_factory):
    """
    Background task to process a video.
    
    This runs in a separate thread to avoid blocking the API.
    """
    db = db_session_factory()
    
    try:
        # Update status to processing
        video = db.query(Video).filter(Video.video_id == video_id).first()
        if not video:
            return
        
        video.status = "processing"
        db.commit()
        
        # Run processing
        result = processor.process_video(video_id)
        
        if result.status == "failed":
            video.status = "failed"
            video.error_message = result.error_message
            db.commit()
            return
        
        # Update video record with results
        video.processed_filename = result.processed_filename
        video.duration_seconds = result.duration_seconds
        video.fps = result.fps
        video.width = result.width
        video.height = result.height
        video.frame_count = result.total_frames
        video.total_detections = result.total_detections
        video.max_people_in_frame = result.max_people_in_frame
        video.avg_people_per_frame = result.avg_people_per_frame
        video.processing_time_seconds = result.processing_time_seconds
        video.status = "completed"
        video.processed_at = datetime.utcnow()
        
        # Store frame-level detections
        for frame_result in result.frame_results:
            frame_detection = FrameDetection(
                video_id=video.id,
                frame_number=frame_result.frame_number,
                timestamp_seconds=frame_result.timestamp_seconds,
                people_count=frame_result.people_count,
                detections_json=[d.to_dict() for d in frame_result.detections]
            )
            db.add(frame_detection)
        
        db.commit()
        
    except Exception as e:
        video = db.query(Video).filter(Video.video_id == video_id).first()
        if video:
            video.status = "failed"
            video.error_message = str(e)
            db.commit()
    finally:
        db.close()


@router.post(
    "/{video_id}/process",
    summary="Start processing a video"
)
async def start_processing(
    video_id: str,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Trigger video processing in the background.
    
    The video will be processed asynchronously. Use the status endpoint
    to check progress.
    """
    # Check if video exists in database
    video = db.query(Video).filter(Video.video_id == video_id).first()
    
    if not video:
        # Check if file exists but not in DB
        video_files = list(UPLOAD_DIR.glob(f"{video_id}*"))
        if not video_files:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Video '{video_id}' not found"
            )
        
        # Create database record
        video_path = video_files[0]
        video = Video(
            video_id=video_id,
            original_filename=video_path.name,
            stored_filename=video_path.name,
            file_size_bytes=video_path.stat().st_size,
            status="pending"
        )
        db.add(video)
        db.commit()
    
    if video.status == "processing":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Video is already being processed"
        )
    
    if video.status == "completed":
        return {
            "message": "Video has already been processed",
            "video_id": video_id,
            "status": "completed"
        }
    
    # Import here to avoid circular imports
    from app.models.database import SessionLocal
    
    # Start background processing
    background_tasks.add_task(process_video_task, video_id, SessionLocal)
    
    return {
        "message": "Processing started",
        "video_id": video_id,
        "status": "processing"
    }


@router.get(
    "/{video_id}/download",
    summary="Download processed video"
)
async def download_processed_video(video_id: str, db: Session = Depends(get_db)):
    """
    Download the processed video with bounding boxes.
    """
    video = db.query(Video).filter(Video.video_id == video_id).first()
    
    if not video:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Video '{video_id}' not found"
        )
    
    if video.status != "completed":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Video processing not completed. Status: {video.status}"
        )
    
    processed_path = PROCESSED_DIR / f"{video_id}_processed.mp4"
    
    if not processed_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Processed video file not found"
        )
    
    return FileResponse(
        path=str(processed_path),
        media_type="video/mp4",
        filename=f"{video_id}_processed.mp4"
    )


@router.get(
    "/{video_id}/info",
    summary="Get video information"
)
async def get_video_info(video_id: str, db: Session = Depends(get_db)):
    """
    Get detailed information about a video.
    """
    video = db.query(Video).filter(Video.video_id == video_id).first()
    
    if not video:
        # Check file system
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
            "in_database": False,
            "message": "Video uploaded but not yet processed. Call POST /videos/{video_id}/process to start."
        }
    
    return {
        **video.to_dict(),
        "in_database": True
    }
