# Phase 3: Video Upload Endpoint

## 🧠 What You'll Learn

In this phase, we'll build the core upload functionality:
- How file uploads work in HTTP
- Handling multipart form data in FastAPI
- Validating file types and sizes
- Generating unique identifiers
- Saving files safely to disk

---

## 🧠 Concept: How File Uploads Work

When you upload a file through a web form, it's sent as **multipart/form-data**. This is different from regular JSON requests.

```
┌─────────────────────────────────────────────────────────────────┐
│                    FILE UPLOAD FLOW                              │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  Browser/Client                         Server                   │
│  ──────────────                         ──────                   │
│                                                                  │
│  ┌─────────────┐                                                 │
│  │ Select File │                                                 │
│  │ video.mp4   │                                                 │
│  └──────┬──────┘                                                 │
│         │                                                        │
│         ▼                                                        │
│  ┌─────────────────────┐     POST /upload                       │
│  │ Multipart Form Data │────────────────────▶  FastAPI          │
│  │ Content-Type:       │                           │             │
│  │ multipart/form-data │                           ▼             │
│  └─────────────────────┘                    ┌─────────────┐      │
│                                             │ UploadFile  │      │
│                                             │ Object      │      │
│                                             └──────┬──────┘      │
│                                                    │             │
│                                                    ▼             │
│                                             ┌─────────────┐      │
│                                             │ Validate    │      │
│                                             │ - Type      │      │
│                                             │ - Size      │      │
│                                             └──────┬──────┘      │
│                                                    │             │
│                                                    ▼             │
│                                             ┌─────────────┐      │
│  ┌─────────────┐                            │ Save to     │      │
│  │ Response    │◀───────────────────────────│ Disk        │      │
│  │ {video_id}  │                            └─────────────┘      │
│  └─────────────┘                                                 │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### Key Concepts

| Concept | Explanation |
|---------|-------------|
| **Multipart** | File is split into parts and sent with boundaries |
| **UploadFile** | FastAPI's wrapper for uploaded files |
| **SpooledTemporaryFile** | File is stored in memory (small) or temp disk (large) |
| **Chunked reading** | Read file in pieces to avoid memory issues |

---

## 🛠️ Step 1: Create the Configuration

First, let's create a configuration file to store settings.

Create `app/config.py`:

```python
"""
Application configuration settings.

Centralized configuration makes it easy to:
- Change settings without modifying code
- Use different settings for dev/prod
- Keep sensitive values in environment variables
"""

import os
from pathlib import Path

# Base directory of the project
BASE_DIR = Path(__file__).resolve().parent.parent

# Storage directories
UPLOAD_DIR = BASE_DIR / "storage" / "uploads"
PROCESSED_DIR = BASE_DIR / "storage" / "processed"

# Ensure directories exist
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# File upload settings
ALLOWED_EXTENSIONS = {".mp4", ".avi", ".mov", ".mkv", ".webm"}
MAX_FILE_SIZE = 500 * 1024 * 1024  # 500 MB in bytes

# Video processing settings
TARGET_FPS = 30  # Frames per second for output
PREVIEW_MAX_DURATION = 60  # Maximum preview duration in seconds
```

### Why This Matters

> 💡 **Production Mindset:** Hard-coding values like file paths and limits 
> directly in your code is a common beginner mistake. Configuration files:
> - Make your code more maintainable
> - Allow different settings per environment
> - Make it easy to find and change limits

---

## 🛠️ Step 2: Create the Upload Schema

Create `app/schemas/video.py`:

```python
"""
Pydantic schemas for video-related data.

Schemas define the shape of request/response data and provide:
- Automatic validation
- Clear documentation
- Type safety
"""

