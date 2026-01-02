# Phase 2: FastAPI Fundamentals

## 🧠 What is FastAPI?

**FastAPI** is a modern, high-performance web framework for building APIs with Python. It was created by Sebastián Ramírez and released in 2018.

### Why FastAPI for this project?

| Feature | Benefit for Our Project |
|---------|------------------------|
| **Fast performance** | Video processing is CPU-intensive; we need efficient request handling |
| **Automatic docs** | Swagger UI generated automatically — great for testing uploads |
| **Type hints** | Catches errors early, better IDE support |
| **Async support** | Handle multiple video uploads without blocking |
| **Easy file handling** | Built-in support for file uploads |
| **Pydantic integration** | Validate detection results automatically |

### FastAPI vs Flask vs Django

```
┌─────────────────────────────────────────────────────────────────┐
│                    FRAMEWORK COMPARISON                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  Flask         Django           FastAPI                         │
│  ─────         ──────           ───────                         │
│  Minimal       Full-featured    Modern & Fast                   │
│  No opinions   Batteries incl.  API-focused                     │
│  Manual docs   Admin panel      Auto docs                       │
│  Sync only     Sync (mostly)    Async native                    │
│                                                                  │
│  Best for:     Best for:        Best for:                       │
│  Simple apps   Full websites    APIs & ML services ✓            │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

**For AI/ML APIs, FastAPI is the modern standard.** Most production ML services use it.

---

## 🛠️ Step 1: Project Setup

Let's create our project structure and virtual environment.

### 1.1 Create Project Directory

Open your terminal and run:

```bash
# Navigate to your working directory
cd C:\Users\DELL\Documents\YOLO-detection

# Create the main project folder structure
mkdir -p app/api/routes
mkdir -p app/core
mkdir -p app/models
mkdir -p app/schemas
mkdir -p storage/uploads
mkdir -p storage/processed
```

### 1.2 Create Virtual Environment

A virtual environment keeps your project dependencies isolated.

```bash
# Create virtual environment
python -m venv venv

# Activate it (Windows)
venv\Scripts\activate

# You should see (venv) in your terminal prompt
```

> 💡 **Why virtual environments?**
> - Avoid conflicts between project dependencies
> - Easy to recreate the environment on another machine
> - Professional practice for all Python projects

### 1.3 Install Dependencies

Create a `requirements.txt` file:

```txt
# Web Framework
fastapi==0.104.1
uvicorn[standard]==0.24.0
python-multipart==0.0.6

# Computer Vision & AI
ultralytics==8.0.200
opencv-python==4.8.1.78

# Database
sqlalchemy==2.0.23

# Utilities
python-dotenv==1.0.0
aiofiles==23.2.1
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

> ⚠️ **Common Mistake:** Forgetting `python-multipart`. Without it, file uploads won't work!

---

## 🛠️ Step 2: Your First FastAPI Application

### 2.1 Understanding the Basics

A FastAPI application has three core concepts:

1. **App Instance** — The main application object
2. **Routes/Endpoints** — URLs that handle requests
3. **Path Operations** — Functions that respond to HTTP methods (GET, POST, etc.)

```
┌──────────────────────────────────────────────────────────────┐
│                     HTTP REQUEST FLOW                         │
├──────────────────────────────────────────────────────────────┤
│                                                               │
│   Client                    Server                            │
│   ──────                    ──────                            │
│                                                               │
│   GET /health    ──────▶   FastAPI App                       │
│                                 │                             │
│                                 ▼                             │
│                            Route Match                        │
│                            /health                            │
│                                 │                             │
│                                 ▼                             │
│                            Path Operation                     │
│                            def health_check()                 │
│                                 │                             │
│                                 ▼                             │
│   {"status": "ok"}  ◀──────  Response                        │
│                                                               │
└──────────────────────────────────────────────────────────────┘
```

### 2.2 Create the Main Application

Create `app/main.py`:

