"""
SQLAlchemy models for video and detection data.

These models define the database schema for storing:
- Video metadata
- Detection results
- Frame-level statistics
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
from datetime import datetime

from app.models.database import Base


class Video(Base):
    """
    Represents an uploaded video and its processing status.
    """
    __tablename__ = "videos"
    
    id = Column(Integer, primary_key=True, index=True)
    video_id = Column(String(50), unique=True, index=True, nullable=False)
    original_filename = Column(String(255), nullable=False)
    stored_filename = Column(String(255), nullable=False)
    processed_filename = Column(String(255), nullable=True)
    
    # Video metadata
    file_size_bytes = Column(Integer, nullable=False)
    duration_seconds = Column(Float, nullable=True)
    fps = Column(Float, nullable=True)
    width = Column(Integer, nullable=True)
    height = Column(Integer, nullable=True)
    frame_count = Column(Integer, nullable=True)
    
    # Processing status
    status = Column(String(20), default="pending", nullable=False)
    error_message = Column(Text, nullable=True)
    
    # Statistics
    total_detections = Column(Integer, default=0)
    max_people_in_frame = Column(Integer, default=0)
    avg_people_per_frame = Column(Float, default=0.0)
    processing_time_seconds = Column(Float, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    processed_at = Column(DateTime, nullable=True)
    
    # Relationships
    frame_detections = relationship("FrameDetection", back_populates="video", cascade="all, delete-orphan")
    
    def to_dict(self):
        return {
            "video_id": self.video_id,
            "original_filename": self.original_filename,
            "status": self.status,
            "duration_seconds": self.duration_seconds,
            "fps": self.fps,
            "width": self.width,
            "height": self.height,
            "frame_count": self.frame_count,
            "total_detections": self.total_detections,
            "max_people_in_frame": self.max_people_in_frame,
            "avg_people_per_frame": self.avg_people_per_frame,
            "processing_time_seconds": self.processing_time_seconds,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "processed_at": self.processed_at.isoformat() if self.processed_at else None
        }


class FrameDetection(Base):
    """
    Stores detection results for each processed frame.
    """
    __tablename__ = "frame_detections"
    
    id = Column(Integer, primary_key=True, index=True)
    video_id = Column(Integer, ForeignKey("videos.id"), nullable=False)
    
    frame_number = Column(Integer, nullable=False)
    timestamp_seconds = Column(Float, nullable=False)
    people_count = Column(Integer, default=0)
    
    # Store bounding boxes as JSON
    detections_json = Column(JSON, nullable=True)
    
    # Relationship
    video = relationship("Video", back_populates="frame_detections")
    
    def to_dict(self):
        return {
            "frame_number": self.frame_number,
            "timestamp_seconds": self.timestamp_seconds,
            "people_count": self.people_count,
            "detections": self.detections_json or []
        }


class Detection(Base):
    """
    Individual detection record (optional detailed storage).
    """
    __tablename__ = "detections"
    
    id = Column(Integer, primary_key=True, index=True)
    video_id = Column(String(50), index=True, nullable=False)
    frame_number = Column(Integer, nullable=False)
    timestamp_seconds = Column(Float, nullable=False)
    
    # Bounding box
    bbox_x1 = Column(Float, nullable=False)
    bbox_y1 = Column(Float, nullable=False)
    bbox_x2 = Column(Float, nullable=False)
    bbox_y2 = Column(Float, nullable=False)
    
    # Detection metadata
    confidence = Column(Float, nullable=False)
    class_id = Column(Integer, default=0)
    class_name = Column(String(50), default="person")
    
    created_at = Column(DateTime, default=datetime.utcnow)
