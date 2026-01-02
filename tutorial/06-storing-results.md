# Phase 7: Storing Detection Results

## 🧠 What You'll Learn

- Database design for detection data
- SQLAlchemy ORM basics
- Storing and querying results
- Relationship modeling

---

## 🧠 Concept: Why Store Results?

Without persistence, all detection data is lost when the server restarts.

```
┌─────────────────────────────────────────────────────────────────┐
│                    DATA PERSISTENCE                              │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│   Without Database:              With Database:                  │
│   ─────────────────              ──────────────                  │
│                                                                  │
│   Process video ───▶ Results    Process video ───▶ Results      │
│                         │                              │         │
│   Server restarts       ▼                              ▼         │
│                      LOST!                    ┌──────────────┐   │
│                                               │   SQLite DB  │   │
│                                               │   (persists) │   │
│                                               └──────────────┘   │
│                                                      │           │
│                                               Server restarts    │
│                                                      │           │
│                                                      ▼           │
│                                               Data survives!     │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🧠 Database Schema

We use three tables:

```
┌─────────────────────────────────────────────────────────────────┐
│                      DATABASE SCHEMA                             │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│   ┌─────────────┐         ┌──────────────────┐                  │
│   │   videos    │         │ frame_detections │                  │
│   ├─────────────┤         ├──────────────────┤                  │
│   │ id          │◀────────│ video_id (FK)    │                  │
│   │ video_id    │         │ frame_number     │                  │
│   │ filename    │         │ timestamp        │                  │
│   │ status      │         │ people_count     │                  │
│   │ duration    │         │ detections_json  │                  │
│   │ fps         │         └──────────────────┘                  │
│   │ total_det.  │                                               │
│   │ created_at  │                                               │
│   └─────────────┘                                               │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🛠️ SQLAlchemy Models

### Video Model

```python
class Video(Base):
    __tablename__ = "videos"
    
    id = Column(Integer, primary_key=True)
    video_id = Column(String(50), unique=True, index=True)
    original_filename = Column(String(255))
    status = Column(String(20), default="pending")
    
    # Metadata
    duration_seconds = Column(Float)
    fps = Column(Float)
    frame_count = Column(Integer)
    
    # Statistics
    total_detections = Column(Integer, default=0)
    max_people_in_frame = Column(Integer, default=0)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    processed_at = Column(DateTime)
    
    # Relationship
    frame_detections = relationship("FrameDetection", back_populates="video")
```

### FrameDetection Model

```python
class FrameDetection(Base):
    __tablename__ = "frame_detections"
    
    id = Column(Integer, primary_key=True)
    video_id = Column(Integer, ForeignKey("videos.id"))
    
    frame_number = Column(Integer)
    timestamp_seconds = Column(Float)
    people_count = Column(Integer)
    detections_json = Column(JSON)  # Bounding boxes
    
    video = relationship("Video", back_populates="frame_detections")
```

---

## 🛠️ Database Operations

### Creating Records

```python
from app.models.database import SessionLocal
from app.models.detection import Video

db = SessionLocal()

# Create new video record
video = Video(
    video_id="vid_abc123",
    original_filename="test.mp4",
    status="pending"
)
db.add(video)
db.commit()
```

### Querying Records

```python
# Get by video_id
video = db.query(Video).filter(Video.video_id == "vid_abc123").first()

# Get all completed videos
completed = db.query(Video).filter(Video.status == "completed").all()

# Count videos
total = db.query(Video).count()
```

### Updating Records

```python
video = db.query(Video).filter(Video.video_id == "vid_abc123").first()
video.status = "completed"
video.total_detections = 150
db.commit()
```

---

## 🧠 FastAPI Dependency Injection

We use a dependency to manage database sessions:

```python
from app.models.database import get_db
from fastapi import Depends
from sqlalchemy.orm import Session

@app.get("/videos")
def list_videos(db: Session = Depends(get_db)):
    videos = db.query(Video).all()
    return videos
```

The `get_db` function:
```python
def get_db():
    db = SessionLocal()
    try:
        yield db  # Provide session to endpoint
    finally:
        db.close()  # Always cleanup
```

---

## ✅ Key Takeaways

1. **Databases persist data** — Survives restarts
2. **SQLAlchemy is an ORM** — Python objects ↔ Database rows
3. **Models define schema** — Classes map to tables
4. **Sessions manage transactions** — Add, commit, query
5. **Dependencies inject sessions** — Clean resource management

---

## 📝 Review Questions

1. Why use a database instead of storing results in memory?
2. What does ORM stand for?
3. How do you create a new record in SQLAlchemy?
4. What is the purpose of `db.commit()`?
5. Why do we use `Depends(get_db)` in FastAPI endpoints?

<details>
<summary>💡 Answers</summary>

1. Data persists across server restarts and can be queried later
2. **Object-Relational Mapping** — Maps Python objects to database tables
3. `db.add(object)` then `db.commit()`
4. Saves changes to the database (writes the transaction)
5. Automatic session management — creates session, provides it, closes it after

</details>
