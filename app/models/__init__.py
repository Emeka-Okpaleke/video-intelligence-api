# Database models package
from app.models.database import Base, engine, SessionLocal, get_db, init_db
from app.models.detection import Video, Detection, FrameDetection