```python
"""
Main FastAPI application entry point.

This file creates and configures the FastAPI application instance.
All routes will be registered here.
"""

from fastapi import FastAPI

# Create the FastAPI application instance
# - title: Shows in the automatic documentation
# - description: Explains what the API does
# - version: API version for tracking changes
app = FastAPI(
    title="Video Intelligence API",
    description="AI-powered video analysis with people detection",
    version="1.0.0"
)


@app.get("/")
def root():
    """
    Root endpoint - confirms the API is running.
    
    Returns:
        dict: Welcome message with API info
    """
    return {
        "message": "Welcome to Video Intelligence API",
        "docs": "/docs",
        "version": "1.0.0"
    }


@app.get("/health")
def health_check():
    """
    Health check endpoint for monitoring.
    
    This endpoint is used by:
    - Load balancers to check if the service is alive
    - Monitoring systems to track uptime
    - Developers to quickly test if the server is running
    
    Returns:
        dict: Status information
    """
    return {"status": "healthy"}
```

### 2.3 Understanding the Code

Let's break down what each part does:

```python
from fastapi import FastAPI
```
- Imports the FastAPI class from the fastapi package

```python
app = FastAPI(title="...", description="...", version="...")
```
- Creates an instance of FastAPI
- The parameters customize the automatic documentation

```python
@app.get("/")
def root():
```
- `@app.get("/")` is a **decorator** that registers this function as a route
- `get` = HTTP GET method (for reading data)
- `"/"` = the URL path (root of the API)
- `root()` = the function that handles requests to this path

```python
return {"status": "healthy"}
```
- FastAPI automatically converts Python dicts to JSON responses

---

## 🛠️ Step 3: Run the Application

### 3.1 Start the Server

From your project root directory, run:

```bash
uvicorn app.main:app --reload
```

Let's understand this command:
- `uvicorn` — The ASGI server that runs FastAPI
- `app.main` — The Python module path (app/main.py)
- `:app` — The FastAPI instance variable name
- `--reload` — Auto-restart when code changes (development only!)

You should see:

```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

### 3.2 Test Your API

Open your browser and visit:

1. **http://127.0.0.1:8000** — Should show the welcome message
2. **http://127.0.0.1:8000/health** — Should show `{"status": "healthy"}`
3. **http://127.0.0.1:8000/docs** — Swagger UI (interactive documentation!)

> 🎉 **Congratulations!** You have a running FastAPI application!

---

## 🧠 Pause & Think: Swagger UI

The `/docs` page is automatically generated by FastAPI. This is one of its killer features!

**What you can do with Swagger UI:**
- See all available endpoints
- Test endpoints directly in the browser
- View request/response schemas
- Try different parameters

*Take a moment to explore the `/docs` page before continuing.*

---

## 🛠️ Step 4: HTTP Methods and Path Parameters

### 4.1 HTTP Methods Explained

| Method | Purpose | Example Use Case |
|--------|---------|------------------|
| **GET** | Read data | Fetch video analytics |
| **POST** | Create data | Upload a new video |
| **PUT** | Update data | Update video metadata |
| **DELETE** | Remove data | Delete a video |

For our project, we'll mainly use:
- `POST` — Upload videos
- `GET` — Fetch analytics and video info

### 4.2 Path Parameters

Path parameters let you capture values from the URL.

Add this to `app/main.py`:

```python
@app.get("/videos/{video_id}")
def get_video(video_id: str):
    """
    Get information about a specific video.
    
    Args:
        video_id: The unique identifier for the video
        
    Returns:
        dict: Video information (placeholder for now)
    """
    return {
        "video_id": video_id,
        "status": "This endpoint will return video details"
    }
```

**How it works:**
- `{video_id}` in the path creates a parameter
- `video_id: str` in the function captures it as a string
- FastAPI validates the type automatically

**Test it:** Visit `http://127.0.0.1:8000/videos/abc123`

### 4.3 Query Parameters

Query parameters are optional values passed in the URL after `?`.

