from functools import lru_cache
from pathlib import Path

import yaml
from pydantic import BaseModel


class Settings(BaseModel):
    max_upload_size_bytes: int = 5 * 1024 * 1024
    allowed_extensions: set[str] = {"jpg", "jpeg", "png"}
    allowed_mime_types: set[str] = {"image/jpeg", "image/png"}
    max_image_dimension: int = 1600
    apply_threshold: bool = True


@lru_cache
def get_settings() -> Settings:
    config_path = Path("configs/app_config.yaml")
    if not config_path.exists():
        return Settings()

    with config_path.open("r", encoding="utf-8") as fh:
        data = yaml.safe_load(fh) or {}

    upload = data.get("upload", {})
    preprocessing = data.get("preprocessing", {})
    return Settings(
        max_upload_size_bytes=int(upload.get("max_file_size_mb", 5)) * 1024 * 1024,
        allowed_extensions={
            str(value).lower().lstrip(".")
            for value in upload.get("allowed_extensions", ["jpg", "jpeg", "png"])
        },
        allowed_mime_types=set(upload.get("allowed_mime_types", ["image/jpeg", "image/png"])),
        max_image_dimension=int(preprocessing.get("max_dimension_px", 1600)),
        apply_threshold=bool(preprocessing.get("apply_threshold", True)),
    )
