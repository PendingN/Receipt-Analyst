from dataclasses import dataclass


@dataclass
class AppError(Exception):
    code: str
    message: str
    status_code: int = 400


class InvalidImageError(AppError):
    def __init__(self, message: str = "Uploaded file is not a valid image.") -> None:
        super().__init__("INVALID_IMAGE", message, 400)


class UnsupportedFileTypeError(AppError):
    def __init__(self, message: str = "Only jpg, jpeg, and png images are supported.") -> None:
        super().__init__("UNSUPPORTED_FILE_TYPE", message, 415)


class FileTooLargeError(AppError):
    def __init__(self, message: str = "Uploaded file exceeds the configured size limit.") -> None:
        super().__init__("FILE_TOO_LARGE", message, 413)


class OCRFailureError(AppError):
    def __init__(self, message: str = "OCR processing failed.") -> None:
        super().__init__("OCR_FAILURE", message, 500)


def error_payload(error: AppError) -> dict[str, dict[str, str]]:
    return {"error": {"code": error.code, "message": error.message}}
