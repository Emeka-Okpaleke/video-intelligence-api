# Video Intelligence API

AI-powered video analysis API with YOLO-based people detection.

## Features

- 📹 **Video Upload** - Upload videos for AI processing
- 🎯 **People Detection** - Detect people using YOLOv8
- 🖼️ **Bounding Boxes** - Generate annotated preview videos
- 📊 **Analytics** - Retrieve detection statistics and timelines
- 💾 **Persistence** - Store results in SQLite database

## Quick Start

### 1. Setup Environment

```bash
# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Linux/Mac)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Run the Server

```bash
uvicorn app.main:app --reload
```

### 3. Open API Documentation

Visit: http://127.0.0.1:8000/docs

## API Workflow

```
┌─────────────────────────────────────────────────────────────────┐
│                         WORKFLOW                                 │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  1. Upload Video                                                 │
│     POST /videos/upload                                          │
│     └─▶ Returns: video_id                                        │
│                                                                  │
│  2. Start Processing                                             │
│     POST /videos/{video_id}/process                              │
│     └─▶ Triggers background YOLO detection                       │
│                                                                  │
│  3. Check Status                                                 │
│     GET /videos/{video_id}/info                                  │
│     └─▶ Returns: status (pending/processing/completed)           │
│                                                                  │
│  4. Get Analytics                                                │
│     GET /analytics/videos/{video_id}                             │
│     └─▶ Returns: detection statistics                            │
│                                                                  │
│  5. Download Processed Video                                     │
│     GET /videos/{video_id}/download                              │
│     └─▶ Returns: MP4 with bounding boxes                         │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

## API Endpoints

### Videos

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/videos/upload` | Upload a video file |
| POST | `/videos/{video_id}/process` | Start processing |
| GET | `/videos/{video_id}/info` | Get video information |
| GET | `/videos/{video_id}/status` | Get processing status |
| GET | `/videos/{video_id}/download` | Download processed video |
| DELETE | `/videos/{video_id}` | Delete a video |

### Analytics

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/analytics/summary` | System-wide statistics |
| GET | `/analytics/videos` | List all videos with stats |
| GET | `/analytics/videos/{video_id}` | Detailed video analytics |
| GET | `/analytics/videos/{video_id}/timeline` | Frame-by-frame data |
| GET | `/analytics/videos/{video_id}/detections` | All detection data |

### System

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | API information |
| GET | `/health` | Health check |
| GET | `/docs` | Swagger UI |

## Project Structure

```
video-intelligence-api/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application
│   ├── config.py            # Configuration
│   ├── api/
│   │   └── routes/
│   │       ├── upload.py    # Upload endpoints
│   │       ├── process.py   # Processing endpoints
│   │       └── analytics.py # Analytics endpoints
│   ├── core/
│   │   ├── detector.py      # YOLO detector
│   │   └── video_processor.py # Video processing
│   ├── models/
│   │   ├── database.py      # Database config
│   │   └── detection.py     # SQLAlchemy models
│   └── schemas/
│       └── video.py         # Pydantic schemas
├── storage/
│   ├── uploads/             # Uploaded videos
│   └── processed/           # Processed videos
├── data/
│   └── video_intelligence.db # SQLite database
├── tutorial/                # Learning tutorials
├── requirements.txt
└── README.md
```

## Configuration

Edit `app/config.py` to customize:

```python
# File limits
MAX_FILE_SIZE = 500 * 1024 * 1024  # 500 MB
ALLOWED_EXTENSIONS = {".mp4", ".avi", ".mov", ".mkv", ".webm"}

# YOLO settings
YOLO_MODEL = "yolov8n.pt"  # Options: yolov8n/s/m/l/x
CONFIDENCE_THRESHOLD = 0.5
```

## Example Usage

### Using cURL

```bash
# Upload a video
curl -X POST "http://localhost:8000/videos/upload" \
  -F "file=@my_video.mp4"

# Start processing (replace VIDEO_ID)
curl -X POST "http://localhost:8000/videos/VIDEO_ID/process"

# Check status
curl "http://localhost:8000/videos/VIDEO_ID/info"

# Get analytics
curl "http://localhost:8000/analytics/videos/VIDEO_ID"

# Download processed video
curl -O "http://localhost:8000/videos/VIDEO_ID/download"
```

### Using Python

```python
import requests

# Upload
with open("my_video.mp4", "rb") as f:
    response = requests.post(
        "http://localhost:8000/videos/upload",
        files={"file": f}
    )
video_id = response.json()["video_id"]

# Process
requests.post(f"http://localhost:8000/videos/{video_id}/process")

# Check status
status = requests.get(f"http://localhost:8000/videos/{video_id}/info").json()
print(f"Status: {status['status']}")

# Get analytics
analytics = requests.get(f"http://localhost:8000/analytics/videos/{video_id}").json()
print(f"People detected: {analytics['video']['total_detections']}")
```

## Tech Stack

- **FastAPI** - Modern Python web framework
- **YOLOv8** - State-of-the-art object detection
- **OpenCV** - Video processing
- **SQLAlchemy** - Database ORM
- **SQLite** - Database storage
- **Pydantic** - Data validation

## License

MIT License
