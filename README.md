# 🎓 GradeAssist – AI-Powered Rubric-Based Grading & Feedback Co-Pilot

[![React](https://img.shields.io/badge/Frontend-React%2018%20%2B%20Vite-61DAFB.svg)](https://react.dev/)
[![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688.svg)](https://fastapi.tiangolo.com/)
[![LangGraph](https://img.shields.io/badge/Orchestrator-LangGraph%20Multi--Agent-orange.svg)](https://github.com/langchain-ai/langgraph)
[![Groq](https://img.shields.io/badge/LLM-Groq%20API-F55036.svg)](https://groq.com/)
[![SQLAlchemy](https://img.shields.io/badge/Database-SQLAlchemy%20%2B%20SQLite-red.svg)](https://www.sqlalchemy.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

> **GradeAssist** is a commercial-grade, multi-agent AI grading and feedback co-pilot built with a custom **React + Vite** frontend and a **Python FastAPI** backend. It evaluates student written prose and Python coding submissions against custom rubrics, provides criterion-level justifications with cited evidence, audits consistency and academic integrity, and guarantees **final human teacher authority**.

---

## 📌 Main Objective & Ethical Philosophy

In high-stakes academic grading, **AI must never autonomously finalize student grades**. GradeAssist is engineered as a teacher co-pilot:

1. **Rubric-Centric Grading:** The teacher's rubric is the ultimate authority. No marks are deducted for requirements absent from the rubric.
2. **Evidence-Grounded Justification:** For every criterion mark awarded, the system extracts direct quotes or code snippets from the student's submission.
3. **Multi-Agent Quality Assurance:** Dedicated agents verify mathematical integrity, check tone alignment, and screen for academic integrity indicators without making ungrounded accusations.
4. **Human Review & Sign-Off:** Teachers can adjust individual marks, annotate custom notes, and approve or reject evaluations. Approved marks are stored as official records.

---

## 🏗️ Multi-Agent AI Architecture

GradeAssist coordinates **7 specialized agents** orchestrated sequentially through **LangGraph**:

```mermaid
flowchart TD
    subgraph Frontend["💻 React + Vite Frontend"]
        UI[Custom SaaS UI\nDashboard • New Evaluation • Results • Review • History • Reports]
    end

    subgraph API["⚡ FastAPI Backend"]
        Endpoints[REST API Endpoints\nSubmissions • Evaluations • Review • PDF Export]
    end

    subgraph LangGraph["🤖 LangGraph Multi-Agent Workflow"]
        A1[Agent 1: Submission Analyzer\nExtracts sections & runs AST code check]
        A2[Agent 2: Rubric Analyzer\nValidates totals & sets performance benchmarks]
        A3[Agent 3: Grading Agent\nAwards criterion marks & cites direct evidence]
        A4[Agent 4: Feedback Agent\nConstructive student feedback, strengths & growth]
        A5[Agent 5: Consistency Agent\nVerifies math sum & score-comment alignment]
        A6[Agent 6: Academic Integrity Agent\nPreliminary screening with scope disclosures]
        A7[Agent 7: Verifier Agent\n100% criteria coverage audit & sign-off]
    end

    subgraph Persistence["💾 Persistence & Export"]
        DB[(SQLAlchemy + SQLite / PostgreSQL)]
        PDF[ReportLab Multi-Page PDF Generator]
    end

    UI <-->|HTTP JSON / REST| Endpoints
    Endpoints --> A1
    A1 --> A2 --> A3 --> A4 --> A5 --> A6 --> A7
    A7 --> DB
    Endpoints --> DB
    Endpoints --> PDF
```

### The 7 Specialized Agents

| # | Agent Name | Core Responsibility | Key Outputs |
|---|---|---|---|
| **1** | **Submission Analyzer** | Extracts submission sections; runs safe static AST code analysis for Python submissions without executing untrusted code on the server. | `structured_summary`, `submission_type`, `key_components`, `technical_details` |
| **2** | **Rubric Analyzer** | Validates rubric criteria, mathematical totals, and establishes explicit expectations for strong, partial, and minimal performance. | `parsed_criteria`, `total_marks`, `is_rubric_valid` |
| **3** | **Grading Agent** | Evaluates submission against each criterion, awards suggested marks (0 to max), provides granular justifications, and cites direct quotes. | `criterion_evaluations`, `suggested_total_score`, `evidence` |
| **4** | **Feedback Agent** | Synthesizes supportive, respectful student feedback highlighting specific strengths, growth areas, and actionable recommendations. | `overall_feedback`, `strengths`, `areas_for_improvement`, `actionable_recommendations` |
| **5** | **Consistency Agent** | Audits mathematical accuracy (sum of criteria == total) and cross-checks feedback tone against numeric scores to eliminate contradictions. | `consistency_status`, `math_is_accurate`, `discrepancies` |
| **6** | **Integrity Review Agent** | Conducts preliminary screening for potential integrity concerns, distinguishing facts from speculation, with explicit disclosure of scope limitations. | `integrity_status`, `review_priority`, `limitations_explanation`, `teacher_guidance` |
| **7** | **Verifier Agent** | Final quality sign-off; confirms 100% criterion coverage, checks for hallucinated citations, and prepares the dossier for teacher review. | `verification_status`, `all_criteria_covered`, `final_recommendations` |

---

## 💻 Technology Stack

### Frontend
- **Framework:** React 18
- **Build Tool:** Vite
- **Routing:** React Router v6
- **HTTP Client:** Axios
- **Icons:** Lucide React
- **Visualizations:** Recharts
- **Styling:** Custom CSS (Modern SaaS theme, dark navy/charcoal palette, sleek cards, responsive design)

### Backend
- **Framework:** FastAPI
- **Server:** Uvicorn
- **Agent Orchestration:** LangGraph (StateGraph pipeline)
- **LLM Provider:** Groq API (`llama-3.3-70b-versatile`, `llama-3.1-8b-instant`, `mixtral-8x7b-32768`)
- **LLM Integration:** `langchain-groq` + `langchain-core`
- **Database:** SQLAlchemy 2.0 + SQLite (PostgreSQL-ready schema)
- **PDF Extraction:** PyMuPDF (`fitz`) with scanned PDF detection
- **PDF Report Generation:** ReportLab (Flowable multi-page document builder)
- **Data Validation:** Pydantic v2
- **Static Code Analysis:** Python `ast` (non-executing AST inspector)

---

## 🚀 Key Features

### 1. 📊 Cockpit Dashboard
- Real database metrics: Total evaluations, pending reviews, approved grades, total assignments, and average scores.
- Score distribution bar charts and review status breakdown.
- Recent evaluations feed with 1-click navigation to Results or Teacher Review.

### 2. ✍️ New Evaluation Wizard
- 4-step wizard: Assignment Details -> Student Submission -> Rubric Builder -> Launch.
- File uploads: PDF documents (with PyMuPDF text extraction & scanned document warnings), Python `.py` scripts, `.txt` files, or paste content directly.
- Safe static code inspection: Identifies functions, classes, and syntax validity without executing student scripts.
- Dynamic Rubric Builder with pre-loaded academic presets (*Written Essay*, *Python Coding Assignment*, *Conceptual Exam*) and live point sum validation.
- Live animated 7-agent execution tracker.

### 3. 📋 Evaluation Results
- Executive overview card: AI suggested score, percentage, and teacher status badge.
- Granular criterion breakdown cards with justifications and cited submission quotes.
- Qualitative feedback with key strengths, growth areas, and recommendations.
- Quality assurance tabs: Consistency check, academic integrity screening, and verifier audit.

### 4. 👩‍🏫 Teacher Review Portal
- Allows instructors to adjust marks per criterion with live recalculation and boundary enforcement.
- Annotate instructor notes and commentary.
- One-click **Approve Evaluation**, **Save Draft**, or **Reject**.
- Clear distinction between AI-suggested marks and teacher-approved grades.

### 5. 📂 History & Archive
- Filter evaluations by assignment, teacher status (`pending_review`, `approved`, `rejected`), or search by student identifier.
- Delete evaluations with a confirmation modal.

### 6. 📑 PDF Reports & Export
- Generates official, multi-page, publication-quality PDF evaluation reports using ReportLab.
- Downloadable directly from the results page, history table, or dedicated reports view.

---

## 🛠️ Local Installation & Setup

### Prerequisites
- Python 3.10+
- Node.js v18+ and npm

### 1. Clone the Repository
```bash
git clone https://github.com/your-username/GradeAssist.git
cd GradeAssist
```

### 2. Backend Setup (FastAPI)
```bash
# Create and activate virtual environment
python -m venv venv
.\venv\Scripts\activate   # Windows
source venv/bin/activate  # macOS / Linux

# Install backend dependencies
pip install -r backend/requirements.txt

# Configure environment variables
cp backend/.env.example backend/.env
```

Edit `backend/.env` to add your Groq API key (optional for Demo Mode):
```ini
GROQ_API_KEY=gsk_your_groq_api_key_here
GROQ_MODEL=llama-3.3-70b-versatile
DATABASE_URL=sqlite:///./gradeassist.db
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
```

Start the FastAPI backend:
```bash
uvicorn backend.main:app --reload --port 8000
```
FastAPI Swagger documentation will be available at `http://localhost:8000/docs`.

### 3. Frontend Setup (React + Vite)
In a separate terminal:
```bash
cd frontend
npm install
npm run dev
```
Open your browser at `http://localhost:5173`.

---

## 🧪 Running Automated Tests

Run the backend test suite:
```bash
python -m unittest discover -s backend/tests -p "test_*.py"
```

Verify the frontend production build:
```bash
cd frontend
npm run build
```

---

## ☁️ Deployment Instructions

### Option A: All-in-One Deployment on Vercel (Free — Frontend + FastAPI Backend)
Both the React frontend and FastAPI backend can be hosted together in a single Vercel project using `vercel.json`, `api/index.py`, and root `requirements.txt`:
1. Push your repository to GitHub.
2. In Vercel, import the repository (`GradeAssist`) and keep **Root Directory** as `.` (project root, NOT `frontend`).
3. Leave Build & Output settings at default (Vercel reads root `vercel.json`).
4. Add **Environment Variables** in Vercel:
   - `GROQ_API_KEY`: your Groq API key
   - `GROQ_MODEL`: `openai/gpt-oss-120b`
   - `DATABASE_URL` *(optional)*: A managed PostgreSQL URL (e.g., free Neon or Supabase Postgres) for persistent cloud storage. If omitted, GradeAssist uses `/tmp/gradeassist.db` (ephemeral across cold starts).
5. Click **Deploy!** (Do **not** set `VITE_API_URL`, as frontend and backend share the same domain).

### Option B: Split Deployment (Vercel Frontend + Render Backend)
1. **Frontend (Vercel):** Set **Root Directory** to `frontend`, Framework Preset **Vite**, and `VITE_API_URL=https://your-backend.onrender.com`.
2. **Backend (Render):** Use `render.yaml` (`plan: free`, `uvicorn backend.main:app --host 0.0.0.0 --port $PORT`) and set `GROQ_API_KEY`, `GROQ_MODEL=openai/gpt-oss-120b`, and `CORS_ORIGINS`.

---

## 🔒 Security & Safe Execution Notice

- **Static Code Inspection:** Student Python code is parsed purely using abstract syntax trees (`ast.parse`). It is **never** executed using `eval()`, `exec()`, or system subprocesses.
- **Academic Integrity:** Heuristics provide non-accusatory guidance for instructors, disclosing screening limitations.

---

## 📄 License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.