from pydantic import BaseModel, Field
from typing import Optional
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
    
    video_id: str = Field(
        ..., 
        description="Unique identifier for the video",
        example="vid_a1b2c3d4"
    )
    filename: str = Field(
        ..., 
        description="Original filename",
        example="office_recording.mp4"
    )
    size_bytes: int = Field(
        ..., 
        description="File size in bytes",
        example=15728640
    )
    content_type: str = Field(
        ..., 
        description="MIME type of the file",
        example="video/mp4"
    )
    status: VideoStatus = Field(
        default=VideoStatus.PENDING,
        description="Current processing status"
    )
    upload_time: datetime = Field(
        default_factory=datetime.utcnow,
        description="When the video was uploaded"
    )
    message: str = Field(
        default="Video uploaded successfully",
        description="Human-readable status message"
    )


class VideoInfo(BaseModel):
    """Detailed information about a video."""
    
    video_id: str
    filename: str
    original_filename: str
    size_bytes: int
    content_type: str
    duration_seconds: Optional[float] = None
    frame_count: Optional[int] = None
    fps: Optional[float] = None
    width: Optional[int] = None
    height: Optional[int] = None
    status: VideoStatus
    created_at: datetime
    processed_at: Optional[datetime] = None
    error_message: Optional[str] = None


class ErrorResponse(BaseModel):
    """Standard error response format."""
    
    detail: str = Field(..., description="Error description")
    error_code: Optional[str] = Field(None, description="Machine-readable error code")
```

---

## 🛠️ Step 3: Create the Upload Route

Now let's build the actual upload endpoint.

Create `app/api/__init__.py`:

```python
# API package
```

Create `app/api/routes/__init__.py`:

```python
# Routes package
```

Create `app/api/routes/upload.py`:

```python
"""
Video upload endpoints.

This module handles all video upload operations including:
- File validation
- Unique ID generation
- Secure file storage
"""

import uuid
import shutil
from pathlib import Path
from datetime import datetime
from fastapi import APIRouter, UploadFile, File, HTTPException, status

from app.config import UPLOAD_DIR, ALLOWED_EXTENSIONS, MAX_FILE_SIZE
from app.schemas.video import VideoUploadResponse, VideoStatus

# Create a router for upload-related endpoints
# Routers help organize endpoints into logical groups
router = APIRouter(
    prefix="/videos",
    tags=["videos"]
)


def generate_video_id() -> str:
    """
    Generate a unique video identifier.
    
    Format: vid_<8 character hex>
    Example: vid_a1b2c3d4
    
    Using UUID4 ensures uniqueness across all uploads.
    """
    return f"vid_{uuid.uuid4().hex[:8]}"


def validate_file_extension(filename: str) -> str:
    """
    Validate that the file has an allowed extension.
    
    Args:
        filename: Original filename from upload
        
    Returns:
        The file extension (lowercase)
        
    Raises:
        HTTPException: If extension is not allowed
    """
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
    """
    Validate file size by reading the file.
    
    Note: This reads the entire file to get the size.
    For very large files, you might want to use streaming validation.
    
    Args:
        file: The uploaded file object
        
    Returns:
        File size in bytes
        
    Raises:
        HTTPException: If file exceeds size limit
    """
    # Move to end to get size
    file.file.seek(0, 2)
    size = file.file.tell()
    # Reset to beginning for later reading
    file.file.seek(0)
    
    if size > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File too large. Maximum size: {MAX_FILE_SIZE / (1024*1024):.0f} MB"
        )
    
    return size


def save_upload_file(file: UploadFile, destination: Path) -> None:
    """
    Save an uploaded file to disk.
    
    Uses shutil.copyfileobj for efficient copying of large files.
    This copies in chunks rather than loading entire file into memory.
    
    Args:
        file: The uploaded file object
        destination: Path where the file should be saved
    """
    with open(destination, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)


