# Phase 8: Fetching Analytics via API

## 🧠 What You'll Learn

- Designing analytics endpoints
- Aggregating detection data
- Filtering and pagination
- Timeline data for visualization

---

## 🧠 Concept: Analytics Endpoints

Analytics endpoints transform raw detection data into useful insights:

```
┌─────────────────────────────────────────────────────────────────┐
│                    ANALYTICS FLOW                                │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│   Raw Data (Database)           Analytics API                    │
│   ───────────────────           ─────────────                    │
│                                                                  │
│   ┌─────────────────┐           ┌─────────────────┐             │
│   │ 1000s of frame  │           │ Summary Stats   │             │
│   │ detections      │  ──────▶  │ - Total people  │             │
│   │ - frame 1: 3    │           │ - Max in frame  │             │
│   │ - frame 2: 4    │           │ - Avg per frame │             │
│   │ - frame 3: 2    │           └─────────────────┘             │
│   │ - ...           │                                            │
│   └─────────────────┘           ┌─────────────────┐             │
│                                 │ Timeline Data   │             │
│                        ──────▶  │ For charts      │             │
│                                 └─────────────────┘             │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🛠️ Our Analytics Endpoints

### 1. System Summary

```
GET /analytics/summary
```

Returns overall statistics:

```json
{
    "total_videos": 15,
    "by_status": {
        "pending": 2,
        "processing": 1,
        "completed": 10,
        "failed": 2
    },
    "total_detections": 45230,
    "total_video_duration_seconds": 3600.5,
    "avg_processing_time_seconds": 45.2
}
```

### 2. Video List

```
GET /analytics/videos?skip=0&limit=20&status_filter=completed
```

Returns paginated video list with stats.

### 3. Video Analytics

```
GET /analytics/videos/{video_id}
```

Detailed analytics for one video:

```json
{
    "video": {
        "video_id": "vid_abc123",
        "status": "completed",
        "duration_seconds": 120.5,
        "total_detections": 1523
    },
    "analytics": {
        "min_people_in_frame": 0,
        "max_people_in_frame": 12,
        "avg_people_per_frame": 4.2,
        "frames_analyzed": 3615
    }
}
```

### 4. Timeline Data

```
GET /analytics/videos/{video_id}/timeline?sample_rate=10
```

Frame-by-frame data for charts:

```json
{
    "video_id": "vid_abc123",
    "timeline": [
        {"frame": 0, "time": 0.0, "count": 3},
        {"frame": 10, "time": 0.33, "count": 4},
        {"frame": 20, "time": 0.67, "count": 5}
    ]
}
```

---

## 🛠️ Implementation Patterns

### Aggregation with SQLAlchemy

```python
from sqlalchemy import func

# Get min, max, avg in one query
stats = db.query(
    func.min(FrameDetection.people_count).label("min"),
    func.max(FrameDetection.people_count).label("max"),
    func.avg(FrameDetection.people_count).label("avg"),
    func.count(FrameDetection.id).label("count")
).filter(FrameDetection.video_id == video.id).first()

result = {
    "min_people": stats.min,
    "max_people": stats.max,
    "avg_people": round(stats.avg, 2)
}
```

### Pagination

```python
@router.get("/videos")
def list_videos(skip: int = 0, limit: int = 20, db: Session = Depends(get_db)):
    total = db.query(Video).count()
    videos = db.query(Video).offset(skip).limit(limit).all()
    
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "videos": [v.to_dict() for v in videos]
    }
```

### Filtering

```python
@router.get("/videos")
def list_videos(status_filter: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(Video)
    
    if status_filter:
        query = query.filter(Video.status == status_filter)
    
    return query.all()
```

---

## 🧠 Sample Rate for Timelines

For long videos, returning every frame creates huge responses.

**Sample rate** reduces data points:

```
Sample Rate = 1:  Return all frames (3600 points for 2min@30fps)
Sample Rate = 10: Return every 10th frame (360 points)
Sample Rate = 30: Return every 30th frame (120 points)
```

```python
if sample_rate > 1:
    query = query.filter(FrameDetection.frame_number % sample_rate == 0)
```

---

## ✅ Key Takeaways

1. **Aggregate raw data** — Turn thousands of rows into summaries
2. **Use SQL functions** — COUNT, SUM, AVG, MIN, MAX
3. **Paginate large results** — skip/limit pattern
4. **Sample for timelines** — Reduce data points for visualization
5. **Filter by parameters** — Optional query parameters

---

## 📝 Review Questions

1. Why do we aggregate data instead of returning all detections?
2. How does pagination work with skip and limit?
3. What SQL functions did we use for statistics?
4. Why is sample_rate useful for timeline data?
5. How do you make a query parameter optional in FastAPI?

<details>
<summary>💡 Answers</summary>

1. Raw data would be too large; aggregates are more useful for insights
2. `skip` = offset (how many to skip), `limit` = max to return
3. `MIN`, `MAX`, `AVG`, `COUNT`, `SUM`
4. Reduces response size for long videos while preserving trends
5. `param: Optional[str] = None` — with default value of None

</details>
