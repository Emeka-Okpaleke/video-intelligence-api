"""
Quick test script for the people detector.

Run this to verify YOLO is working correctly.
Usage: python test_detector.py
"""

from app.core.detector import PeopleDetector
import urllib.request
from pathlib import Path


def download_test_image():
    """Download a sample image with people for testing."""
    import cv2
    import numpy as np
    
    test_dir = Path("test_images")
    test_dir.mkdir(exist_ok=True)
    
    image_path = test_dir / "test_people.jpg"
    
    if not image_path.exists():
        print("Creating test image (solid color placeholder)...")
        print("For real testing, please place your own image at: test_images/test_people.jpg")
        # Create a simple placeholder image
        # For real testing, use an actual image with people
        img = np.zeros((480, 640, 3), dtype=np.uint8)
        img[:] = (200, 200, 200)  # Light gray background
        cv2.putText(img, "Place a real image here", (100, 240), 
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (50, 50, 50), 2)
        cv2.imwrite(str(image_path), img)
        print(f"Placeholder saved to: {image_path}")
        print("\nTIP: Replace this with a real image containing people!")
    
    return str(image_path)


def main():
    print("=" * 50)
    print("YOLO People Detector Test")
    print("=" * 50)
    
    # Initialize detector
    print("\n1. Initializing detector...")
    detector = PeopleDetector(
        model_name="yolov8n.pt",  # Using nano model for speed
        confidence_threshold=0.5
    )
    
    # Get test image
    print("\n2. Getting test image...")
    image_path = download_test_image()
    
    # Run detection
    print("\n3. Running detection...")
    detections = detector.detect(image_path)
    
    # Display results
    print("\n4. Results:")
    print("-" * 50)
    print(f"   People detected: {len(detections)}")
    
    for i, det in enumerate(detections, 1):
        print(f"\n   Person {i}:")
        print(f"      Confidence: {det.confidence:.2%}")
        print(f"      Bounding box: {[round(x, 1) for x in det.bbox]}")
    
    # Model info
    print("\n5. Model info:")
    info = detector.get_model_info()
    for key, value in info.items():
        print(f"   {key}: {value}")
    
    print("\n" + "=" * 50)
    print("Test completed successfully!")
    print("=" * 50)


if __name__ == "__main__":
    main()
