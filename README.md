# StudyX — Multimodal AI Study Companion & Adaptive Assessment Engine

> Built with Google Gemini (`gemini-flash-lite-latest` & `gemini-embedding-001`), Supabase pgvector, Bayesian Knowledge Tracing (BKT), and Streamlit.

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.40%2B-FF4B4B.svg)](https://streamlit.io/)
[![Gemini](https://img.shields.io/badge/LLM-Gemini%20Flash%20Lite-4285F4.svg)](https://ai.google.dev/)
[![Supabase pgvector](https://img.shields.io/badge/Database-Supabase%20pgvector-3ECF8E.svg)](https://supabase.com/)

---

## Overview

Students often work across fragmented course materials—textbooks, lecture slides, diagrams, and video lectures. Standard LLM study assistants frequently hallucinate unsupported facts or serve generic, repetitive quizzes without tracking what a student actually knows.

**StudyX** unifies multimodal course content into a source-grounded knowledge base and pairs it with an adaptive cognitive learner model:

1. **Multimodal Grounded AI Tutor:** Answers questions strictly from retrieved course excerpts with clickable citations (PDF page previews, slide cards, diagram descriptions, and timestamped YouTube links) and an out-of-domain refusal gate.
2. **Verified Adaptive Assessment Engine:** Generates source-grounded MCQs, filters out table-of-contents trivia, verifies correctness and source support in a second LLM pass, and removes exact/near-duplicate questions.
3. **Bayesian Knowledge Tracing (BKT) Analytics:** Tracks latent per-topic mastery, adapts recommended quiz difficulty, and highlights weak concepts for targeted review.

---

## System Architecture

```mermaid
flowchart TD
    subgraph Ingestion ["1. Multimodal Knowledge Ingestion"]
        PDF["Textbook PDF (PyMuPDF)"] --> Extractor["Multimodal Extractor"]
        PPT["Lecture Slides (python-pptx)"] --> Extractor
        IMG["Textbook Diagrams (Vision)"] --> Extractor
        YT["YouTube Lecture Transcripts"] --> YT_Ingest["Timestamp Slicer (~35s chunks)"]
        Extractor --> Embedder["Gemini Embeddings (gemini-embedding-001, 1000-dim)"]
        YT_Ingest --> Embedder
        Embedder --> VectorStore[("Supabase pgvector (HNSW)")]
    end

    subgraph Chat ["2. Source-Grounded AI Tutor"]
        UserQ["Student Query"] --> RAGSearch["Vector Search (match_chunks, threshold >= 0.40)"]
        VectorStore --> RAGSearch
        RAGSearch --> RefusalGate{"Best Similarity >= 0.42?"}
        RefusalGate -- No --> Refusal["Honest Refusal: Out-of-Domain"]
        RefusalGate -- Yes --> GeminiTutor["Gemini Flash Lite Tutor Synthesis"]
        GeminiTutor --> CitedAnswer["Cited Response + Receipt Chips"]
        CitedAnswer --> MediaViewer["Source Viewer (Page / Slide / Diagram / Video)"]
    end

    subgraph Assessment ["3. Adaptive Assessment & BKT"]
        Scope["Select Topic & Difficulty"] --> RetrieveCtx["Retrieve Substantive Chunks"]
        VectorStore --> RetrieveCtx
        RetrieveCtx --> QGen["Question Generator"]
        QGen --> QDedup["Hash & Cosine Deduplication"]
        QDedup --> QVer["Two-Step LLM Verifier"]
        QVer --> Quiz["Interactive Practice Quiz"]
        Quiz --> BKT["BKT Mastery Update (p_L)"]
        BKT --> Dash["Analytics Dashboard & Weak-Concept Alerts"]
    end
```

---

## Key Features

### 1. Multimodal Knowledge Base & Grounded Chat
- **Ingestion Pipelines:** Supports PDF textbooks (`ingest_pdf.py`), PPTX slide decks (`ingest_slides.py`), extracted textbook diagrams (`extract_diagram.py`), YouTube video transcripts (`ingest_youtube.py`), and in-session document uploads (PDF, PPTX, DOCX, TXT) in `pages/1_Upload.py`.
- **Deep-Link Video Seeking:** YouTube transcripts are chunked into ~35-second segments with `start_sec` / `end_sec` metadata and embedded players seeking directly to the cited timestamp.
- **Similarity Threshold & Refusal Gate:** `config.py` defines `DEFAULT_SIMILARITY_THRESHOLD = 0.40` for vector retrieval (`match_chunks` in `schema.sql`) and `REFUSAL_SIMILARITY_THRESHOLD = 0.42` for the tutor refusal gate in `retrieval_engine.py`.

### 2. Two-Step Verified Assessment & Deduplication
- **Question Generation & Verification:** `question_generator.py` creates structured questions from course excerpts, and `question_verifier.py` independently checks answer correctness and source support.
- **Deduplication:** `question_deduplicator.py` computes normalized SHA-256 hashes to prevent exact repeats, and `assessment_pipeline.py` additionally checks embedding cosine similarity (`SIMILARITY_THRESHOLD = 0.85`).
- **Anti-TOC Filtering:** Filters out table-of-contents and frontmatter excerpts before generating quiz questions.

### 3. Bayesian Knowledge Tracing (BKT) Learner Model
- **BKT Parameters (`bkt.py`, `learner_loop.py`):**
  - Initial mastery: $p(L_0) = 0.30$
  - Learning rate: $p(T) = 0.15$
  - Slip probability: $p(S) = 0.10$
  - Guess probability: $p(G) = 0.20$
- **Adaptive Difficulty (`difficulty_for`):** Recommends **Easy** ($p < 0.40$), **Medium** ($0.40 \le p < 0.70$), or **Hard** ($p \ge 0.70$) questions per topic.
- **Mastery Thresholds:** Topics below `0.60` are flagged as weak concepts; topics at or above `0.80` are considered mastered.

### 4. Multi-Page Streamlit Interface
- `app.py`: Home overview, student profile selector, study streak, and learning snapshot.
- `pages/1_Upload.py`: Document upload (PDF, PPTX, DOCX, TXT) and YouTube lecture ingestion.
- `pages/2_Chat.py`: Source-grounded AI Tutor with citation chips and source receipt viewer.
- `pages/3_Quiz.py`: Adaptive practice quiz with two-step LLM verification, deduplication, and BKT updates.
- `pages/4_Dashboard.py`: Mastery breakdown, weak-concept alerts, simulated student learning curve (`simulation_chart.png` / `simulation_results.csv`), and assessment log.
- `pages/5_Knowledge_Base.py`: Course topic hierarchy (`topic_tree.json`), prerequisite graph, and Supabase chunk explorer.

---

## Quickstart & Installation

```bash
# 1. Clone repository
git clone https://github.com/mustafa64-stack/track-d-py.git
cd track-d-py

# 2. Set up virtual environment
python -m venv venv
# On Linux/macOS:
source venv/bin/activate
# On Windows (PowerShell):
.\venv\Scripts\Activate.ps1

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment variables
cp .env.example .env
# Set GEMINI_API_KEY, SUPABASE_URL, and SUPABASE_KEY in .env

# 5. Initialize Supabase schema
# Run schema.sql in your Supabase SQL editor to create tables and match_chunks()

# 6. Launch application
streamlit run app.py
```

Open `http://localhost:8501` in your browser.

---

## Running Tests

```bash
pytest
```

Offline unit tests cover BKT updates (`test_bkt.py`), the learner loop (`test_learner_loop.py`), question deduplication (`test_question_deduplicator.py`), and the assessment pipeline (`test_assessment_pipeline.py`, `test_pipeline_offline.py`). Live API scripts such as `test_gemini.py` and `test_supabase_connection.py` require valid credentials in `.env`.
