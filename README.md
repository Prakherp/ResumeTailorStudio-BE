# Resume Tailoring Studio (1-Page & ATS-Locked)

A Python (FastAPI + Playwright + PyMuPDF) and React (Vite + TypeScript) application for tailoring your resume to different job descriptions while keeping **formatting, fonts, margins, hyperlinks, and 1-page fit** locked.

## Features
- **Locked A4 Template (`backend/templates/resume.html`)**: Matches `PrakherPandey_Resume_V9-6.pdf` (`Times New Roman`, A4 `595.28pt × 841.89pt`, exact margins, section rules, inline `**bold**` spans, and clickable hyperlinks).
- **1-Page Guardrail**: Live browser DOM line-count & bottom-margin guide + server-side `PyMuPDF` page-count verification (`Export PDF` is gated on fitting 1 page).
- **Master + Tailored Variants**: Canonical `backend/data/master.json` plus saved JD variants in `backend/data/variants/`.
- **Paste & Diff External Edits**: Paste externally tailored Summary, Experience/Project bullets, Skills, or JSON with a word-level diff preview before applying.
- **Deterministic ATS & JD Checker (No LLM)**: Extracts exact PDF reading-order text, verifies clickable hyperlinks, flags formatting lint issues, and scores JD keyword coverage.

## Run Locally

### 1. Backend (FastAPI)
```bash
cd backend
.venv/bin/uvicorn app.main:app --reload --port 8000
```

### 2. Frontend (React + Vite)
```bash
cd frontend
npm run dev
```


