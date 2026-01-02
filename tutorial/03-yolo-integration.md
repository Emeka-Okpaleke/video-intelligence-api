# Phase 4: YOLO Integration

## 🧠 What is YOLO?

**YOLO** stands for **"You Only Look Once"** — it's a real-time object detection algorithm that revolutionized computer vision.

### The Key Insight

Before YOLO, object detection was slow because it:
1. Scanned the image with a sliding window
2. Classified each region separately
3. Combined overlapping detections

YOLO does it differently:
1. Looks at the **entire image once**
2. Predicts all bounding boxes and classes simultaneously
3. Extremely fast — can run in real-time on video

```
┌─────────────────────────────────────────────────────────────────┐
│                    HOW YOLO WORKS                                │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  INPUT IMAGE                    YOLO NEURAL NETWORK              │
│  ───────────                    ─────────────────                │
│                                                                  │
│  ┌───────────────┐              ┌─────────────────────────┐     │
│  │               │              │                         │     │
│  │   [Photo of   │   ──────▶    │   Convolutional Layers  │     │
│  │    people]    │              │   Feature Extraction    │     │
│  │               │              │   Grid Prediction       │     │
│  └───────────────┘              └───────────┬─────────────┘     │
│                                             │                    │
│                                             ▼                    │
│                                                                  │
│  OUTPUT: Bounding Boxes + Classes + Confidence                   │
│  ──────────────────────────────────────────────                  │
│                                                                  │
│  ┌───────────────┐     Detection Results:                       │
│  │ ┌─────┐       │     ┌────────────────────────────────┐       │
│  │ │ 👤  │  👤   │     │ Box 1: person, 0.95 confidence │       │
│  │ └─────┘       │     │ Box 2: person, 0.87 confidence │       │
│  │        ┌────┐ │     │ x, y, width, height for each   │       │
│  │        │ 👤 │ │     └────────────────────────────────┘       │
│  │        └────┘ │                                               │
│  └───────────────┘                                               │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### YOLO Versions

| Version | Year | Key Feature |
|---------|------|-------------|
| YOLOv1 | 2016 | Original real-time detection |
| YOLOv3 | 2018 | Multi-scale detection |
| YOLOv5 | 2020 | PyTorch, easy to use |
| YOLOv8 | 2023 | State-of-the-art, Ultralytics |

**We'll use YOLOv8** — it's the latest, most accurate, and easiest to use.

---

## 🧠 Understanding Detection Results

When YOLO processes an image, it returns:

| Field | Description | Example |
|-------|-------------|---------|
| **Bounding Box** | Rectangle coordinates (x, y, width, height) | [100, 50, 200, 400] |
| **Class** | What object was detected | "person" |
| **Confidence** | How sure YOLO is (0.0 to 1.0) | 0.95 |
| **Class ID** | Numeric ID for the class | 0 (person) |

### COCO Dataset Classes

YOLOv8 is pre-trained on the COCO dataset with 80 classes:

```
0: person      1: bicycle     2: car         3: motorcycle
4: airplane    5: bus         6: train       7: truck
8: boat        9: traffic light ...
```

**For our project, we only care about class 0: "person"**

---

## 🛠️ Step 1: Verify Installation

The `ultralytics` package should already be installed from Phase 2. Let's verify:

```bash
# Activate your virtual environment first
venv\Scripts\activate

# Check if ultralytics is installed
pip show ultralytics
```

If not installed:
```bash
pip install ultralytics
```

---

## 🛠️ Step 2: Create the Detector Module

Create `app/core/__init__.py`:

```python
# Core modules package
```

Create `app/core/detector.py`:

```python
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
        model_name: str = "yolov8s.pt",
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
```

---

## 🧠 Understanding the Code

### Why Use a Class?

We wrap YOLO in a `PeopleDetector` class because:

1. **Encapsulation** — Hides YOLO complexity from the rest of our code
2. **Configuration** — Easy to change model or threshold
3. **Filtering** — Automatically filters for people only
4. **Reusability** — Same detector works for images and video frames

### Lazy Loading Pattern

```python
@property
def model(self) -> YOLO:
    if self._model is None:
        self._model = YOLO(self.model_name)
    return self._model
