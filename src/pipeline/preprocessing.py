import cv2
import numpy as np


def preprocess_image(
    image: np.ndarray,
    max_dimension: int = 1600,
    apply_threshold: bool = True,
) -> np.ndarray:
    height, width = image.shape[:2]
    largest_side = max(height, width)

    if largest_side > max_dimension:
        scale = max_dimension / largest_side
        image = cv2.resize(
            image,
            (int(width * scale), int(height * scale)),
            interpolation=cv2.INTER_AREA,
        )

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    if not apply_threshold:
        return gray

    return cv2.adaptiveThreshold(
        gray,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        31,
        11,
    )
