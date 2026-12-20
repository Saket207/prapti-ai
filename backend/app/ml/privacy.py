"""
Hide private details before a photo becomes public.

Faces: YuNet. Text: PP-OCR text detector. Both run on the CPU through OpenCV.
Every face is hidden. Text is hidden on cards, wallets, phones and notebooks, and on any photo
with a lot of text. A brand name on a bottle stays, because it helps the owner.
On ID cards, barcodes and QR codes are hidden too, because they can hold a student number.

If this step fails, we raise an error. The original photo must never become public by mistake.
"""

import logging
import threading
from pathlib import Path
from typing import List, Optional, Tuple

import cv2
import numpy as np

from app.ml.embeddings import open_photo

logger = logging.getLogger("prapti-privacy")

_MODELS = Path(__file__).with_name("models")
_MAX_SIDE = 1280
_TEXT_TYPES = {"id_card", "wallet", "phone", "notebook"}
_MANY_LINES = 4
_lock = threading.Lock()  # OpenCV networks are not thread-safe
_face_net = _text_net = None


def _nets():
    global _face_net, _text_net
    if _face_net is None:
        # Read the files in Python, because OpenCV cannot open a path with non-English letters on Windows.
        face = np.frombuffer((_MODELS / "face_yunet.onnx").read_bytes(), np.uint8)
        _face_net = cv2.FaceDetectorYN.create("onnx", face, np.empty(0, np.uint8), (320, 320), 0.6)
        net = cv2.dnn.readNetFromONNX(np.frombuffer((_MODELS / "text_ppocr.onnx").read_bytes(), np.uint8))
        _text_net = cv2.dnn.TextDetectionModel_DB(net)
        _text_net.setBinaryThreshold(0.3).setPolygonThreshold(0.5).setMaxCandidates(200).setUnclipRatio(2.0)
    return _face_net, _text_net


def find_faces(image: np.ndarray) -> List[Tuple[int, int, int, int]]:
    with _lock:
        net, _ = _nets()
        net.setInputSize((image.shape[1], image.shape[0]))
        _, faces = net.detect(image)
    return [] if faces is None else [tuple(int(v) for v in f[:4]) for f in faces]


def find_text(image: np.ndarray) -> List[np.ndarray]:
    h, w = image.shape[:2]
    scale = min(1.0, 1184 / max(h, w))
    size = tuple(max(32, int(round(v * scale / 32)) * 32) for v in (w, h))
    with _lock:
        _, net = _nets()
        net.setInputParams(1 / 255.0, size, (122.68, 116.67, 104.0))
        boxes, _ = net.detect(cv2.resize(image, size))
    return [(np.array(b, np.float32) * (w / size[0], h / size[1])).astype(np.int32) for b in boxes]


def find_codes(image: np.ndarray) -> List[np.ndarray]:
    """Barcodes and QR codes. A barcode is an area with many strong lines in one direction."""
    boxes: List[np.ndarray] = []
    with _lock:
        for detector in (cv2.QRCodeDetector(), cv2.barcode.BarcodeDetector()):
            found, points = detector.detect(image)
            if found and points is not None:
                boxes += [np.array(p, np.int32).reshape(-1, 2) for p in points]
    return boxes


def hide_private_details(image_bytes: bytes, category: Optional[str] = None, quality: int = 86) -> Tuple[bytes, int, int]:
    """Returns the safe photo, the number of faces hidden and the number of text lines hidden."""
    image = cv2.cvtColor(np.array(open_photo(image_bytes)), cv2.COLOR_RGB2BGR)
    h, w = image.shape[:2]
    scale = _MAX_SIDE / max(h, w)
    if scale < 1:
        image = cv2.resize(image, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_AREA)
        h, w = image.shape[:2]

    mask = np.zeros((h, w), np.uint8)
    faces = find_faces(image)
    for x, y, fw, fh in faces:
        cv2.ellipse(mask, (x + fw // 2, y + fh // 2), (int(fw * 0.75), int(fh * 0.75)), 0, 0, 360, 255, -1)

    lines = find_text(image)
    if not (category in _TEXT_TYPES or faces or len(lines) >= _MANY_LINES):
        lines = []
    for box in lines:
        cv2.fillPoly(mask, [box], 255)
    for box in find_codes(image) if category == "id_card" else []:
        cv2.fillPoly(mask, [box], 255)

    if mask.any():
        # Large squares first, then a blur. A light blur alone can sometimes be undone.
        mask = cv2.dilate(mask, np.ones((9, 9), np.uint8))
        block = max(14, max(h, w) // 45)
        small = cv2.resize(image, (max(1, w // block), max(1, h // block)), interpolation=cv2.INTER_AREA)
        hidden = cv2.GaussianBlur(cv2.resize(small, (w, h), interpolation=cv2.INTER_LINEAR), (0, 0), block / 2)
        soft = cv2.GaussianBlur(mask, (0, 0), 2)[..., None].astype(np.float32) / 255
        soft[mask > 0] = 1
        image = (hidden * soft + image * (1 - soft)).astype(np.uint8)

    done, data = cv2.imencode(".jpg", image, [int(cv2.IMWRITE_JPEG_QUALITY), quality])
    if not done:
        raise RuntimeError("Could not save the safe photo.")
    return data.tobytes(), len(faces), len(lines)
