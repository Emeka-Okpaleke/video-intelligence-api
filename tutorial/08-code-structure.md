# Phase 9: Code Structure and Best Practices

## 🧠 What You'll Learn

- Project organization principles
- Separation of concerns
- Error handling patterns
- Configuration management
- Logging basics

---

## 🧠 Concept: Clean Architecture

Our project follows a layered architecture:

```
┌─────────────────────────────────────────────────────────────────┐
│                      PROJECT LAYERS                              │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│   ┌───────────────────────────────────────────────────────┐     │
│   │                    API Layer                           │     │
│   │                 (app/api/routes/)                      │     │
│   │          Handles HTTP requests/responses               │     │
│   └───────────────────────────────────────────────────────┘     │
│                            │                                     │
│                            ▼                                     │
│   ┌───────────────────────────────────────────────────────┐     │
│   │                  Core Layer                            │     │
│   │                  (app/core/)                           │     │
│   │         Business logic: detection, processing          │     │
│   └───────────────────────────────────────────────────────┘     │
│                            │                                     │
│                            ▼                                     │
│   ┌───────────────────────────────────────────────────────┐     │
│   │                 Data Layer                             │     │
│   │                (app/models/)                           │     │
│   │         Database models and operations                 │     │
│   └───────────────────────────────────────────────────────┘     │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### Why This Structure?

| Benefit | Explanation |
|---------|-------------|
| **Separation** | Each layer has one responsibility |
| **Testability** | Test each layer independently |
| **Maintainability** | Changes are localized |
| **Reusability** | Core logic works without API |

---

## 🛠️ File Organization

```
app/
├── __init__.py          # Package marker
├── main.py              # Application entry point
├── config.py            # All configuration
│
├── api/                 # HTTP layer
│   ├── routes/
│   │   ├── upload.py    # Upload endpoints
│   │   ├── process.py   # Processing endpoints
│   │   └── analytics.py # Analytics endpoints
│   └── dependencies.py  # Shared dependencies
│
├── core/                # Business logic
│   ├── detector.py      # YOLO wrapper
│   └── video_processor.py # Video processing
│
├── models/              # Database
│   ├── database.py      # Connection setup
│   └── detection.py     # ORM models
│
└── schemas/             # Data validation
    └── video.py         # Pydantic schemas
```

---

## 🛠️ Configuration Management

Centralize all settings in `config.py`:

```python
# app/config.py
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent

# Storage
UPLOAD_DIR = BASE_DIR / "storage" / "uploads"
PROCESSED_DIR = BASE_DIR / "storage" / "processed"

# Limits
MAX_FILE_SIZE = 500 * 1024 * 1024  # 500 MB
ALLOWED_EXTENSIONS = {".mp4", ".avi", ".mov"}

# YOLO
YOLO_MODEL = "yolov8n.pt"
CONFIDENCE_THRESHOLD = 0.5
```

### Benefits:
- One place to change settings
- Easy to switch between dev/prod
- No magic numbers in code

---

## 🛠️ Error Handling

### Use HTTPException for API Errors

```python
from fastapi import HTTPException, status

@router.get("/{video_id}")
def get_video(video_id: str):
    video = db.query(Video).filter(Video.video_id == video_id).first()
    
    if not video:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Video '{video_id}' not found"
        )
    
    return video
```

### Use Try/Finally for Resources

```python
cap = cv2.VideoCapture(video_path)
try:
    # Process video...
finally:
    cap.release()  # Always cleanup
```

---

## 🛠️ Routers for Organization

Split endpoints into logical groups:

```python
# app/api/routes/upload.py
router = APIRouter(prefix="/videos", tags=["videos"])

@router.post("/upload")
def upload_video():
    ...

# app/main.py
from app.api.routes import upload, process, analytics

app.include_router(upload.router)
app.include_router(process.router)
app.include_router(analytics.router)
```

---

## 🛠️ Dependency Injection

Share common dependencies:

```python
# Database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Use in endpoints
@router.get("/videos")
def list_videos(db: Session = Depends(get_db)):
    return db.query(Video).all()
```

---

## ✅ Best Practices Summary

1. **One file, one purpose** — Don't mix concerns
2. **Config in one place** — `config.py`
3. **Use routers** — Group related endpoints
4. **Handle errors explicitly** — HTTPException
5. **Clean up resources** — try/finally
6. **Inject dependencies** — Depends()
7. **Type hints everywhere** — Better IDE support

---

## 📝 Review Questions

1. Why separate API, Core, and Data layers?
2. What goes in `config.py`?
3. How do you organize endpoints in FastAPI?
4. What is the benefit of dependency injection?
5. Why use HTTPException instead of returning error dicts?

<details>
<summary>💡 Answers</summary>

1. Separation of concerns — easier to test, maintain, and modify each layer independently
2. All configuration values: paths, limits, model settings, environment-specific values
3. Use `APIRouter` with prefix and tags, then `include_router()` in main app
4. Automatic resource management, testability, shared logic
5. Proper HTTP status codes, consistent error format, automatic OpenAPI documentation

</details>
