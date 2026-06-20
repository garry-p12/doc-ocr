"""Free local OCR using EasyOCR."""

from __future__ import annotations

import os

# Avoid OpenMP crash when conda numpy and pip torch both link libomp (macOS).
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")

from dataclasses import dataclass
from functools import lru_cache
from typing import BinaryIO

import easyocr
import numpy as np
from PIL import Image

from src.preprocess import preprocess_variants


@dataclass
class OcrLine:
    text: str
    confidence: float
    top: float
    height: float


@lru_cache(maxsize=1)
def _get_reader() -> easyocr.Reader:
    return easyocr.Reader(["en"], gpu=False, verbose=False)


def _bbox_metrics(bbox: list[list[float]]) -> tuple[float, float]:
    ys = [point[1] for point in bbox]
    return min(ys), max(ys) - min(ys)


def extract_text_lines(image: Image.Image) -> list[OcrLine]:
    reader = _get_reader()
    seen: dict[str, OcrLine] = {}

    for variant in preprocess_variants(image):
        results = reader.readtext(variant)
        for bbox, text, confidence in results:
            cleaned = text.strip()
            if not cleaned:
                continue
            top, height = _bbox_metrics(bbox)
            key = cleaned.lower()
            candidate = OcrLine(
                text=cleaned,
                confidence=float(confidence),
                top=top,
                height=height,
            )
            existing = seen.get(key)
            if existing is None or candidate.confidence > existing.confidence:
                seen[key] = candidate

    lines = list(seen.values())
    lines.sort(key=lambda line: (line.top, -line.height))
    return lines


def extract_from_upload(upload: BinaryIO) -> list[OcrLine]:
    image = Image.open(upload)
    return extract_text_lines(image)