```

This pattern means:
- Model isn't loaded until first detection
- FastAPI starts quickly
- Memory isn't used until needed

### The Detection Dataclass

```python
@dataclass
class Detection:
    bbox: List[float]       # [x1, y1, x2, y2]
    confidence: float
    class_id: int
    class_name: str
```

Using a dataclass instead of a dict gives us:
- Type hints (IDE autocomplete!)
- Clear documentation
- Easy conversion to JSON

---

## 🛠️ Step 3: Test the Detector

Let's create a simple test script to verify everything works.

Create `test_detector.py` in the project root:

```python
"""
Quick test script for the people detector.

Run this to verify YOLO is working correctly.
Usage: python test_detector.py
"""

from app.core.detector import PeopleDetector
import urllib.request
from pathlib import Path


def download_test_image():
    """Download a sample image with people for testing."""
    test_dir = Path("test_images")
    test_dir.mkdir(exist_ok=True)
    
    image_path = test_dir / "test_people.jpg"
    
    if not image_path.exists():
        print("Downloading test image...")
        # Using a public domain image
        url = "https://upload.wikimedia.org/wikipedia/commons/thumb/1/18/Crowd_at_Polish_consance.jpg/640px-Crowd_at_Polish_consance.jpg"
        urllib.request.urlretrieve(url, image_path)
        print(f"Saved to: {image_path}")
    
    return str(image_path)


def main():
    print("=" * 50)
    print("YOLO People Detector Test")
    print("=" * 50)
    
    # Initialize detector
    print("\n1. Initializing detector...")
    detector = PeopleDetector(
        model_name="yolov8n.pt",  # Using nano model for speed
        confidence_threshold=0.5
    )
    
    # Get test image
    print("\n2. Getting test image...")
    image_path = download_test_image()
    
    # Run detection
    print("\n3. Running detection...")
    detections = detector.detect(image_path)
    
    # Display results
    print("\n4. Results:")
    print("-" * 50)
    print(f"   People detected: {len(detections)}")
    
    for i, det in enumerate(detections, 1):
        print(f"\n   Person {i}:")
        print(f"      Confidence: {det.confidence:.2%}")
        print(f"      Bounding box: {[round(x, 1) for x in det.bbox]}")
    
    # Model info
    print("\n5. Model info:")
    info = detector.get_model_info()
    for key, value in info.items():
        print(f"   {key}: {value}")
    
    print("\n" + "=" * 50)
    print("Test completed successfully!")
    print("=" * 50)


if __name__ == "__main__":
    main()
```

### Run the Test

```bash
python test_detector.py
```

Expected output:
```
==================================================
YOLO People Detector Test
==================================================

1. Initializing detector...

2. Getting test image...
Downloading test image...
Saved to: test_images\test_people.jpg

3. Running detection...
Loading YOLO model: yolov8n.pt
Model loaded successfully!

4. Results:
--------------------------------------------------
   People detected: 12

   Person 1:
      Confidence: 92.45%
      Bounding box: [234.5, 120.3, 298.7, 340.1]
   ...

5. Model info:
   model_name: yolov8n.pt
   confidence_threshold: 0.5
   class_filter: person
   class_id: 0

==================================================
Test completed successfully!
==================================================
```

---

## 🛠️ Step 4: Add Detection Endpoint

Now let's add an endpoint to test detection via the API.

Update `app/api/routes/upload.py` to add a detection test endpoint:

```python
# Add this import at the top
from app.core.detector import PeopleDetector

# Add this at module level (after router creation)
detector = PeopleDetector(confidence_threshold=0.5)


