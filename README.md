# Healthcare Analytics Platform + AI Insights Assistant

A portfolio project built for a Junior Data Analyst interview at Andalusia Hospitals. Demonstrates a full analytics workflow (SQL, Python, Power BI) plus a scoped, honestly-evaluated AI assistant layer (RAG, Embeddings, local LLM).

## Project philosophy

**Data Analytics first, AI second.** Module 1 works fully on its own — real relational design, real SQL, a real dashboard. Module 2 is a value-add layer, not the centerpiece, and every AI technology included had to answer "why does this specific feature need this specific tool." Technologies that didn't clear that bar (LangGraph, full Agentic AI, AI Orchestration) were deliberately left unbuilt and are discussed in the interview as informed scope decisions, not gaps.

## Dataset

**Healthcare Dataset** (Kaggle, `prasad22/healthcare-dataset`) — 55,500 synthetic hospital encounter records. Fully synthetic, no privacy/licensing concerns.

`Patient Satisfaction` is not present in the raw data (no public dataset realistically has both financial and patient-experience data together). A synthetic `satisfaction_score` was generated as a documented, explained design decision — seeded from admission type and length of stay with reproducible noise (`np.random.seed(42)`), mirroring how real analysts create proxy metrics when a requested business KPI isn't in the raw data.

## Architecture

```
Module 1: CSV → Python/Pandas cleaning → SQL Server → KPI SQL queries → Power BI Dashboard
                                                              │
                                                              ▼
                                                    KPI Summary Reports (Markdown)
                                                              │
Module 2:                          Embeddings → Chroma (Vector DB)
                     User question → Embeddings → similarity search
                                                              │
                                                              ▼
                                          Retrieved reports → Prompt → LLM → Grounded answer
```

## Database schema

5 tables, star-schema-like design (`admissions` as fact table):

```
patients (patient_id, name, age, gender, blood_type)
doctors (doctor_id, doctor_name)
departments (department_id, department_name)
admissions (admission_id, patient_id, doctor_id, department_id,
            date_of_admission, discharge_date, length_of_stay,
            admission_type, room_number, satisfaction_score)
billing (billing_id, admission_id, billing_amount, insurance_provider)
```

## KPIs computed

| KPI | Result | Note |
|---|---|---|
| Total Admissions | 55,500 | Visit-level, not patient-level (see Known Limitations) |
| Total Revenue | $1.42B | Full period; also computed by year (e.g. 2023: $281.98M) |
| Avg Length of Stay | 15.5 days | Corrected after discovering SQL Server `AVG()` on `INT` truncates decimals |
| Doctor Utilization | Michael Smith: 27 cases (top) | Name-based, not a true unique-doctor count |
| Department Performance | Internal Medicine highest ($476.75M) | Because it aggregates two conditions, not because it performs better |
| Monthly Trends | Stable ~900-1000/month | May 2024 is a partial month (213 admissions) — flagged in dashboard |
| Room Utilization (replaces Bed Occupancy Rate) | 138.75 cases/room | Original Occupancy Rate formula produced 117.9% (mathematically impossible) — replaced with a defensible metric instead of forcing a broken one |
| Patient Satisfaction | ~3.93/5 across departments | Synthetic; near-identical across departments because it's derived from Length of Stay, which itself doesn't vary meaningfully by department in this synthetic dataset |

## Known data limitations (documented, not hidden)

- **`patient_id` is visit-level, not patient-level.** No real unique patient identifier exists in the source data, so `COUNT(*)` and `COUNT(DISTINCT patient_id)` are always equal. A returning patient cannot be tracked across visits.
- **Doctor names collide.** ~40,341 "unique" doctor names for 55,500 visits, with names like "Michael Smith" appearing up to 27 times — almost certainly multiple different synthetic doctors sharing a common name, not one doctor seeing 27 patients. Doctor Utilization should be read as approximate.
- **`Length of Stay` shows no real variation by department or condition** (~15 days everywhere), consistent with a synthetic dataset that didn't model condition-specific treatment duration. Any KPI derived from it (department comparisons, synthetic satisfaction) inherits this artificial uniformity.
- **Bed Occupancy Rate could not be computed reliably.** `room_number` doesn't represent a real booking system with no time overlap, so the standard formula produced 117.9% occupancy. Replaced with `avg_cases_per_room` as a defensible substitute.
- **Internal Medicine aggregates two medical conditions** (Obesity, Diabetes) while every other department maps to one, making its raw totals not directly comparable to other departments.
- **May 2024 is an incomplete month** (213 admissions vs. ~900-1000 typical) — the dataset was pulled mid-month, not a real drop in demand.

## Module 2: AI Insights Assistant

### What's built vs. explained-only

| Technology | Status | Why |
|---|---|---|
| Embeddings, Vector Database (Chroma), RAG, Prompt Engineering, Temperature | Built | Core to the retrieval + grounding pipeline |
| LangGraph, full Agentic AI, AI Orchestration | Explained, not built | Would add engineering complexity with no functional benefit at this project's scale (single-step Q&A, one retriever, one LLM) |

### LLM provider: local model instead of Claude API

The RAG pipeline is built with a **provider abstraction** — a single `call_llm()` function isolates all LLM-specific code from the RAG logic. Currently backed by a local Ollama model (`llama3.2`) for cost reasons during development; swapping to Claude API requires changing only that one function, not the retrieval logic, the prompt construction, or anything else.

### A real, documented Hallucination finding

Deliberately tested the pipeline with a question that has **no answer in the source reports** ("How many nurses work at the hospital?"). Despite an explicit grounding instruction in the prompt ("answer only from the attached reports; say so if you don't know"), the local `llama3.2` model hallucinated a confident but nonsensical answer (it repeated an unrelated satisfaction score as if it were the answer).

This is treated as a finding, not a failure: it demonstrates that RAG's grounding instructions are necessary but not sufficient — smaller/weaker models follow system instructions less reliably than larger ones like Claude, which is a legitimate factor in choosing an LLM provider for production, not just a cost line item.

### Embedding model note

The default Chroma embedding model (`all-MiniLM-L6-v2`) is English-only and failed silently on Arabic queries (retrieved semantically unrelated departments with no error thrown). Switched to `paraphrase-multilingual-MiniLM-L12-v2`, which correctly retrieves across Arabic/English queries. This is a documented example of a **silent retrieval failure** — no error is raised, the code runs, but the results are wrong until you test cross-lingual queries specifically.

## Tech stack

Python (pandas, sqlalchemy, pyodbc), SQL Server Express, Power BI (Import mode), ChromaDB, sentence-transformers, Ollama (local LLM, swappable for Claude API)

## Project structure

```
hap/
├── ai_assistant/       # ingest.py, rag_chain.py
├── data/raw/           # original CSV (gitignored)
├── notebooks/          # cleaning, EDA, KPI generation
├── powerbi/            # dashboard file
├── reports/            # generated KPI markdown reports (RAG source)
├── sql/                # schema + KPI queries
├── requirements.txt
└── README.md
```

## Setup

```bash
python -m venv venv
source venv/Scripts/activate   # Windows Git Bash
pip install -r requirements.txt
# Add ANTHROPIC_API_KEY to .env if switching call_llm() to Claude API
# Ensure SQL Server Express is running and update the server name in notebooks/scripts
ollama pull llama3.2   # if using the local LLM path
```

## What I'd do with more time

- Real Bed Occupancy Rate with a proper time-overlap-aware Beds table
- A true patient-level identifier to separate visits from unique patients
- Expand the AI assistant beyond department-level Q&A to trend and outlier questions
- Swap in Claude API for production-quality instruction-following on grounding
