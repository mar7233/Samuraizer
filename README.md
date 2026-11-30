# Samuraizer — Document Summarizer

A web app that turns long documents into short summaries. Upload a PDF or Word file and get the key sentences back in seconds.

[![Tests](https://github.com/mar7233/Samuraizer/actions/workflows/tests.yml/badge.svg)](https://github.com/mar7233/Samuraizer/actions/workflows/tests.yml)
![Flask](https://img.shields.io/badge/Flask-000000?logo=flask&logoColor=white)
![HTML](https://img.shields.io/badge/HTML5-E34F26?logo=html5&logoColor=white)
![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-06B6D4?logo=tailwindcss&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![NLTK](https://img.shields.io/badge/NLTK-154F5B)

## Screenshots

![Landing page](docs/screenshots/home.png)

| Login | Why us |
|---|---|
| ![Login page](docs/screenshots/login.png) | ![Why us page](docs/screenshots/why-us.png) |

## Features

- **PDF and DOCX support**: text is extracted with `PyPDF2` and `python-docx`
- **Extractive summarization**: sentences are ranked by word frequency and the top ones are returned in a single summary
- **Language-agnostic scoring**: no stopword filtering, so it works on English and Turkish text alike
- **Multi-page frontend**: landing, about, why-us, contact, login, register and summarize pages, built with Tailwind CSS

## How it works

```
Upload file ──► extract text (PyPDF2 / python-docx)
            ──► split into sentences (NLTK punkt)
            ──► score each sentence by word frequency (FreqDist)
            ──► return the top N sentences (heapq.nlargest)
```

## Run the web app

```bash
pip install -r requirements.txt
python app.py
```

Then open http://localhost:5000, go to **Summarize**, upload a PDF or DOCX and pick the summary length.

### API

```bash
curl -F "file=@report.pdf" -F "sentences=5" http://localhost:5000/api/summarize
```

```json
{ "filename": "report.pdf", "sentences": 5, "summary": "..." }
```

Errors come back as `{"error": "..."}` with status 400 (bad input), 413 (file over 10 MB) or 422 (unreadable document).

### Command line

```bash
python summarize_file.py path/to/document.pdf 5
```

### Tests

```bash
pip install pytest
pytest -q
```

Tests run automatically on every push with GitHub Actions.

### Deploy

The app runs on any Python host. For example on Render: build command `pip install -r requirements.txt`, start command `gunicorn app:app`.

## Project structure

| File | Purpose |
|---|---|
| `index.html` | Landing page |
| `summarize.html` | Upload page |
| `login.html`, `register.html` | Account pages |
| `about.html`, `why-us.html`, `contact.html` | Info pages |
| `app.py` | Flask server: serves the pages and the `/api/summarize` endpoint |
| `summarize_file.py` | Text extraction and summarization engine |
| `tests/` | Pytest tests for the summarizer and the API |

## Roadmap

- [x] Flask backend that connects the upload page to the summarizer
- [ ] User accounts (login and register pages are UI only for now)
- [ ] Audio (MP3) summarization with speech-to-text
- [ ] Abstractive summaries with a transformer model

---

Made by Mariam Abdelghanie and [Mariam Mahmoud](https://github.com/mar7233)
