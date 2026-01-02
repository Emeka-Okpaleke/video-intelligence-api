"""
Video processing module for frame extraction, detection, and output generation.

This module handles:
- Extracting frames from uploaded videos
- Running YOLO detection on each frame
- Drawing bounding boxes on frames
- Generating processed output videos
"""

import cv2
import numpy as np
from pathlib import Path
from typing import List, Dict, Any, Optional, Generator, Tuple
from dataclasses import dataclass, field
from datetime import datetime

from app.core.detector import PeopleDetector, Detection
from app.config import UPLOAD_DIR, PROCESSED_DIR, TARGET_FPS


@dataclass
class FrameResult:
    """Detection results for a single frame."""
    frame_number: int
    timestamp_seconds: float
    detections: List[Detection]
    people_count: int


@dataclass
class VideoProcessingResult:
    """Complete results from processing a video."""
    video_id: str
    original_filename: str
    processed_filename: str
    total_frames: int
    processed_frames: int
    fps: float
    duration_seconds: float
    width: int
    height: int
    frame_results: List[FrameResult] = field(default_factory=list)
    total_detections: int = 0
    max_people_in_frame: int = 0
    avg_people_per_frame: float = 0.0
    processing_time_seconds: float = 0.0
    status: str = "completed"
    error_message: Optional[str] = None


