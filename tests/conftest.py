from io import BytesIO

import cv2
import numpy as np
import pytest


@pytest.fixture
def sample_png_bytes() -> bytes:
    image = np.full((80, 240, 3), 255, dtype=np.uint8)
    cv2.putText(image, "WINMART", (10, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 2)
    ok, buffer = cv2.imencode(".png", image)
    assert ok
    return BytesIO(buffer).getvalue()