# Add this new endpoint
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
    import cv2
    
    # Find the video file
    video_files = list(UPLOAD_DIR.glob(f"{video_id}.*"))
    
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
```

---

## 🧠 Pause & Think: Model Selection

YOLO comes in different sizes. Here's when to use each:

| Model | Speed | Accuracy | Use Case |
|-------|-------|----------|----------|
| **yolov8n** | ⚡⚡⚡⚡⚡ | ⭐⭐ | Real-time on CPU, edge devices |
| **yolov8s** | ⚡⚡⚡⚡ | ⭐⭐⭐ | Good balance, our choice |
| **yolov8m** | ⚡⚡⚡ | ⭐⭐⭐⭐ | Better accuracy, still reasonable |
| **yolov8l** | ⚡⚡ | ⭐⭐⭐⭐⭐ | High accuracy needed |
| **yolov8x** | ⚡ | ⭐⭐⭐⭐⭐ | Maximum accuracy, GPU recommended |

**For this project**, we use `yolov8n` (nano) because:
- Works well on CPU (no GPU required)
- Fast enough for video processing
- Good enough accuracy for people detection

---

## 🛠️ Step 5: Configuration Update

Update `app/config.py` to add YOLO settings:

```python
# Add these lines to config.py

# YOLO settings
YOLO_MODEL = "yolov8n.pt"  # Options: yolov8n, yolov8s, yolov8m, yolov8l, yolov8x
CONFIDENCE_THRESHOLD = 0.5  # Minimum confidence for detections (0.0-1.0)
PERSON_CLASS_ID = 0  # COCO class ID for 'person'
```

---

## ✅ Phase 4 Checklist

Before moving to Phase 5, confirm you can:

- [ ] Run `test_detector.py` and see detection results
- [ ] Explain what a bounding box represents
- [ ] Describe what confidence score means
- [ ] Upload a video and run `/videos/{id}/detect-sample`
- [ ] Explain why we filter for class_id == 0

---

## 🧪 Exercises

### Exercise 1: Adjust Confidence Threshold

Modify the detector to use a 0.7 confidence threshold. What happens to the number of detections?

### Exercise 2: Add Detection Count to Status

Modify the `/videos/{video_id}/status` endpoint to include a `sample_detection_count` field.

### Exercise 3: Try Different Models

Change the model from `yolov8n.pt` to `yolov8s.pt`. Compare:
- Model download size
- Detection speed
- Number of detections on the same image

<details>
<summary>💡 Exercise Solutions</summary>

**Exercise 1:**
```python
detector = PeopleDetector(confidence_threshold=0.7)
# Higher threshold = fewer detections (only high-confidence ones)
```

**Exercise 2:**
```python
@router.get("/{video_id}/status")
async def get_video_status(video_id: str):
    # ... existing code ...
    
    # Add sample detection
    import cv2
    cap = cv2.VideoCapture(str(video_path))
    ret, frame = cap.read()
    cap.release()
    
    detection_count = 0
    if ret:
        detections = detector.detect_frame(frame)
        detection_count = len(detections)
    
    return {
        "video_id": video_id,
        "filename": video_path.name,
        "size_bytes": video_path.stat().st_size,
        "status": "pending",
        "sample_detection_count": detection_count
    }
```

**Exercise 3:**
```python
# In config.py or detector initialization
YOLO_MODEL = "yolov8s.pt"  # ~22MB vs ~6MB for nano

# yolov8s is about 3x larger but more accurate
# Speed difference depends on your hardware
```

</details>

---

## 📝 Review Questions

1. What does YOLO stand for and why is it significant?
2. What information is included in a detection result?
3. Why do we use lazy loading for the YOLO model?
4. What is the COCO class ID for "person"?
5. How does confidence threshold affect detection results?

<details>
<summary>💡 Answers</summary>

1. **"You Only Look Once"** — It processes the entire image in one pass, making it much faster than older detection methods that scanned images piece by piece.

2. **Detection result includes:** Bounding box coordinates (x1, y1, x2, y2), confidence score (0.0-1.0), class ID (integer), and class name (string).

3. **Lazy loading** delays model loading until first use, which speeds up API startup and saves memory if the detector isn't used immediately.

4. **Class ID 0** is "person" in the COCO dataset.

5. **Higher threshold** = fewer detections (only high-confidence ones kept). **Lower threshold** = more detections (including uncertain ones, potentially more false positives).

</details>

---

## 🎯 Next Steps

In **Phase 5**, we'll process entire videos:
- Extract all frames from uploaded videos
- Run YOLO detection on each frame
- Draw bounding boxes around detected people
- Track detection results over time

**Type "continue" when you're ready for Phase 5!**
