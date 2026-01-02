"""
YOLO-based object detector for people detection.

This module provides a clean interface to the YOLO model,
specifically configured for detecting people in images and video frames.
"""

from pathlib import Path
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from ultralytics import YOLO


@dataclass
class Detection:
    """
    Represents a single detection result.
    
    Using a dataclass provides:
    - Clear structure for detection data
    - Automatic __init__, __repr__, __eq__
    - Type hints for better IDE support
    """
    bbox: List[float]       # [x1, y1, x2, y2] - top-left and bottom-right corners
    confidence: float       # Detection confidence (0.0 to 1.0)
    class_id: int          # Class ID (0 for person)
    class_name: str        # Human-readable class name
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert detection to dictionary for JSON serialization."""
        return {
            "bbox": self.bbox,
            "confidence": round(self.confidence, 4),
            "class_id": self.class_id,
            "class_name": self.class_name
        }


class PeopleDetector:
    """
    YOLO-based detector specifically for detecting people.
    
    This class wraps the Ultralytics YOLO model and provides
    a simplified interface for our video intelligence API.
    
    Attributes:
        model: The loaded YOLO model
        confidence_threshold: Minimum confidence to consider a detection valid
        person_class_id: The COCO class ID for 'person' (0)
    """
    
    # COCO dataset class ID for 'person'
    PERSON_CLASS_ID = 0
    
    def __init__(
        self, 
        model_name: str = "yolov8n.pt",
        confidence_threshold: float = 0.5
    ):
        """
        Initialize the people detector.
        
        Args:
            model_name: YOLO model to use. Options:
                - yolov8n.pt: Nano (fastest, least accurate)
                - yolov8s.pt: Small (good balance)
                - yolov8m.pt: Medium
                - yolov8l.pt: Large
                - yolov8x.pt: Extra Large (slowest, most accurate)
            confidence_threshold: Minimum confidence score (0.0-1.0)
        
        Note:
            The model will be downloaded automatically on first use.
            Models are cached in ~/.cache/ultralytics/
        """
        self.confidence_threshold = confidence_threshold
        self.model_name = model_name
        self._model: Optional[YOLO] = None
    
    @property
    def model(self) -> YOLO:
        """
        Lazy load the YOLO model.
        
        This delays model loading until first use, which:
        - Speeds up application startup
        - Reduces memory if detector isn't used
        - Allows for easier testing
        """
        if self._model is None:
            print(f"Loading YOLO model: {self.model_name}")
            self._model = YOLO(self.model_name)
            print("Model loaded successfully!")
        return self._model
    
    def detect(self, image_path: str) -> List[Detection]:
        """
        Detect people in an image file.
        
        Args:
            image_path: Path to the image file
            
        Returns:
            List of Detection objects for people found in the image
        """
        return self._run_detection(image_path)
    
    def detect_frame(self, frame) -> List[Detection]:
        """
        Detect people in a video frame (numpy array).
        
        Args:
            frame: NumPy array of the image (BGR format from OpenCV)
            
        Returns:
            List of Detection objects for people found in the frame
        """
        return self._run_detection(frame)
    
    def _run_detection(self, source) -> List[Detection]:
        """
        Internal method to run detection on any source.
        
        Args:
            source: Image path (str) or frame (numpy array)
            
        Returns:
            List of Detection objects (people only)
        """
        # Run YOLO inference
        # verbose=False suppresses the progress output
        results = self.model(
            source, 
            conf=self.confidence_threshold,
            verbose=False
        )
        
        detections = []
        
        # Process results (there's one result per image)
        for result in results:
            boxes = result.boxes
            
            if boxes is None:
                continue
            
            # Iterate through each detection
            for i in range(len(boxes)):
                class_id = int(boxes.cls[i])
                
                # Filter: only keep 'person' detections
                if class_id != self.PERSON_CLASS_ID:
                    continue
                
                # Extract bounding box coordinates
                # xyxy format: [x1, y1, x2, y2]
                bbox = boxes.xyxy[i].tolist()
                confidence = float(boxes.conf[i])
                
                detection = Detection(
                    bbox=bbox,
                    confidence=confidence,
                    class_id=class_id,
                    class_name="person"
                )
                detections.append(detection)
        
        return detections
    
    def get_model_info(self) -> Dict[str, Any]:
        """
        Get information about the loaded model.
        
        Returns:
            Dictionary with model details
        """
        return {
            "model_name": self.model_name,
            "confidence_threshold": self.confidence_threshold,
            "class_filter": "person",
            "class_id": self.PERSON_CLASS_ID
        }
