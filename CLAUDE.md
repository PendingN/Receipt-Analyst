# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

Behavioral guidelines to reduce common LLM coding mistakes. Merge with project-specific instructions as needed.

**Tradeoff:** These guidelines bias toward caution over speed. For trivial tasks, use judgment.

## 1. Think Before Coding

**Don't assume. Don't hide confusion. Surface tradeoffs.**

Before implementing:
- State your assumptions explicitly. If uncertain, ask.
- If multiple interpretations exist, present them - don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop. Name what's confusing. Ask.

## 2. Simplicity First

**Minimum code that solves the problem. Nothing speculative.**

- No features beyond what was asked.
- No abstractions for single-use code.
- No "flexibility" or "configurability" that wasn't requested.
- No error handling for impossible scenarios.
- If you write 200 lines and it could be 50, rewrite it.

Ask yourself: "Would a senior engineer say this is overcomplicated?" If yes, simplify.

## 3. Surgical Changes

**Touch only what you must. Clean up only your own mess.**

When editing existing code:
- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- If you notice unrelated dead code, mention it - don't delete it.

When your changes create orphans:
- Remove imports/variables/functions that YOUR changes made unused.
- Don't remove pre-existing dead code unless asked.

The test: Every changed line should trace directly to the user's request.

## 4. Goal-Driven Execution

**Define success criteria. Loop until verified.**

Transform tasks into verifiable goals:
- "Add validation" → "Write tests for invalid inputs, then make them pass"
- "Fix the bug" → "Write a test that reproduces it, then make it pass"
- "Refactor X" → "Ensure tests pass before and after"

For multi-step tasks, state a brief plan:
```
1. [Step] → verify: [check]
2. [Step] → verify: [check]
3. [Step] → verify: [check]
```

Strong success criteria let you loop independently. Weak criteria ("make it work") require constant clarification.

---

**These guidelines are working if:** fewer unnecessary changes in diffs, fewer rewrites due to overcomplication, and clarifying questions come before implementation rather than after mistakes.

---

## Project: Vietnamese Receipt Extraction API

FastAPI service that accepts a receipt image (jpg/jpeg/png), runs OCR, and returns structured JSON. Tests use mocked OCR only — no GPU, no live OCR services.

### Dev commands

```bash
# Install
python -m venv .venv && .venv\Scripts\activate  # Windows
source .venv/bin/activate                        # macOS/Linux
pip install -r requirements.txt

# Run API
uvicorn src.api.main:app --reload

# Run Streamlit demo (requires API running in another terminal)
streamlit run streamlit_app.py

# Tests
pytest tests/ -v
pytest tests/test_extractor.py -v          # single file

# Lint
ruff check src/ tests/
ruff format src/ tests/
```

### Request flow

```
POST /predict (file upload)
  → validate_upload()         src/utils/image_io.py   — size, extension, MIME
  → decode_image()            src/utils/image_io.py   — OpenCV decode to ndarray
  → preprocess_image()        src/pipeline/preprocessing.py — resize, grayscale, optional threshold
  → OCREngine.extract_text()  src/models/ocr.py       — Protocol; default: MockOCREngine
  → extract_receipt()         src/extraction/receipt_extractor.py — regex rules → ReceiptExtraction
  → ReceiptResponse           src/api/schemas.py      — Pydantic response model
```

### Architecture invariants

- **OCR is behind a Protocol** (`OCREngine` in `src/models/ocr.py`). Tests inject `MockOCREngine`; real adapters (Tesseract, cloud OCR, etc.) implement the same interface. Never call an OCR library directly from routes or pipeline.
- **Config loaded once via `@lru_cache`** (`get_settings()` in `src/core/config.py`). Reads `configs/app_config.yaml`; falls back to `Settings()` defaults if the file is absent. Do not hard-code upload/preprocessing values in route handlers.
- **All domain errors extend `AppError`** (`src/core/errors.py`). The global exception handler in `src/api/main.py` maps them to HTTP responses. Add new error types there, not inline in routes.
- **Extraction is purely rule-based** (`src/extraction/receipt_extractor.py`). Missing fields return `None` + a warning string rather than raising. `ReceiptExtractor.extract()` is the only public entry point; internal helpers are module-private.
- **`ReceiptPipeline` is the orchestrator** (`src/pipeline/pipeline.py`). Routes instantiate it per-request (stateless). The Streamlit app calls the API over HTTP — it does not import pipeline code directly.

### Config keys (`configs/app_config.yaml`)

| YAML key | `Settings` field | default |
|---|---|---|
| `upload.max_file_size_mb` | `max_upload_size_bytes` | 5 MB |
| `upload.allowed_extensions` | `allowed_extensions` | jpg, jpeg, png |
| `upload.allowed_mime_types` | `allowed_mime_types` | image/jpeg, image/png |
| `preprocessing.max_dimension_px` | `max_image_dimension` | 1600 |
| `preprocessing.apply_threshold` | `apply_threshold` | true |

### Linter config

Ruff: line-length 100, rules E/F/I/UP/B, target Python 3.10+. Configured in `pyproject.toml`.

### Docker

```bash
docker build -t receipt-extraction-api .
docker run --rm -p 8000:8000 receipt-extraction-api
```
