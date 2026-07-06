from pathlib import Path

import cv2
import numpy as np

from src.core.config import Settings
from src.core.errors import FileTooLargeError, InvalidImageError, UnsupportedFileTypeError


def validate_upload(
    filename: str | None,
    content_type: str | None,
    data: bytes,
    settings: Settings,
) -> None:
    if len(data) > settings.max_upload_size_bytes:
        raise FileTooLargeError()

    suffix = Path(filename or "").suffix.lower().lstrip(".")
    if suffix not in settings.allowed_extensions:
        raise UnsupportedFileTypeError()

    if content_type and content_type not in settings.allowed_mime_types:
        raise UnsupportedFileTypeError(f"Unsupported MIME type: {content_type}.")


def decode_image(data: bytes) -> np.ndarray:
    buffer = np.frombuffer(data, dtype=np.uint8)
    image = cv2.imdecode(buffer, cv2.IMREAD_COLOR)
    if image is None:
        raise InvalidImageError()
    return image
