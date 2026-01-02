# Video Intelligence API using YOLO and FastAPI

## 🎯 Project Overview

Welcome to this hands-on tutorial! By the end of this project, you will have built a **production-ready Video Intelligence API** that can:

1. Accept video uploads from clients
2. Detect people in video frames using YOLO (You Only Look Once)
3. Draw bounding boxes around detected people
4. Generate a preview video with visual annotations
5. Store detection results in a database
6. Serve analytics through a REST API

This is a **real-world AI Engineering project** that combines:
- Backend development (FastAPI)
- Computer Vision (YOLO object detection)
- Video processing (OpenCV)
- Data persistence (SQLite/PostgreSQL)
- API design best practices

---

## 🏗️ System Architecture

Before we write any code, let's understand how the system works:

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                          VIDEO INTELLIGENCE API                              │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│   ┌──────────┐      ┌──────────────┐      ┌─────────────────┐               │
│   │  Client  │─────▶│   FastAPI    │─────▶│  Video Storage  │               │
│   │ (Upload) │      │   Server     │      │   (File System) │               │
│   └──────────┘      └──────┬───────┘      └─────────────────┘               │
│                            │                                                 │
│                            ▼                                                 │
│                    ┌───────────────┐                                         │
│                    │ YOLO Detector │                                         │
│                    │  (Ultralytics)│                                         │
│                    └───────┬───────┘                                         │
│                            │                                                 │
│                            ▼                                                 │
│   ┌──────────────────────────────────────────────────────────┐              │
│   │                  Frame Processing                         │              │
│   │  ┌─────────┐   ┌─────────┐   ┌─────────┐   ┌─────────┐   │              │
│   │  │ Frame 1 │──▶│ Frame 2 │──▶│ Frame 3 │──▶│ Frame N │   │              │
│   │  │ + boxes │   │ + boxes │   │ + boxes │   │ + boxes │   │              │
│   │  └─────────┘   └─────────┘   └─────────┘   └─────────┘   │              │
│   └──────────────────────────────────────────────────────────┘              │
│                            │                                                 │
│                            ▼                                                 │
│        ┌───────────────────┴───────────────────┐                            │
│        ▼                                       ▼                            │
│   ┌─────────────┐                      ┌──────────────┐                     │
│   │  Preview    │                      │  Detection   │                     │
│   │  Video      │                      │  Results DB  │                     │
│   │  (Output)   │                      │  (SQLite)    │                     │
│   └─────────────┘                      └──────────────┘                     │
│                                                │                            │
│                                                ▼                            │
│                                        ┌──────────────┐                     │
│                                        │  Analytics   │                     │
│                                        │  Endpoint    │                     │
│                                        └──────────────┘                     │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 🧠 Key Concepts You'll Learn

| Concept | What You'll Learn |
|---------|-------------------|
| **FastAPI** | Building REST APIs, handling file uploads, async programming |
| **YOLO** | How object detection works, using pre-trained models |
| **OpenCV** | Reading/writing video frames, drawing on images |
| **Video Processing** | Frame extraction, video encoding, codecs |
| **Data Modeling** | Pydantic schemas, database models |
| **API Design** | RESTful patterns, error handling, response formats |

---

## 📂 Project Structure (What We'll Build)

```
video-intelligence-api/
│
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application entry point
│   ├── config.py            # Configuration settings
│   │
│   ├── api/
│   │   ├── __init__.py
│   │   ├── routes/
│   │   │   ├── __init__.py
│   │   │   ├── upload.py    # Video upload endpoint
│   │   │   └── analytics.py # Analytics endpoints
│   │   └── dependencies.py  # Shared dependencies
│   │
│   ├── core/
│   │   ├── __init__.py
│   │   ├── detector.py      # YOLO detection logic
│   │   └── video_processor.py # Video processing logic
│   │
│   ├── models/
│   │   ├── __init__.py
│   │   ├── database.py      # Database connection
│   │   └── detection.py     # Detection result models
│   │
│   └── schemas/
│       ├── __init__.py
│       └── detection.py     # Pydantic schemas
│
├── storage/
│   ├── uploads/             # Uploaded videos
│   └── processed/           # Processed videos with boxes
│
├── tests/
│   └── ...                  # Test files
│
├── requirements.txt         # Python dependencies
├── README.md               # Project documentation
└── .env                    # Environment variables
```

---

## 🗺️ Learning Roadmap

We will build this project in **10 phases**. Each phase builds on the previous one.

### Phase 1: Project Overview and Architecture ✓
*You are here!*
- Understand what we're building
- Learn the system architecture
- Set up the project structure

### Phase 2: FastAPI Fundamentals
- What is FastAPI and why use it?
- Creating your first endpoint
- Understanding request/response cycle
- Path operations and HTTP methods