```python
from typing import Optional

@app.get("/videos")
def list_videos(skip: int = 0, limit: int = 10, status: Optional[str] = None):
    """
    List all videos with optional filtering.
    
    Args:
        skip: Number of videos to skip (pagination)
        limit: Maximum number of videos to return
        status: Filter by processing status
        
    Returns:
        dict: List of videos (placeholder for now)
    """
    return {
        "skip": skip,
        "limit": limit,
        "status_filter": status,
        "videos": []  # Will be populated later
    }
```

**Test URLs:**
- `http://127.0.0.1:8000/videos` — Uses defaults (skip=0, limit=10)
- `http://127.0.0.1:8000/videos?limit=5` — Override limit
- `http://127.0.0.1:8000/videos?skip=10&limit=5&status=processed`

---

## 🛠️ Step 5: Request Body with Pydantic

### 5.1 What is Pydantic?

Pydantic is a data validation library that comes with FastAPI. It lets you:
- Define data structures with type hints
- Automatically validate incoming data
- Generate JSON schemas for documentation

### 5.2 Creating a Schema

Create `app/schemas/__init__.py`:

```python
# This file makes the schemas folder a Python package
```

Create `app/schemas/video.py`:

```python
"""
Pydantic schemas for video-related data.

Schemas define the structure of request and response data.
They provide automatic validation and documentation.
"""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class VideoUploadResponse(BaseModel):
    """Response returned after a successful video upload."""
    
    video_id: str = Field(..., description="Unique identifier for the video")
    filename: str = Field(..., description="Original filename")
    size_bytes: int = Field(..., description="File size in bytes")
    upload_time: datetime = Field(..., description="When the video was uploaded")
    status: str = Field(default="pending", description="Processing status")
    
    class Config:
        # This generates example values in the documentation
        json_schema_extra = {
            "example": {
                "video_id": "vid_abc123",
                "filename": "office_footage.mp4",
                "size_bytes": 15728640,
                "upload_time": "2024-01-15T10:30:00",
                "status": "pending"
            }
        }


class VideoInfo(BaseModel):
    """Complete information about a video."""
    
    video_id: str
    filename: str
    size_bytes: int
    duration_seconds: Optional[float] = None
    frame_count: Optional[int] = None
    fps: Optional[float] = None
    status: str
    created_at: datetime
    processed_at: Optional[datetime] = None
```

### 5.3 Using Schemas in Endpoints

Update your endpoint to use the schema:

```python
from app.schemas.video import VideoUploadResponse
from datetime import datetime

@app.get("/videos/{video_id}", response_model=VideoUploadResponse)
def get_video(video_id: str):
    """
    Get information about a specific video.
    
    The response_model parameter tells FastAPI to:
    1. Validate the response matches the schema
    2. Document the response structure in Swagger UI
    3. Filter out any extra fields not in the schema
    """
    # This is placeholder data - we'll connect to the database later
    return VideoUploadResponse(
        video_id=video_id,
        filename="example.mp4",
        size_bytes=1024000,
        upload_time=datetime.now(),
        status="pending"
    )
```

---

## 🛠️ Step 6: Error Handling

### 6.1 HTTP Exceptions

FastAPI provides `HTTPException` for returning error responses:

```python
from fastapi import FastAPI, HTTPException

@app.get("/videos/{video_id}")
def get_video(video_id: str):
    # Simulate a video not found scenario
    if video_id == "not_found":
        raise HTTPException(
            status_code=404,
            detail="Video not found"
        )
    
    return {"video_id": video_id, "status": "found"}
```

### 6.2 Common HTTP Status Codes

| Code | Meaning | When to Use |
|------|---------|-------------|
| 200 | OK | Successful GET, PUT |
| 201 | Created | Successful POST (created new resource) |
| 400 | Bad Request | Invalid input from client |
| 404 | Not Found | Resource doesn't exist |
| 422 | Unprocessable Entity | Validation error |
| 500 | Internal Server Error | Unexpected server error |

---

## 📄 Complete Code for Phase 2

Here's the full `app/main.py` at this point:

```python
"""
Video Intelligence API - Main Application

A FastAPI application for video analysis with YOLO-based people detection.
"""

from fastapi import FastAPI, HTTPException
from typing import Optional
from datetime import datetime

# Create FastAPI application
app = FastAPI(
    title="Video Intelligence API",
    description="AI-powered video analysis with people detection",
    version="1.0.0"
)


# =============================================================================
# Health & Info Endpoints
# =============================================================================

@app.get("/")
def root():
    """Root endpoint with API information."""
    return {
        "message": "Welcome to Video Intelligence API",
        "docs": "/docs",
        "version": "1.0.0"
    }


@app.get("/health")
def health_check():
    """Health check for monitoring systems."""
    return {"status": "healthy"}


# =============================================================================
# Video Endpoints (Placeholders)
# =============================================================================

@app.get("/videos")
def list_videos(
    skip: int = 0,
    limit: int = 10,
    status: Optional[str] = None
):
    """
    List all videos with optional filtering.
    
    - **skip**: Number of records to skip (for pagination)
    - **limit**: Maximum records to return
    - **status**: Filter by processing status (pending, processing, completed)
    """
    return {
        "skip": skip,
        "limit": limit,
        "status_filter": status,
        "videos": [],
        "message": "Video list will be implemented with database"
    }


@app.get("/videos/{video_id}")
def get_video(video_id: str):
    """
    Get details of a specific video.
    
    - **video_id**: Unique video identifier
    """
    # Simulate not found for demo
    if video_id == "not_found":
        raise HTTPException(status_code=404, detail="Video not found")
    
    return {
        "video_id": video_id,
        "filename": "example.mp4",
        "status": "pending",
        "message": "Full details will be added with database integration"
    }
```

---

## ✅ Phase 2 Checklist

Before moving to Phase 3, confirm you can:

- [ ] Start the FastAPI server with uvicorn
- [ ] Access the automatic documentation at `/docs`
- [ ] Explain what `@app.get("/path")` does
- [ ] Describe the difference between path and query parameters
- [ ] Create a Pydantic schema for data validation

---

## 🧪 Exercises

### Exercise 1: Add a New Endpoint
Create a `DELETE /videos/{video_id}` endpoint that returns:
```json
{"message": "Video {video_id} deleted", "success": true}
```

### Exercise 2: Query Parameter Validation
Modify the `list_videos` endpoint so that `limit` must be between 1 and 100.
(Hint: Use `Field` from Pydantic or FastAPI's `Query`)

### Exercise 3: Custom Response
Create a `GET /stats` endpoint that returns:
```json
{
    "total_videos": 0,
    "videos_processed": 0,
    "videos_pending": 0,
    "api_version": "1.0.0"
}
```

<details>
<summary>💡 Exercise Solutions</summary>

**Exercise 1:**
```python
@app.delete("/videos/{video_id}")
def delete_video(video_id: str):
    return {"message": f"Video {video_id} deleted", "success": True}
```

**Exercise 2:**
```python
from fastapi import Query

@app.get("/videos")
def list_videos(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
    status: Optional[str] = None
):
    return {"skip": skip, "limit": limit, "videos": []}
```

**Exercise 3:**
```python
@app.get("/stats")
def get_stats():
    return {
        "total_videos": 0,
        "videos_processed": 0,
        "videos_pending": 0,
        "api_version": "1.0.0"
    }
```

</details>

---

## 📝 Review Questions

1. What command starts the FastAPI development server?
2. What is the purpose of the `--reload` flag?
3. How does FastAPI know which function to call for a given URL?
4. What happens if you return a Python dict from an endpoint?
5. Why do we use Pydantic schemas instead of plain dicts?

<details>
<summary>💡 Answers</summary>

1. `uvicorn app.main:app --reload`
2. Auto-restarts the server when code changes — only for development
3. The decorator (`@app.get("/path")`) registers the function as a handler for that path
4. FastAPI automatically converts it to a JSON response
5. Pydantic provides validation, documentation, type hints, and error messages

</details>

---

## 🎯 Next Steps

In **Phase 3**, we'll build the video upload endpoint:
- Handle multipart file uploads
- Validate file types and sizes
- Save videos to the filesystem
- Return upload confirmations

**Type "continue" when you're ready for Phase 3!**