@router.post(
    "/upload",
    response_model=VideoUploadResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Upload a video for processing",
    response_description="Video upload confirmation with unique ID"
)
async def upload_video(
    file: UploadFile = File(
        ...,
        description="Video file to upload (mp4, avi, mov, mkv, webm)"
    )
):
    """
    Upload a video file for AI-powered analysis.
    
    The video will be:
    1. Validated for type and size
    2. Saved with a unique identifier
    3. Queued for processing
    
    **Supported formats:** MP4, AVI, MOV, MKV, WebM
    
    **Maximum file size:** 500 MB
    
    After upload, use the returned `video_id` to:
    - Check processing status
    - Retrieve detection results
    - Download the processed video
    """
    # Step 1: Validate file extension
    extension = validate_file_extension(file.filename)
    
    # Step 2: Validate file size
    file_size = validate_file_size(file)
    
    # Step 3: Generate unique ID
    video_id = generate_video_id()
    
    # Step 4: Create safe filename
    # Using video_id prevents filename collisions and path traversal attacks
    safe_filename = f"{video_id}{extension}"
    file_path = UPLOAD_DIR / safe_filename
    
    # Step 5: Save the file
    try:
        save_upload_file(file, file_path)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to save file: {str(e)}"
        )
    finally:
        # Always close the upload file
        file.file.close()
    
    # Step 6: Return success response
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
    """
    Check the processing status of an uploaded video.
    
    Returns current status and any available metadata.
    """
    # Check if the video file exists
    video_files = list(UPLOAD_DIR.glob(f"{video_id}.*"))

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
        "status": "pending",  # Will be dynamic with database
        "message": "Video is waiting to be processed"
    }
```

---

## 🛠️ Step 4: Register the Router

Update `app/main.py` to include the upload router:

```python
"""
Video Intelligence API - Main Application

A FastAPI application for video analysis with YOLO-based people detection.
"""

from fastapi import FastAPI
from app.api.routes import upload

# Create FastAPI application
app = FastAPI(
    title="Video Intelligence API",
    description="AI-powered video analysis with people detection",
    version="1.0.0"
)

# Include routers
app.include_router(upload.router)


# =============================================================================
# Health & Info Endpoints
# =============================================================================

@app.get("/")
def root():
    """Root endpoint with API information."""
    return {
        "message": "Welcome to Video Intelligence API",
        "docs": "/docs",
        "health": "/health",
        "upload": "/videos/upload",
        "version": "1.0.0"
    }


@app.get("/health")
def health_check():
    """Health check for monitoring systems."""
    return {"status": "healthy"}
