"""Lightweight image preprocessing before OCR."""

from __future__ import annotations

import cv2
import numpy as np
from PIL import Image


def pil_to_cv2(image: Image.Image) -> np.ndarray:
    rgb = np.array(image.convert("RGB"))
    return cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)


def _resize_if_needed(bgr: np.ndarray, max_side: int) -> np.ndarray:
    height, width = bgr.shape[:2]
    longest = max(height, width)
    if longest > max_side:
        scale = max_side / longest
        return cv2.resize(
            bgr,
            (int(width * scale), int(height * scale)),
            interpolation=cv2.INTER_AREA,
        )
    if longest < 1200:
        scale = 1200 / longest
        return cv2.resize(
            bgr,
            (int(width * scale), int(height * scale)),
            interpolation=cv2.INTER_CUBIC,
        )
    return bgr


def preprocess_variants(image: Image.Image) -> list[np.ndarray]:
    """Return multiple image variants to improve OCR on stylized cards."""
    bgr = _resize_if_needed(pil_to_cv2(image), max_side=2000)
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)

    variants = [
        bgr,
        gray,
        cv2.convertScaleAbs(gray, alpha=1.4, beta=15),
    ]
    return variants