### Phase 3: Video Upload Endpoint
- Handling file uploads in FastAPI
- Validating file types and sizes
- Saving files to disk
- Returning upload confirmations

### Phase 4: YOLO Integration
- What is YOLO and how does it work?
- Installing Ultralytics
- Loading a pre-trained model
- Running detection on a single image

### Phase 5: Frame Processing and Bounding Boxes
- Extracting frames from video with OpenCV
- Running YOLO on each frame
- Drawing bounding boxes
- Understanding detection results

### Phase 6: Generating Preview Video
- Reassembling frames into video
- Handling video codecs
- Optimizing for web playback
- Serving video files

### Phase 7: Storing Detection Results
- Designing the data model
- Setting up SQLite database
- Storing detection metadata
- Linking results to videos

### Phase 8: Fetching Analytics via API
- Designing analytics endpoints
- Aggregating detection data
- Filtering and pagination
- Response formatting

### Phase 9: Cleaning Up and Structuring
- Code organization best practices
- Error handling patterns
- Configuration management
- Adding logging

### Phase 10: Explaining to Recruiters
- Technical summary of the project
- Key talking points
- Common interview questions
- Portfolio presentation tips

---

## ⏱️ Estimated Time

| Phase | Estimated Time |
|-------|---------------|
| Phase 1 | 30 minutes |
| Phase 2 | 1-2 hours |
| Phase 3 | 1 hour |
| Phase 4 | 1-2 hours |
| Phase 5 | 2-3 hours |
| Phase 6 | 1-2 hours |
| Phase 7 | 1-2 hours |
| Phase 8 | 1-2 hours |
| Phase 9 | 1-2 hours |
| Phase 10 | 30 minutes |
| **Total** | **10-16 hours** |

---

## 🛠️ Prerequisites

Before starting, make sure you have:

- [ ] Python 3.9+ installed
- [ ] A code editor (VS Code recommended)
- [ ] Basic Python knowledge (functions, classes, modules)
- [ ] Command line familiarity
- [ ] Git installed (for version control)

---

## 📦 Technologies We'll Use

| Technology | Purpose | Why This Choice |
|------------|---------|-----------------|
| **FastAPI** | Web framework | Modern, fast, automatic docs, type hints |
| **Ultralytics YOLO** | Object detection | Easy to use, state-of-the-art accuracy |
| **OpenCV** | Video processing | Industry standard, well-documented |
| **SQLite** | Database | Simple setup, no server needed |
| **Pydantic** | Data validation | Comes with FastAPI, powerful validation |
| **uvicorn** | ASGI server | Fast, production-ready |

---

## ✅ Phase 1 Checklist

Before moving to Phase 2, make sure you can answer:

- [ ] What does this API do at a high level?
- [ ] What are the main components of the system?
- [ ] Why are we using FastAPI instead of Flask or Django?
- [ ] What is YOLO and what will we use it for?
- [ ] What is the flow of data through the system?

---

## 🧪 Exercise: Trace the Data Flow

**Task:** In your own words, write down what happens when:
1. A user uploads a video
2. The video is processed
3. Another user requests analytics

*Take 5 minutes to think through this before moving on.*

<details>
<summary>💡 Click to see the answer</summary>

**1. User uploads a video:**
- Client sends POST request with video file
- FastAPI receives and validates the file
- Video is saved to `storage/uploads/`
- A unique ID is generated for tracking
- Response confirms upload success

**2. Video is processed:**
- System reads video from storage
- OpenCV extracts each frame
- YOLO runs detection on each frame
- Bounding boxes are drawn on frames
- Frames are reassembled into new video
- Detection data (person count, timestamps) is saved to database
- Processed video saved to `storage/processed/`

**3. User requests analytics:**
- Client sends GET request to analytics endpoint
- Server queries database for detection results
- Data is aggregated (e.g., total people, timeline)
- JSON response is returned to client

</details>

---

## 🎯 Next Steps

Ready to continue? In **Phase 2**, we'll:
- Set up the project environment
- Create our first FastAPI application
- Learn the fundamentals you need for this project

**Type "continue" or "next" when you're ready for Phase 2!**

---

## 📝 Review Questions

1. What are the three main outputs of our Video Intelligence API?
2. Why is FastAPI a good choice for this project?
3. What role does OpenCV play in our system?
4. Where will uploaded videos be stored?
5. What database will we use and why?

<details>
<summary>💡 Answers</summary>

1. **Three outputs:** Processed video with bounding boxes, stored detection results, and analytics via API
2. **FastAPI benefits:** Fast performance, automatic API documentation, built-in validation, modern Python features
3. **OpenCV role:** Reading video files, extracting frames, drawing bounding boxes, writing output videos
4. **Video storage:** `storage/uploads/` for originals, `storage/processed/` for annotated videos
5. **Database:** SQLite - simple setup, no external server needed, good for development and small-scale production

</details>