```

---

## 🧠 Pause & Think: Security Considerations

Before moving on, let's discuss security. File uploads are a common attack vector.

### What We're Doing Right:

1. **Extension validation** — Only allow video formats
2. **Size limits** — Prevent disk exhaustion attacks
3. **Safe filenames** — Using UUID prevents:
   - Path traversal (`../../../etc/passwd`)
   - Filename collisions
   - Special character issues

### What Production Systems Add:

1. **Virus scanning** — Scan uploads with ClamAV or similar
2. **Content validation** — Verify the file is actually a video
3. **Rate limiting** — Prevent abuse
4. **Authentication** — Know who is uploading

> 💡 We'll keep it simple for this tutorial, but remember these 
> considerations for production deployments.

---

## 🛠️ Step 5: Test the Upload

### Start the Server

```bash
uvicorn app.main:app --reload
```

### Test via Swagger UI

1. Open http://127.0.0.1:8000/docs
2. Find the `POST /videos/upload` endpoint
3. Click "Try it out"
4. Click "Choose File" and select a video
5. Click "Execute"

You should see a response like:

```json
{
  "video_id": "vid_a1b2c3d4",
  "filename": "vid_a1b2c3d4.mp4",
  "size_bytes": 1548576,
  "content_type": "video/mp4",
  "status": "pending",
  "upload_time": "2024-01-15T10:30:00.000000",
  "message": "Video uploaded successfully. Processing will begin shortly."
}
```

### Test via cURL

```bash
curl -X POST "http://127.0.0.1:8000/videos/upload" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@your_video.mp4"
```

### Verify the File Was Saved

Check the `storage/uploads/` directory — you should see your video with the new filename.

---

## 🧠 Understanding the Code Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                    UPLOAD ENDPOINT FLOW                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│   POST /videos/upload                                            │
│         │                                                        │
│         ▼                                                        │
│   ┌─────────────────┐                                            │
│   │ validate_file   │──── Invalid ────▶ 400 Bad Request         │
│   │ _extension()    │                                            │
│   └────────┬────────┘                                            │
│            │ Valid                                               │
│            ▼                                                     │
│   ┌─────────────────┐                                            │
│   │ validate_file   │──── Too Large ──▶ 413 Payload Too Large   │
│   │ _size()         │                                            │
│   └────────┬────────┘                                            │
│            │ OK                                                  │
│            ▼                                                     │
│   ┌─────────────────┐                                            │
│   │ generate_       │                                            │
│   │ video_id()      │                                            │
│   └────────┬────────┘                                            │
│            │                                                     │
│            ▼                                                     │
│   ┌─────────────────┐                                            │
│   │ save_upload     │──── Error ──────▶ 500 Internal Error      │
│   │ _file()         │                                            │
│   └────────┬────────┘                                            │
│            │ Success                                             │
│            ▼                                                     │
│   ┌─────────────────┐                                            │
│   │ Return          │                                            │
│   │ VideoUpload     │                                            │
│   │ Response        │                                            │
│   └─────────────────┘                                            │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## ✅ Phase 3 Checklist

Before moving to Phase 4, confirm you can:

- [ ] Upload a video through Swagger UI
- [ ] See the file saved in `storage/uploads/`
- [ ] Explain why we use UUIDs instead of original filenames
- [ ] Describe what happens if you upload an invalid file type
- [ ] Check video status via `/videos/{video_id}/status`

---

## 🧪 Exercises

### Exercise 1: Add Content-Type Validation

Currently we only check file extension. Add validation to also check `file.content_type` starts with "video/".

### Exercise 2: Add Upload Timestamp to Filename

Modify the filename format to include a timestamp:
`vid_a1b2c3d4_20240115_103000.mp4`

### Exercise 3: Create a Delete Endpoint

Create `DELETE /videos/{video_id}` that:
1. Finds the video file
2. Deletes it from disk
3. Returns confirmation

<details>
<summary>💡 Exercise Solutions</summary>

**Exercise 1:**
```python
def validate_content_type(file: UploadFile) -> None:
    if file.content_type and not file.content_type.startswith("video/"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid content type: {file.content_type}. Must be a video."
        )
```

**Exercise 2:**
```python
from datetime import datetime

def generate_video_id() -> str:
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    unique_id = uuid.uuid4().hex[:8]
    return f"vid_{unique_id}_{timestamp}"
```

**Exercise 3:**
```python
@router.delete("/{video_id}")
async def delete_video(video_id: str):
    video_files = list(UPLOAD_DIR.glob(f"{video_id}.*"))
    
    if not video_files:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Video '{video_id}' not found"
        )
    
    for file_path in video_files:
        file_path.unlink()
    
    return {"message": f"Video '{video_id}' deleted successfully"}
```

</details>

---

## 📝 Review Questions

1. What HTTP status code should be returned for a successful upload?
2. Why do we use `shutil.copyfileobj` instead of `file.read()`?
3. What is a path traversal attack and how do we prevent it?
4. What does `file.file.seek(0, 2)` do?
5. Why is `python-multipart` required for file uploads?

<details>
<summary>💡 Answers</summary>

1. **201 Created** — Indicates a new resource was created
2. `copyfileobj` copies in chunks, preventing memory issues with large files. `read()` loads the entire file into memory.
3. Path traversal uses `../` in filenames to access files outside the upload directory. We prevent it by using generated UUIDs instead of user-provided filenames.
4. Seeks to the end of the file (offset 0 from end) to determine file size
5. FastAPI needs it to parse multipart/form-data requests (the format used for file uploads)

</details>

---

## 🎯 Next Steps

In **Phase 4**, we'll integrate YOLO for people detection:
- Install and configure Ultralytics YOLO
- Load a pre-trained model
- Run detection on a single image
- Understand detection results (bounding boxes, confidence scores)

**Type "continue" when you're ready for Phase 4!**
