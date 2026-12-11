import os
import sys
import importlib
import cv2
import numpy as np
import onnxruntime as ort

# =====================================================
# Import InsightFace
# =====================================================

try:
    FaceAnalysis = importlib.import_module("insightface.app").FaceAnalysis
except Exception:
    FaceAnalysis = importlib.import_module("insightface").FaceAnalysis


# =====================================================
# Hardware Detection
# =====================================================

providers = ort.get_available_providers()

if "CUDAExecutionProvider" in providers:
    ctx_id = 0
    hardware_status = "GPU Mode ✅ (CUDA)"
else:
    ctx_id = -1
    hardware_status = "CPU Mode"


# =====================================================
# Model Path
# =====================================================

if getattr(sys, "frozen", False):
    EXE_DIR = os.path.dirname(sys.executable)

    # EXE model location:
    # dist\gui\models\buffalo_l
    MODEL_ROOT = EXE_DIR

else:
    # Normal Python / VS Code model location
    MODEL_ROOT = r"C:\Users\ADMIN\.insightface"

MODEL_PATH = os.path.join(
    MODEL_ROOT,
    "models",
    "buffalo_l"
)

print("Frozen:", getattr(sys, "frozen", False))
print("MODEL_ROOT:", MODEL_ROOT)
print("MODEL_PATH:", MODEL_PATH)
print("MODEL EXISTS:", os.path.isdir(MODEL_PATH))

if not os.path.isdir(MODEL_PATH):
    raise FileNotFoundError(
        f"InsightFace model folder not found:\n{MODEL_PATH}"
    )


# =====================================================
# Initialize FaceAnalysis
# =====================================================

app = FaceAnalysis(
    name="buffalo_l",
    root=EXE_DIR if getattr(sys, "frozen", False) else r"C:\Users\ADMIN\.insightface"
)

app.prepare(
    ctx_id=ctx_id,
    det_size=(480,480)
)

# =====================================================
# Detect Faces
# =====================================================

def detect_faces(image_path):

    print("=" * 60)
    print("Loading image:", image_path)

    image = cv2.imread(image_path)

    if image is None:
        raise FileNotFoundError(image_path)

    print("Image Shape:", image.shape)

    faces = app.get(image)

    print("Faces Found:", len(faces))

    for i, face in enumerate(faces):
        print(f"Face {i+1}:", face.bbox)

    print("=" * 60)

    return image, faces


# =====================================================
# Crop Faces
# =====================================================

def crop_faces(image, faces):

    cropped = []

    h, w = image.shape[:2]

    for face in faces:

        x1, y1, x2, y2 = face.bbox.astype(int)

        padx = int((x2 - x1) * 0.30)
        pady = int((y2 - y1) * 0.30)

        x1 = max(0, x1 - padx)
        y1 = max(0, y1 - pady)
        x2 = min(w, x2 + padx)
        y2 = min(h, y2 + pady)

        cropped.append(image[y1:y2, x1:x2])

    return cropped


# =====================================================
# Compare Faces
# =====================================================

def compare_faces(face1, face2, threshold=0.55):

    emb1 = face1.embedding
    emb2 = face2.embedding

    similarity = np.dot(
        emb1,
        emb2
    ) / (
        np.linalg.norm(emb1) *
        np.linalg.norm(emb2)
    )

    similarity = float(similarity)

    return similarity >= threshold, similarity

# =====================================================
# Detect Faces From Frame
# =====================================================

def detect_faces_from_frame(frame):

    h, w = frame.shape[:2]

    max_width = 960

    if w > max_width:

        scale = max_width / w

        frame_small = cv2.resize(
            frame,
            None,
            fx=scale,
            fy=scale,
            interpolation=cv2.INTER_AREA
        )

    else:

        frame_small = frame


    faces = app.get(frame_small)

    return frame_small, faces