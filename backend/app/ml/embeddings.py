"""
Photo and text embeddings.

Model: CLIP ViT-B/32 trained on LAION-2B. It gives 512 numbers for a photo or a sentence, the same
size as before, so the database does not change. `evaluation/` shows why this model was chosen.
"""

import io
import json
import logging
import threading
from typing import Any, List, Optional, Sequence

import numpy as np
from PIL import Image, ImageOps

logger = logging.getLogger("prapti-embeddings")

MODEL_NAME = "laion/CLIP-ViT-B-32-laion2B-s34B-b79K"
EMBEDDING_SIZE = 512

_lock = threading.Lock()
_model = _tokenizer = _processor = None


def _load():
    """Load the model once. The first call downloads it (about 600 MB)."""
    global _model, _tokenizer, _processor
    with _lock:
        if _model is None:
            from transformers import AutoImageProcessor, CLIPModel, CLIPTokenizer

            logger.info("Loading %s", MODEL_NAME)
            _tokenizer = CLIPTokenizer.from_pretrained(MODEL_NAME)
            _processor = AutoImageProcessor.from_pretrained(MODEL_NAME)
            _model = CLIPModel.from_pretrained(MODEL_NAME).eval()
    return _model, _tokenizer, _processor


def _normalised(output: Any) -> np.ndarray:
    vectors = getattr(output, "pooler_output", output).numpy()
    return vectors / np.linalg.norm(vectors, axis=1, keepdims=True)


def open_photo(image_bytes: bytes) -> Image.Image:
    """Open a photo and turn it the right way up. Phones save the rotation in the file."""
    return ImageOps.exif_transpose(Image.open(io.BytesIO(image_bytes))).convert("RGB")


def embed_photos(photos: Sequence[Image.Image]) -> np.ndarray:
    import torch

    model, _, processor = _load()
    with torch.no_grad():
        return _normalised(model.get_image_features(**processor(images=list(photos), return_tensors="pt")))


def embed_texts(texts: Sequence[str]) -> np.ndarray:
    import torch

    model, tokenizer, _ = _load()
    with torch.no_grad():
        tokens = tokenizer(list(texts), padding=True, truncation=True, return_tensors="pt")
        return _normalised(model.get_text_features(**tokens))


def embed_descriptions(descriptions: Sequence[str]) -> np.ndarray:
    """The model learned from photo captions, so we write a description like a caption."""
    return embed_texts([f"a photo of {d.strip()}" for d in descriptions])


def generate_image_embedding(image_bytes: bytes) -> Optional[List[float]]:
    if not image_bytes:
        return None
    return [float(x) for x in embed_photos([open_photo(image_bytes)])[0]]


def generate_text_embedding(text: Optional[str]) -> Optional[List[float]]:
    if not text or not text.strip():
        return None
    return [float(x) for x in embed_descriptions([text])[0]]


def to_vector(value: Any) -> Optional[np.ndarray]:
    """Read a vector from a list or from the text form that pgvector returns."""
    if value is None:
        return None
    if isinstance(value, str):
        value = json.loads(value)
    vector = np.asarray(value, dtype=np.float32)
    length = float(np.linalg.norm(vector))
    return vector / length if vector.size == EMBEDDING_SIZE and length > 0 else None
