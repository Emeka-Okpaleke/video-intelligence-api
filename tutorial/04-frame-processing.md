# Phase 5: Frame Processing and Bounding Boxes

## 🧠 What You'll Learn

In this phase, we cover:
- Extracting frames from video files using OpenCV
- Running YOLO detection on each frame
- Drawing bounding boxes around detected people
- Collecting frame-by-frame statistics

---

## 🧠 Concept: Video as Frames

A video is just a sequence of images (frames) displayed rapidly:

```
┌─────────────────────────────────────────────────────────────────┐
│                     VIDEO = SEQUENCE OF FRAMES                   │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│   ┌───────┐  ┌───────┐  ┌───────┐  ┌───────┐  ┌───────┐        │
│   │Frame 1│  │Frame 2│  │Frame 3│  │Frame 4│  │Frame N│        │
│   │ t=0.0 │  │ t=0.03│  │ t=0.07│  │ t=0.10│  │  ...  │        │
│   └───────┘  └───────┘  └───────┘  └───────┘  └───────┘        │
│       │          │          │          │          │             │
│       ▼          ▼          ▼          ▼          ▼             │
│   ┌───────┐  ┌───────┐  ┌───────┐  ┌───────┐  ┌───────┐        │
│   │ YOLO  │  │ YOLO  │  │ YOLO  │  │ YOLO  │  │ YOLO  │        │
│   │Detect │  │Detect │  │Detect │  │Detect │  │Detect │        │
│   └───────┘  └───────┘  └───────┘  └───────┘  └───────┘        │
│       │          │          │          │          │             │
│       ▼          ▼          ▼          ▼          ▼             │
│   2 people   3 people   3 people   2 people   N people         │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### Key Video Properties

| Property | Description | Example |
|----------|-------------|---------|
| **FPS** | Frames per second | 30 fps |
| **Resolution** | Width × Height | 1920×1080 |
| **Duration** | Total length | 60 seconds |
| **Frame Count** | Total frames | 1800 (30×60) |
| **Codec** | Compression format | H.264, VP9 |

---

## 🛠️ Implementation: VideoProcessor Class

The `VideoProcessor` class in `app/core/video_processor.py` handles:

1. **Reading video** — Opens video file with OpenCV
2. **Frame extraction** — Reads frames one by one
3. **Detection** — Runs YOLO on each frame
4. **Annotation** — Draws bounding boxes
5. **Statistics** — Collects detection counts
6. **Output** — Writes annotated video

### Key Methods

```python
class VideoProcessor:
    def get_video_info(self, video_path) -> Dict:
        """Get video metadata (fps, resolution, duration)"""
        
    def draw_detections(self, frame, detections) -> np.ndarray:
        """Draw bounding boxes on a frame"""
        
    def process_video(self, video_id) -> VideoProcessingResult:
        """Process entire video and generate output"""
```

---

## 🧠 Understanding Bounding Boxes

A bounding box is defined by 4 coordinates:

```
┌─────────────────────────────────────┐
│                                     │
│    (x1, y1) ────────────────┐       │
│        │                    │       │
│        │    ┌─────────┐     │       │
│        │    │         │     │       │
│        │    │  PERSON │     │       │
│        │    │         │     │       │
│        │    └─────────┘     │       │
│        │                    │       │
│        └────────────────(x2, y2)    │
│                                     │
└─────────────────────────────────────┘

x1, y1 = Top-left corner
x2, y2 = Bottom-right corner
```

### Drawing with OpenCV

```python
import cv2

# Draw rectangle
cv2.rectangle(
    frame,           # Image to draw on
    (x1, y1),        # Top-left corner
    (x2, y2),        # Bottom-right corner
    (0, 255, 0),     # Color (BGR: Green)
    2                # Line thickness
)

# Add label
cv2.putText(
    frame,
    "Person 95%",
    (x1, y1 - 10),   # Position above box
    cv2.FONT_HERSHEY_SIMPLEX,
    0.5,             # Font scale
    (0, 255, 0),     # Color
    1                # Thickness
)
```

---

## 🧠 Frame Processing Loop

```python
while True:
    # Read next frame
    ret, frame = cap.read()
    if not ret:
        break  # End of video
    
    # Run detection
    detections = detector.detect_frame(frame)
    
    # Draw boxes
    for det in detections:
        x1, y1, x2, y2 = det.bbox
        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
    
    # Write to output
    out.write(frame)
    
    frame_number += 1
```

---

## ✅ Key Takeaways

1. **Videos are frame sequences** — Process one frame at a time
2. **OpenCV handles I/O** — Reading, writing, drawing
3. **YOLO runs per-frame** — Each frame is independent
4. **Bounding boxes are coordinates** — (x1, y1, x2, y2) format
5. **Statistics accumulate** — Track counts across frames

---

## 📝 Review Questions

1. What does FPS stand for and why does it matter?
2. How is a bounding box represented in coordinates?
3. Why do we process videos frame-by-frame?
4. What OpenCV function draws a rectangle?
5. How do you calculate video duration from frame count and FPS?

<details>
<summary>💡 Answers</summary>

1. **Frames Per Second** — Determines how many detections we run and affects processing time
2. **(x1, y1, x2, y2)** — Top-left and bottom-right corners
3. YOLO works on single images; we treat each frame as an image
4. `cv2.rectangle()`
5. `duration = frame_count / fps`

</details>
