# Repository Guidelines

## Project Structure & Module Organization

This repository currently contains `PLAN.md`, which defines the MVP for a Vietnamese Receipt Extraction API. Until the codebase is scaffolded, treat `PLAN.md` as the source of truth. The planned structure is:

- `src/api/`: FastAPI app, routes, and Pydantic request/response schemas.
- `src/pipeline/`: image decoding, preprocessing, OCR orchestration, and response assembly.
- `src/models/ocr.py`: OCR engine interface and concrete OCR adapters.
- `src/extraction/`: receipt field parsing, normalization, confidence, and warnings.
- `src/core/`: configuration and structured application errors.
- `tests/`: API, pipeline, preprocessing, and extractor tests.
- `examples/`: sample receipt images and expected JSON outputs.
- `configs/`: upload limits, OCR settings, and runtime configuration.

## Build, Test, and Development Commands

The runnable project files are not scaffolded yet. Once implemented, use:

```bash
python -m venv .venv
pip install -r requirements.txt
uvicorn src.api.main:app --reload
pytest tests/ -v
streamlit run streamlit_app.py
docker build -t receipt-extraction-api .
```

`uvicorn` runs the API, `pytest` runs automated tests, `streamlit` starts the demo UI, and `docker build` checks container reproducibility.

## Coding Style & Naming Conventions

Use Python with type hints on public functions and pipeline boundaries. Keep FastAPI route handlers thin; validation and HTTP concerns belong in `src/api/`, while OCR, preprocessing, and extraction logic belong in separate modules. Use `snake_case` for files, functions, and variables; use `PascalCase` for classes and Pydantic models. Add Ruff formatting and linting through `pyproject.toml` when the project is scaffolded.

## Testing Guidelines

Use `pytest`. Tests must not require GPU access, large model downloads, or live OCR services. Mock the OCR engine for API and pipeline tests. Name tests by behavior, for example `test_extracts_total_from_vnd_amount()` and `test_predict_rejects_invalid_image()`.

## Commit & Pull Request Guidelines

Git history is not available from this workspace, so no existing commit convention can be confirmed. Use concise imperative messages such as `Implement health endpoint` or `Add receipt extractor tests`. Pull requests should include a summary, test results, linked issue when relevant, and screenshots for Streamlit or visible API response changes.

## Security & Configuration Tips

Validate image extension, MIME type, size, and decode failures before OCR. Do not commit real customer receipts, secrets, local `.venv/` contents, or large model weights. Keep OCR and upload settings in `configs/` or environment variables, not hard-coded in routes.
