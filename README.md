# MedPrep NG — Nigerian Medical Exam AI Platform (LangChain + LangGraph + Qdrant)

A 3-track AI-assisted medical exam preparation platform built with **LangChain (`langchain-qdrant`, `langchain-text-splitters`, LCEL)**, **LangGraph (`StateGraph` multi-agent/corrective workflows)**, and **Qdrant Hybrid RAG (Dense + Sparse RRF)**, tailored specifically to Nigerian medical examinations and official clinical guidelines (**FMOH Standard Treatment Guidelines**, **NCDC protocols**, **WHO/Nigeria IMCI & Partograph**, and **MDCN Ethics**).

## LangGraph Stateful Workflows (`backend/app/graphs/`)
1. **`rag_graph` (Corrective Hybrid Nigerian Medical RAG):**
   `classify_and_rewrite` → `hybrid_retrieve (LangChain QdrantVectorStore)` → `grade_and_rerank_nigeria` → *(conditional `broaden_retrieve`)* → `synthesize_cited_answer (LCEL)` → `verify_clinical_safety`
2. **`osce_turn_graph` & `osce_grade_graph` (OSCE & External Examiner Viva):**
   - Live Turn: `retrieve_clinical_context` → `analyze_candidate_progress` → `roleplay_respond`
   - Grading: `evaluate_rubric_checklist` → `audit_critical_safety` (independent MDCN auto-fail auditor) → `compile_examiner_scorecard`
3. **`meq_grade_graph` & `mcq_explain_graph` (Assessments):**
   - MEQ Grader: `retrieve_guideline_grounding` → `evaluate_marking_scheme` → `compute_mbbs_band`
   - Deep MCQ Explanation: `retrieve_mcq_guidelines` → `synthesize_mcq_explanation`

## The 3 Exam Tracks (Cleanly Split)

1. **MDCN Assessment Exam (Licensing)**
   - Timed SBA CBT Simulator with 50% pass-gate feedback & **Nigeria vs. International Guideline Alerts**
   - Picture Test / OSPE Visual Trainer (ECG, Erect CXR, WHO Partograph, Surgical Apparatus)
   - 5-Minute AI OSCE Simulator (Voice + Text) with structured checklists & **Critical Safety Fail** detection
   - Qdrant Hybrid RAG Tutor + Personal Note Upload + Spaced Repetition Flashcards
2. **MBBS Professional Exams (2nd MB, 3rd MB & Final MB)**
   - Level-split MCQ Bank (2nd MB Pre-clinical, 3rd MB Path/Pharm, Final MB Clinical)
   - **Modified Essay Question (MEQ) & Essay AI Grader** against Nigerian marking schemes
   - Anatomy Steeplechase & Pathology Spotting Trainer
   - External Examiner Viva & Long/Short Case Simulator
   - Upload university-specific lecture PDFs (UCH, LUTH, UNTH, ABU, etc.) into a private Qdrant namespace
3. **Postgraduate Residency Primaries (NPMCN / WACS / WACP)**
   - Faculty-split CBT Drills (WACS Surgical, WACP Physician, NPMCN National)
   - Deep Applied Basic Medical Sciences Qdrant RAG Tutor & Spaced Repetition Deck

---

## Quick Start

### 1. Start Qdrant & PostgreSQL
```bash
docker-compose up -d
```
- Qdrant UI/API: `http://localhost:6343` (Dashboard: `http://localhost:6343/dashboard`)
- PostgreSQL: `localhost:5442`

### 2. Configure AI Provider (Optional for Live LLM)
Edit `backend/.env`:
- Add `GOOGLE_API_KEY=...` for **Gemini** (`gemini-2.5-flash` + `text-embedding-004`), **OR**
- Add `OPENAI_API_KEY=...` for **OpenAI** (`gpt-4o-mini` + `text-embedding-3-small`).
- With no key set, the platform automatically runs in **Local Hybrid RAG Mode** (Qdrant dense+sparse RRF retrieval + deterministic guideline synthesis & rubric grading) so every feature works out of the box.

### 3. Run the FastAPI Backend
```bash
cd backend
source .venv/bin/activate
uvicorn app.main:app --reload --port 8000
```
On first startup, the backend automatically creates PostgreSQL tables, initializes all 4 Qdrant collections with payload indexes, and seeds the starter Nigerian medical dataset.

### 4. Run the Next.js Frontend
```bash
cd frontend
npm run dev
```
Open `http://localhost:3005`.

---

## Bulk Ingesting Real PDFs / Guidelines into Qdrant

Use the CLI ingestion tool to load full FMOH Standard Treatment Guidelines, NCDC outbreak handbooks, or departmental lecture PDFs:

```bash
cd backend
source .venv/bin/activate
python scripts/ingest.py \
  --file ../data/NSTG_Nigeria.pdf \
  --title "Nigeria Standard Treatment Guidelines" \
  --tracks mdcn,mbbs \
  --subject "Internal Medicine" \
  --authority fmoh_nstg
```

## Running Tests
```bash
cd backend
source .venv/bin/activate
python -m pytest -v
```
