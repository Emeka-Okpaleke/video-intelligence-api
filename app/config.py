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

# YOLO settings
YOLO_MODEL = "yolov8n.pt"  # Options: yolov8n, yolov8s, yolov8m, yolov8l, yolov8x
CONFIDENCE_THRESHOLD = 0.5  # Minimum confidence for detections (0.0-1.0)
PERSON_CLASS_ID = 0  # COCO class ID for 'person'
