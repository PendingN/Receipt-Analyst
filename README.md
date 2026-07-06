# Vietnamese Receipt Extraction API

FastAPI MVP for extracting key fields from Vietnamese receipt images. The service accepts a `jpg`, `jpeg`, or `png` receipt, runs image validation/preprocessing, sends the image through an OCR engine, and returns structured JSON with merchant, date, total amount, currency, raw OCR text, confidence, and warnings.

This repository is intentionally scoped as an MVP. It is designed for local development, tests with mocked OCR, a Streamlit demo, and Docker packaging.

## Architecture

```text
[Streamlit Demo]
      |
      v
[FastAPI Backend]
      |
      v
[Validation + Image Decode]
      |
      v
[Preprocessing]
      |
      v
[OCR Engine]
      |
      v
[Receipt Extractor]
      |
      v
[Structured JSON Response]
```

Planned module boundaries:

- `src/api/`: FastAPI app, routes, and schemas.
- `src/pipeline/`: image decode, preprocessing, OCR orchestration, and response assembly.
- `src/models/ocr.py`: OCR interface and concrete adapters.
- `src/extraction/`: receipt field parsing, normalization, confidence, and warnings.
- `src/core/`: configuration and structured errors.
- `configs/`: runtime configuration.
- `examples/`: sample receipts and expected JSON outputs.

## Setup

Use Python 3.10+.

```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

On macOS/Linux:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

The MVP should keep OCR behind an interface. Unit and API tests should use mocked OCR and must not require GPU access, large model downloads, or live OCR services.

## Run The API

```bash
uvicorn src.api.main:app --reload
```

Health check:

```bash
curl http://localhost:8000/health
```

Expected response:

```json
{"status":"ok"}
```

## Predict Example

Send a receipt image to `/predict`:

```bash
curl -X POST http://localhost:8000/predict ^
  -F "file=@examples/sample_receipt_01.jpg"
```

On macOS/Linux:

```bash
curl -X POST http://localhost:8000/predict \
  -F "file=@examples/sample_receipt_01.jpg"
```

Example response:

```json
{
  "document_type": "receipt",
  "merchant": "WINMART",
  "date": "2026-07-04",
  "total_amount": 185000,
  "currency": "VND",
  "raw_text": "WINMART\nNgay: 04/07/2026\nTong cong: 185.000 VND",
  "confidence": {
    "ocr": 0.87,
    "extraction": 1.0
  },
  "warnings": []
}
```

See `examples/sample_output_01.json` for the same response as a file.

## Run Tests

```bash
pytest tests/ -v
```

Expected test coverage for the MVP:

- Receipt extraction rules for date, total amount, currency, merchant, and missing fields.
- API tests for `/health`, `/predict`, invalid images, and unsupported extensions.
- Pipeline tests using a mock OCR engine.

## Run Streamlit Demo

Start the API first:

```bash
uvicorn src.api.main:app --reload
```

Then start Streamlit in another terminal:

```bash
streamlit run streamlit_app.py
```

The demo should upload a receipt image, display the original image, call the local API, and show raw OCR text, extracted JSON, and processing time.

## Docker

Build the image:

```bash
docker build -t receipt-extraction-api .
```

Run the API container:

```bash
docker run --rm -p 8000:8000 receipt-extraction-api
```

The container starts:

```bash
uvicorn src.api.main:app --host 0.0.0.0 --port 8000
```

Check the running container:

```bash
curl http://localhost:8000/health
```

## Configuration

Default runtime settings live in `configs/app_config.yaml`:

- Upload extension, MIME type, and size limits.
- Image preprocessing size and threshold settings.
- OCR engine selection.
- Response confidence defaults.

Environment-specific values can be added later, but upload and OCR behavior should not be hard-coded directly in route handlers.

## MVP Limitations

- No receipt item table extraction.
- No YOLO/layout detection.
- No model fine-tuning or ONNX export.
- No production latency benchmark yet.
- No rate limiting, background worker, Prometheus, or Grafana.
- OCR quality depends heavily on image clarity, lighting, rotation, and selected OCR engine.
- Rule-based extraction may miss unusual receipt formats; missing fields should return `null` plus warnings instead of crashing.
# Receipt-Analyst