class VideoProcessor:
    """
    Processes videos for people detection and annotation.
    
    This class orchestrates:
    1. Reading input video
    2. Extracting frames
    3. Running detection on each frame
    4. Drawing bounding boxes
    5. Writing annotated output video
    6. Collecting statistics
    """
    
    def __init__(
        self,
        detector: Optional[PeopleDetector] = None,
        skip_frames: int = 0,
        draw_boxes: bool = True,
        box_color: Tuple[int, int, int] = (0, 255, 0),  # Green in BGR
        box_thickness: int = 2,
        show_confidence: bool = True,
        show_count: bool = True
    ):
        """
        Initialize the video processor.
        
        Args:
            detector: PeopleDetector instance (creates one if not provided)
            skip_frames: Process every Nth frame (0 = process all)
            draw_boxes: Whether to draw bounding boxes on output
            box_color: BGR color for bounding boxes
            box_thickness: Line thickness for boxes
            show_confidence: Display confidence score on boxes
            show_count: Display people count on frame
        """
        self.detector = detector or PeopleDetector()
        self.skip_frames = skip_frames
        self.draw_boxes = draw_boxes
        self.box_color = box_color
        self.box_thickness = box_thickness
        self.show_confidence = show_confidence
        self.show_count = show_count
    
    def get_video_info(self, video_path: Path) -> Dict[str, Any]:
        """Get metadata about a video file."""
        cap = cv2.VideoCapture(str(video_path))
        
        if not cap.isOpened():
            raise ValueError(f"Cannot open video: {video_path}")
        
        info = {
            "width": int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
            "height": int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
            "fps": cap.get(cv2.CAP_PROP_FPS),
            "frame_count": int(cap.get(cv2.CAP_PROP_FRAME_COUNT)),
            "duration_seconds": 0.0
        }
        
        if info["fps"] > 0:
            info["duration_seconds"] = info["frame_count"] / info["fps"]
        
        cap.release()
        return info
    
    def draw_detections(
        self, 
        frame: np.ndarray, 
        detections: List[Detection],
        frame_number: int
    ) -> np.ndarray:
        """
        Draw bounding boxes and labels on a frame.
        
        Args:
            frame: The video frame (numpy array)
            detections: List of Detection objects
            frame_number: Current frame number
            
        Returns:
            Annotated frame
        """
        annotated = frame.copy()
        
        for det in detections:
            x1, y1, x2, y2 = [int(c) for c in det.bbox]
            
            # Draw bounding box
            cv2.rectangle(annotated, (x1, y1), (x2, y2), self.box_color, self.box_thickness)
            
            # Draw label with confidence
            if self.show_confidence:
                label = f"Person {det.confidence:.0%}"
                label_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
                
                # Background for label
                cv2.rectangle(
                    annotated,
                    (x1, y1 - label_size[1] - 10),
                    (x1 + label_size[0], y1),
                    self.box_color,
                    -1  # Filled
                )
                
                # Label text
                cv2.putText(
                    annotated,
                    label,
                    (x1, y1 - 5),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (0, 0, 0),  # Black text
                    1
                )
        
        # Draw people count overlay
        if self.show_count:
            count_text = f"People: {len(detections)}"
            cv2.putText(
                annotated,
                count_text,
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 0),
                2
            )
            
            # Frame number
            frame_text = f"Frame: {frame_number}"
            cv2.putText(
                annotated,
                frame_text,
                (10, 60),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (255, 255, 255),
                1
            )
        
        return annotated
    
    def process_video(self, video_id: str) -> VideoProcessingResult:
        """
        Process a video file: detect people and generate annotated output.
        
        Args:
            video_id: The video identifier (filename without extension in uploads)
            
        Returns:
            VideoProcessingResult with all statistics and frame results
        """
        start_time = datetime.now()
        
        # Find the video file
        video_files = list(UPLOAD_DIR.glob(f"{video_id}*"))
        if not video_files:
            return VideoProcessingResult(
                video_id=video_id,
                original_filename="",
                processed_filename="",
                total_frames=0,
                processed_frames=0,
                fps=0,
                duration_seconds=0,
                width=0,
                height=0,
                status="failed",
                error_message=f"Video '{video_id}' not found"
            )
        
        input_path = video_files[0]
        output_filename = f"{video_id}_processed.mp4"
        output_path = PROCESSED_DIR / output_filename
        
        # Get video info
        try:
            info = self.get_video_info(input_path)
        except Exception as e:
            return VideoProcessingResult(
                video_id=video_id,
                original_filename=input_path.name,
                processed_filename="",
                total_frames=0,
                processed_frames=0,
                fps=0,
                duration_seconds=0,
                width=0,
                height=0,
                status="failed",
                error_message=str(e)
            )
        
        # Open video for reading
        cap = cv2.VideoCapture(str(input_path))
        
        # Setup video writer
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(
            str(output_path),
            fourcc,
            info["fps"],
            (info["width"], info["height"])
        )
        
        frame_results = []
        frame_number = 0
        processed_count = 0
        total_detections = 0
        max_people = 0
        
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Calculate timestamp
                timestamp = frame_number / info["fps"] if info["fps"] > 0 else 0
                
                # Skip frames if configured
                should_process = (self.skip_frames == 0 or 
                                  frame_number % (self.skip_frames + 1) == 0)
                
                if should_process:
                    # Run detection
                    detections = self.detector.detect_frame(frame)
                    processed_count += 1
                    
                    # Record results
                    frame_result = FrameResult(
                        frame_number=frame_number,
                        timestamp_seconds=timestamp,
                        detections=detections,
                        people_count=len(detections)
                    )
                    frame_results.append(frame_result)
                    
                    # Update stats
                    total_detections += len(detections)
                    max_people = max(max_people, len(detections))
                    
                    # Draw annotations
                    if self.draw_boxes:
                        frame = self.draw_detections(frame, detections, frame_number)
                
                # Write frame to output
                out.write(frame)
                frame_number += 1
                
        finally:
            cap.release()
            out.release()
        
        # Calculate processing time
        processing_time = (datetime.now() - start_time).total_seconds()
        
        # Calculate average
        avg_people = total_detections / processed_count if processed_count > 0 else 0
        
        return VideoProcessingResult(
            video_id=video_id,
            original_filename=input_path.name,
            processed_filename=output_filename,
            total_frames=frame_number,
            processed_frames=processed_count,
            fps=info["fps"],
            duration_seconds=info["duration_seconds"],
            width=info["width"],
            height=info["height"],
            frame_results=frame_results,
            total_detections=total_detections,
            max_people_in_frame=max_people,
            avg_people_per_frame=avg_people,
            processing_time_seconds=processing_time,
            status="completed"
        )
