# PhishGuard

A lightweight phishing detection and education app built with Vite, React, TypeScript, shadcn-ui, and Tailwind CSS.

## Getting Started

Prerequisites:
- Node.js 18+ and npm

Optional (for local AI backend):
- Python 3.10+
- pip

Install dependencies and start the dev server:

```sh
npm install
npm run dev
```

Production build and preview:

```sh
npm run build
npm run preview
```

## Local AI Backend (FastAPI)

The scanner works locally without the API. To use the optional FastAPI service from the browser, CORS allows `http://127.0.0.1:8080` and `http://localhost:8080` by default. Set `CORS_ORIGINS` to a comma-separated list of trusted frontend origins when serving it elsewhere.

We include a simple training pipeline and analysis API.

### Setup
```sh
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
```

### Train a model
```sh
python train.py  # creates backend/model.joblib (and a tiny demo dataset if missing)
```

### Run the API
```sh
uvicorn app:app --host 127.0.0.1 --port 8000 --reload
```

Endpoints:
- GET /health
- POST /analyze { text, type: "url" | "email" }

### Use from the Frontend
- In the scanner, enable "Use local backend (FastAPI)"
- Keep the default URL `http://127.0.0.1:8000` or set your own
- Analyze as usual; results will come from the backend (optionally merged with AI if enabled)

## Features
- URL and email content scanner with heuristic indicators
- Risk scoring and actionable recommendations
- Educational content and safety tips
 - Optional OpenAI-based AI augmentation
 - Optional local FastAPI backend with trainable model

## Project Structure
- `src/pages` — Routes (`/`, `/learn-more`)
- `src/components` — UI sections and widgets
- `src/components/ui` — shadcn-ui primitives

## License
MIT
