# IDP Engine

Intelligent Document Processing engine built with FastAPI.

## Prerequisites

- Python 3.12+
- Tesseract OCR
- Poppler

## Setup

```bash
# Create virtual environment
uv venv --python 3.12

# Activate
.venv\Scripts\activate

# Install dependencies
uv pip install -r requirements.txt

# Configure environment
cp .env .env.local  # or edit .env directly
```

## Run

```bash
uvicorn app.main:app --reload
```

## Docker

```bash
docker build -t idp-engine .
docker run -p 8000:8000 idp-engine