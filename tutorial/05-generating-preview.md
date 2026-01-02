# Phase 6: Generating Preview Video

## 🧠 What You'll Learn

- How video encoding works
- Using OpenCV VideoWriter
- Codec selection for web playback
- Optimizing output for different use cases

---

## 🧠 Concept: Video Encoding

Raw video frames are huge. A single 1080p frame is ~6MB. At 30fps, that's 180MB/second!

**Codecs compress video** to make files manageable:

```
┌─────────────────────────────────────────────────────────────────┐
│                      VIDEO COMPRESSION                           │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│   Raw Frames              Encoded Video                          │
│   ──────────              ─────────────                          │
│                                                                  │
│   ┌───┐┌───┐┌───┐         ┌─────────────────┐                   │
│   │ 6 ││ 6 ││ 6 │  ───▶   │     Codec       │  ───▶  output.mp4 │
│   │MB ││MB ││MB │         │   (H.264/VP9)   │       (much smaller)│
│   └───┘└───┘└───┘         └─────────────────┘                   │
│                                                                  │
│   180 MB/sec              ~5 MB/sec (36x smaller!)              │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### Common Codecs

| Codec | FourCC | Pros | Cons |
|-------|--------|------|------|
| **H.264** | `avc1` | Universal support | Licensing fees |
| **MPEG-4** | `mp4v` | Good compatibility | Larger files |
| **VP9** | `vp90` | Open source, good compression | Slower encoding |
| **XVID** | `XVID` | Fast encoding | Older format |

---

## 🛠️ Implementation: VideoWriter

```python
import cv2

# Define codec
fourcc = cv2.VideoWriter_fourcc(*'mp4v')

# Create writer
out = cv2.VideoWriter(
    'output.mp4',     # Output filename
    fourcc,           # Codec
    30.0,             # FPS (must match input)
    (1920, 1080)      # Resolution (width, height)
)

# Write frames in a loop
for frame in frames:
    out.write(frame)

# IMPORTANT: Release when done
out.release()
```

### FourCC Codes

FourCC is a 4-character code identifying the codec:

```python
# Different ways to specify
cv2.VideoWriter_fourcc(*'mp4v')  # Unpack string
cv2.VideoWriter_fourcc('m','p','4','v')  # Individual chars
```

---

## 🧠 Resolution and Aspect Ratio

The output must match the input video's dimensions:

```python
# Get input dimensions
width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
fps = cap.get(cv2.CAP_PROP_FPS)

# Use same dimensions for output
out = cv2.VideoWriter(
    output_path,
    fourcc,
    fps,
    (width, height)  # Must match!
)
```

---

## 🧠 Common Issues

### 1. Empty Output File
```python
# WRONG: Dimensions don't match frame size
out = cv2.VideoWriter('out.mp4', fourcc, 30, (640, 480))
frame = np.zeros((1080, 1920, 3))  # Different size!
out.write(frame)  # Silent failure

# RIGHT: Match dimensions
out = cv2.VideoWriter('out.mp4', fourcc, 30, (1920, 1080))
```

### 2. Codec Not Available
```python
# Check if writer opened successfully
if not out.isOpened():
    print("Error: Could not open video writer")
    # Try a different codec
    fourcc = cv2.VideoWriter_fourcc(*'XVID')
```

### 3. Forgetting to Release
```python
# ALWAYS release resources
try:
    # ... processing ...
finally:
    cap.release()
    out.release()
```

---

## 🛠️ Our Implementation

In `VideoProcessor.process_video()`:

```python
# Setup video writer
fourcc = cv2.VideoWriter_fourcc(*'mp4v')
out = cv2.VideoWriter(
    str(output_path),
    fourcc,
    info["fps"],
    (info["width"], info["height"])
)

try:
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        # Process frame...
        
        # Write to output
        out.write(frame)
        
finally:
    cap.release()
    out.release()
```

---

## ✅ Key Takeaways

1. **Codecs compress video** — Raw frames are too large
2. **Use `mp4v` for compatibility** — Works on most systems
3. **Match dimensions exactly** — Input and output must align
4. **Always release resources** — Use try/finally
5. **FPS must match** — Or video plays too fast/slow

---

## 📝 Review Questions

1. What is a codec and why is it needed?
2. What does FourCC stand for?
3. Why must output dimensions match input dimensions?
4. What happens if you forget to call `out.release()`?
5. How do you check if VideoWriter opened successfully?

<details>
<summary>💡 Answers</summary>

1. **Codec** = Coder/Decoder. Compresses video to reduce file size.
2. **Four Character Code** — Identifies the video codec
3. Frames won't write correctly; output will be empty or corrupted
4. File may be corrupted or incomplete; resources leak
5. Check `out.isOpened()` returns True

</details>
