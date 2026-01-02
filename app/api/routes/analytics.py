"""
Analytics endpoints for video detection results.

Provides endpoints for:
- Video statistics
- Detection timelines
- Aggregated analytics
"""

from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional

from app.models.database import get_db
from app.models.detection import Video, FrameDetection
from app.config import PROCESSED_DIR

router = APIRouter(
    prefix="/analytics",
    tags=["analytics"]
)


@router.get(
    "/videos",
    summary="List all processed videos with stats"
)
def list_videos(
    skip: int = 0,
    limit: int = 20,
    status_filter: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    Get a list of all videos with their processing statistics.
    
    - **skip**: Number of records to skip (pagination)
    - **limit**: Maximum records to return
    - **status_filter**: Filter by status (pending, processing, completed, failed)
    """
    query = db.query(Video)
    
    if status_filter:
        query = query.filter(Video.status == status_filter)
    
    total = query.count()
    videos = query.order_by(Video.created_at.desc()).offset(skip).limit(limit).all()
    
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "videos": [v.to_dict() for v in videos]
    }


@router.get(
    "/videos/{video_id}",
    summary="Get detailed analytics for a video"
)
def get_video_analytics(
    video_id: str,
    db: Session = Depends(get_db)
):
    """
    Get comprehensive analytics for a specific video.
    
    Returns:
    - Video metadata
    - Processing statistics
    - Detection summary
    """
    video = db.query(Video).filter(Video.video_id == video_id).first()
    
    if not video:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Video '{video_id}' not found"
        )
    
    # Get frame detection summary
    frame_stats = db.query(
        func.min(FrameDetection.people_count).label("min_people"),
        func.max(FrameDetection.people_count).label("max_people"),
        func.avg(FrameDetection.people_count).label("avg_people"),
        func.count(FrameDetection.id).label("frame_count")
    ).filter(FrameDetection.video_id == video.id).first()
    
    # Check if processed video exists
    processed_path = PROCESSED_DIR / f"{video_id}_processed.mp4"
    has_processed_video = processed_path.exists()
    
    return {
        "video": video.to_dict(),
        "analytics": {
            "min_people_in_frame": frame_stats.min_people or 0,
            "max_people_in_frame": frame_stats.max_people or 0,
            "avg_people_per_frame": round(frame_stats.avg_people or 0, 2),
            "frames_analyzed": frame_stats.frame_count or 0
        },
        "files": {
            "has_processed_video": has_processed_video,
            "processed_video_path": f"/videos/{video_id}/download" if has_processed_video else None
        }
    }


@router.get(
    "/videos/{video_id}/timeline",
    summary="Get detection timeline for a video"
)
def get_video_timeline(
    video_id: str,
    sample_rate: int = 1,
    db: Session = Depends(get_db)
):
    """
    Get frame-by-frame detection data for timeline visualization.
    
    - **sample_rate**: Return every Nth frame (1 = all frames)
    
    Returns time-series data of people counts.
    """
    video = db.query(Video).filter(Video.video_id == video_id).first()
    
    if not video:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Video '{video_id}' not found"
        )
    
    # Get frame detections
    query = db.query(FrameDetection).filter(FrameDetection.video_id == video.id)
    
    if sample_rate > 1:
        query = query.filter(FrameDetection.frame_number % sample_rate == 0)
    
    frames = query.order_by(FrameDetection.frame_number).all()
    
    timeline = [
        {
            "frame": f.frame_number,
            "time": round(f.timestamp_seconds, 2),
            "count": f.people_count
        }
        for f in frames
    ]
    
    return {
        "video_id": video_id,
        "total_frames": video.frame_count or 0,
        "sample_rate": sample_rate,
        "data_points": len(timeline),
        "timeline": timeline
    }


@router.get(
    "/summary",
    summary="Get overall system analytics"
)
def get_system_summary(db: Session = Depends(get_db)):
    """
    Get aggregated statistics across all videos.
    """
    # Count by status
    status_counts = db.query(
        Video.status,
        func.count(Video.id).label("count")
    ).group_by(Video.status).all()
    
    status_dict = {s.status: s.count for s in status_counts}
    
    # Total statistics
    totals = db.query(
        func.count(Video.id).label("total_videos"),
        func.sum(Video.total_detections).label("total_detections"),
        func.sum(Video.duration_seconds).label("total_duration"),
        func.avg(Video.processing_time_seconds).label("avg_processing_time")
    ).first()
    
    return {
        "total_videos": totals.total_videos or 0,
        "by_status": {
            "pending": status_dict.get("pending", 0),
            "processing": status_dict.get("processing", 0),
            "completed": status_dict.get("completed", 0),
            "failed": status_dict.get("failed", 0)
        },
        "total_detections": totals.total_detections or 0,
        "total_video_duration_seconds": round(totals.total_duration or 0, 2),
        "avg_processing_time_seconds": round(totals.avg_processing_time or 0, 2)
    }


@router.get(
    "/videos/{video_id}/detections",
    summary="Get all detections for a video"
)
def get_video_detections(
    video_id: str,
    frame_start: Optional[int] = None,
    frame_end: Optional[int] = None,
    min_confidence: float = 0.0,
    db: Session = Depends(get_db)
):
    """
    Get detailed detection data for a video.
    
    - **frame_start**: Start frame (inclusive)
    - **frame_end**: End frame (inclusive)
    - **min_confidence**: Minimum confidence threshold
    """
    video = db.query(Video).filter(Video.video_id == video_id).first()
    
    if not video:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Video '{video_id}' not found"
        )
    
    query = db.query(FrameDetection).filter(FrameDetection.video_id == video.id)
    
    if frame_start is not None:
        query = query.filter(FrameDetection.frame_number >= frame_start)
    if frame_end is not None:
        query = query.filter(FrameDetection.frame_number <= frame_end)
    
    frames = query.order_by(FrameDetection.frame_number).all()
    
    # Filter detections by confidence if needed
    result = []
    for frame in frames:
        detections = frame.detections_json or []
        if min_confidence > 0:
            detections = [d for d in detections if d.get("confidence", 0) >= min_confidence]
        
        if detections or min_confidence == 0:
            result.append({
                "frame_number": frame.frame_number,
                "timestamp_seconds": frame.timestamp_seconds,
                "people_count": len(detections),
                "detections": detections
            })
    
    return {
        "video_id": video_id,
        "frame_range": {
            "start": frame_start,
            "end": frame_end
        },
        "min_confidence": min_confidence,
        "total_frames": len(result),
        "frames": result
    }
