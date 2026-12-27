# 🚀 CareerCopilotAI

> **An AI-powered career copilot that analyzes your resume, identifies skill gaps, and helps you prepare for your target role.**

[![Authentication](https://img.shields.io/badge/Authentication-Complete-brightgreen)](https://github.com/SREELAKSHMI079/CareerCopilotAI)
[![Resume Processing](https://img.shields.io/badge/Resume%20Processing-Complete-brightgreen)](https://github.com/SREELAKSHMI079/CareerCopilotAI)
[![Skill Gap Analysis](https://img.shields.io/badge/Skill%20Gap%20Analysis-Complete-brightgreen)](https://github.com/SREELAKSHMI079/CareerCopilotAI)
[![AI Analysis](https://img.shields.io/badge/AI%20Analysis-Complete-brightgreen)](https://github.com/SREELAKSHMI079/CareerCopilotAI)
[![RAG](https://img.shields.io/badge/RAG-Complete-brightgreen)](https://github.com/SREELAKSHMI079/CareerCopilotAI)
[![Career Guidance](https://img.shields.io/badge/Career%20Guidance-Complete-brightgreen)](https://github.com/SREELAKSHMI079/CareerCopilotAI)
[![Job Matching](https://img.shields.io/badge/Job%20Matching-Complete-brightgreen)](https://github.com/SREELAKSHMI079/CareerCopilotAI)
[![Interview Coach](https://img.shields.io/badge/Interview%20Coach-Planned-lightgrey)](https://github.com/SREELAKSHMI079/CareerCopilotAI)
[![Frontend](https://img.shields.io/badge/Frontend-Complete-brightgreen)](https://github.com/SREELAKSHMI079/CareerCopilotAI)
[![Deployment](https://img.shields.io/badge/Deployment-Prepared-blue)](https://github.com/SREELAKSHMI079/CareerCopilotAI)

---

## 🎯 What is CareerCopilotAI?

CareerCopilotAI is being built as a personal AI career assistant.

It takes your:

**Resume + Target Role**

and turns them into:

**Skill Analysis → Skill Gaps → AI Insights → Personalized Career Guidance**

The long-term goal is to evolve it into a complete career intelligence platform that can help with **job matching, learning roadmaps, resume optimization, interview preparation, and career planning.**

---

## ✨ Features

### 🔐 Authentication
- User registration
- Secure password hashing
- JWT authentication
- OAuth2
- Protected endpoints
- User-specific data access

### 📄 Resume Processing
- PDF resume upload
- PDF text extraction
- Resume storage in PostgreSQL
- Multiple resumes per user
- Resume ownership validation

### 🎯 Resume & Skill Analysis
- Target-role based analysis
- Role-specific skill requirements
- Resume skill detection
- Missing skill detection
- Skill-gap recommendations
- Whole-word skill matching, including names like C++ and C#

### 🤖 AI Resume Analysis
Powered by **Google Gemini**.

Provides:
- Candidate profile summary
- Relevant strengths
- Areas for improvement
- Role-specific feedback
- Resume improvement suggestions

If Gemini fails or takes too long, the app shows a clear error. It never shows placeholder analysis.

### 💼 Job Matching
- Skill extraction from a resume and a job description
- Required and preferred skill comparison
- Match score, with required skills weighted more heavily
- Learning guidance for up to 3 missing skills

### 🧠 RAG-Powered Career Guidance
CareerCopilotAI uses **Retrieval-Augmented Generation** to provide knowledge-grounded guidance for missing skills.

Only knowledge about the requested skill is used. If the knowledge base has nothing on a skill, the app labels the result as general AI guidance.

```text
Resume
   ↓
Skill Gap Analysis
   ↓
Missing Skills
   ↓
Semantic Retrieval
   ↓
Qdrant
   ↓
Relevant Career Knowledge
   ↓
Gemini
   ↓
Personalized Guidance
```
### 🔎 RAG Pipeline

```text
Career Knowledge
      ↓
Chunking
      ↓
MiniLM model (ONNX Runtime)
      ↓
Embeddings
      ↓
Qdrant
      ↓
Semantic Search
      ↓
Gemini
      ↓
Career Guidance
```
## 🛠️ Tech Stack

| Category            | Technologies                  |
|---------------------|-------------------------------|
| Backend             | Python, FastAPI               |
| Frontend            | React, TypeScript, Vite, Tailwind CSS |
| Database            | PostgreSQL (SQLite for local use), SQLAlchemy |
| Authentication      | JWT, OAuth2, Passlib, bcrypt  |
| AI                  | Google Gemini                 |
| RAG                 | ONNX Runtime, Qdrant          |
| Embeddings          | `all-MiniLM-L6-v2`            |
| Document Processing | PyPDF                         |
| Development         | Git, GitHub, Uvicorn          |

## 🏗️ Current Architecture

```text
                         CareerCopilotAI
                                │
                                ▼
                           FastAPI
                                │
              ┌─────────────────┼─────────────────┐
              │                 │                 │
              ▼                 ▼                 ▼
       Authentication      Resume Processing   PostgreSQL
                                │
                                ▼
                         Skill Analysis
                                │
                                ▼
                          Skill Gaps
                                │
                    ┌───────────┴───────────┐
                    ▼                       ▼
                   RAG                  Gemini AI
                    │                       │
                    ▼                       │
                 Qdrant                     │
                    │                       │
                    └───────────┬───────────┘
                                ▼
                       Career Guidance
```

## 📂 Project Structure

```text
CareerCopilotAI/
│
├── main.py                  # API endpoints
├── models.py                # Database tables
├── schemas.py               # Request validation
├── database.py              # Database connection
├── auth.py                  # Passwords and login tokens
├── gemini_client.py         # Gemini settings, timeouts and errors
├── ai_service.py            # Resume analysis
├── resume_skill_service.py  # Skills from a resume
├── jd_service.py            # Skills from a job description
├── job_matching.py          # Skill comparison
├── job_score.py             # Match score
├── role_skills.py           # Skills expected for each role
│
├── rag/
│   ├── documents/career_skills.txt   # Knowledge base
│   ├── chunking.py
│   ├── embeddings.py
│   ├── vector_store.py      # Builds the Qdrant index
│   ├── retrieve.py
│   ├── rag_service.py       # Skill guidance
│   └── generate.py          # Command-line demo
│
├── frontend/                # React app
├── tests/                   # Backend tests (Gemini is mocked)
├── .env.example
└── frontend/.env.example
```
## 🔌 API

### Authentication

```text
POST /register
POST /login
GET  /me
```

### Resume

```text
POST /resume/upload
GET  /resumes
POST /resume/analyze/{resume_id}
```

### Jobs

```text
POST /job/analyze
```

Interactive API documentation is at `/docs` when the backend is running.

The resume analysis endpoint currently combines:

```text
Resume Processing
       +
Skill Matching
       +
Skill Gap Analysis
       +
RAG Guidance
       +
Gemini AI Analysis
```
## 💻 Run Locally

You need Python 3.11, Node.js 22.12 or newer, and a [Gemini API key](https://aistudio.google.com/apikey).

**1. Backend setup** (from the project folder)

```bash
python3.11 -m venv venv
venv/bin/pip install -r requirements.txt
cp -n .env.example .env
```

Fill in `SECRET_KEY` and `GEMINI_API_KEY` in `.env`. The example uses a local SQLite database.

**2. Start the backend**

```bash
venv/bin/uvicorn main:app --reload
```

The first guidance request downloads the embedding model (about 90 MB) and builds the Qdrant index if they are missing. To do this in advance, run `venv/bin/python -m rag.vector_store`.

The API runs at http://127.0.0.1:8000.

**3. Start the frontend** (in a second terminal)

```bash
cd frontend
npm ci
npm run dev
```

Open http://localhost:5173.

> The backend creates missing tables in whichever database `DATABASE_URL` points to. To use SQLite without editing `.env`, start it with `DATABASE_URL=sqlite:///./local.db venv/bin/uvicorn main:app --reload`.

### Run the tests

```bash
venv/bin/pip install -r requirements-dev.txt
venv/bin/python -m pytest tests
```

Tests use a temporary SQLite database and never call Gemini.

### Update the knowledge base

Edit `rag/documents/career_skills.txt`. Start each topic with its name in capitals, and leave two blank lines between topics. Then stop the backend and run:

```bash
venv/bin/python -m rag.vector_store
```

## ☁️ Deployment

The backend and frontend are deployed separately. All settings are listed in `.env.example` and `frontend/.env.example`.

### Backend

| Setting | Value |
|---|---|
| Python | 3.11 |
| Build command | `pip install -r requirements.txt && python -m rag.vector_store` |
| Start command | `uvicorn main:app --host 0.0.0.0 --port $PORT --workers 1` |
| Health check path | `/docs` |
| Required variables | `SECRET_KEY`, `DATABASE_URL`, `GEMINI_API_KEY`, `CORS_ORIGINS` |

- **Use one worker and one instance.** The embedded Qdrant index can only be opened by one process.
- **The build downloads the embedding model and creates the Qdrant index,** so the running app only opens them. If that step is skipped, both happen on the first guidance request.
- **Memory:** the model and index load on the first guidance request, not at startup, to fit hosts with 512 MB.
- **Missing tables are created on the first start.** Existing tables and data are not changed.
- **No persistent disk is needed** for the model or index.
- **Uploaded PDF files** are stored in `uploads/` and are lost on hosts without a persistent disk. Analysis still works, because the extracted text is in the database.

### Frontend

| Setting | Value |
|---|---|
| Root folder | `frontend` |
| Build command | `npm ci && npm run build` |
| Output folder | `dist` |
| Required variable | `VITE_API_URL`, the backend address |

- **Set `VITE_API_URL` before building.** Vite copies it into the build, so changing it later needs a new build.
- **Send all paths to `/index.html`** (a "single-page app" rewrite). Without it, refreshing a page such as `/dashboard` returns 404.
- **Set the backend's `CORS_ORIGINS`** to the exact frontend address, such as `https://your-frontend.example.com`. Do not use `*`.

# 🗺️ Roadmap

### ✅ Completed

- [x] FastAPI backend
- [x] PostgreSQL integration
- [x] SQLAlchemy models
- [x] User registration
- [x] Password hashing
- [x] JWT authentication
- [x] OAuth2
- [x] Protected endpoints
- [x] Resume PDF upload
- [x] PDF text extraction
- [x] Resume storage
- [x] Multiple resume support
- [x] Role-based skill mapping
- [x] Resume skill matching
- [x] Skill-gap detection
- [x] Basic recommendations
- [x] Gemini AI resume analysis
- [x] RAG knowledge base
- [x] Document chunking
- [x] Sentence Transformer embeddings
- [x] Qdrant vector database
- [x] Semantic retrieval
- [x] Gemini RAG generation
- [x] RAG integration with resume analysis
- [x] Skill-specific career guidance
- [x] Job description matching
- [x] Resume ↔ job match score
- [x] Job-specific skill gap analysis
- [x] React frontend
- [x] Automated backend tests
- [x] Deployment configuration

### 🚧 Next

- [ ] Cloud Deployment
- [ ] Personalized Learning Roadmap
- [ ] Resume Optimization for Job Descriptions
- [ ] AI Interview Coach
- [ ] Multi-turn Interview Conversations

### 🔮 Future

- [ ] Saved Job Matches
- [ ] Docker
- [ ] Production Monitoring

## 🚀 Long-Term Vision

CareerCopilotAI will evolve from a **resume analyzer** into a complete **AI career copilot**.

```text
              Resume
                 ↓
          Skill Analysis
                 ↓
            Skill Gaps
                 ↓
          Career Guidance
                 ↓
          Job Matching
                 ↓
      Personalized Roadmap
                 ↓
         Resume Optimization
                 ↓
        Interview Preparation
                 ↓
          Career Strategy
```

The eventual goal is to build an AI system that understands:

**Where you are → Where you want to go → What's missing → What to do next**

---

## 🔒 Security

The following are excluded from version control:

```text
.env
venv/
uploads/
rag/qdrant_data/
__pycache__/
.DS_Store
```

API keys, uploaded resumes, and local vector database data are not committed to GitHub.

---

## 👩‍💻 Author

**Sreelakshmi A**

B.Tech Computer Science Engineering  
Specialization: Artificial Intelligence & Machine Learning

---

⭐ **CareerCopilotAI — Building an AI-powered career copilot, one milestone at a time.**
