# Job Scout

Automated job hunting pipeline using CrewAI. Searches for remote tech jobs, scores them against your profile, and displays results in a React dashboard.

## How it works

```
Scout Agent → jobs_output.json → Evaluator Agent → jobs_evaluated.json → Dashboard
```

1. **Scout** searches LinkedIn, Remotive, YC Jobs, Chess.com, and more
2. **Evaluator** scores each listing 1–10 against your profile (`profile.json`)
3. **Dashboard** displays everything with filters, scores, and direct links

---

## Setup

### Prerequisites

- [uv](https://docs.astral.sh/uv/) — Python package manager
- [Node.js](https://nodejs.org/) 18+
- An [Anthropic API key](https://console.anthropic.com/)
- A [Serper API key](https://serper.dev/) (2,500 free searches/month)

### 1. Install uv

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### 2. Install Python dependencies

```bash
uv sync
```

### 3. Configure API keys

Create a `.env` file in the project root:

```bash
ANTHROPIC_API_KEY=sk-ant-...
SERPER_API_KEY=...
MODEL=anthropic/claude-sonnet-4-20250514
```

### 4. Install dashboard dependencies

```bash
cd dashboard && npm install
```

---

## Running

### Full pipeline (recommended)

Runs Scout → Evaluator → syncs results to the dashboard in one command:

```bash
uv run python pipeline.py
```

### Individual steps

```bash
# Scout only — search for jobs
uv run python main.py

# Evaluator only — score existing jobs_output.json
uv run python evaluate.py
```

### Dashboard

```bash
cd dashboard && npm run dev
```

Open [http://localhost:5173](http://localhost:5173)

---

## Customizing your profile

Edit `profile.json` to update your skills, preferences, and scoring weights:

```json
{
  "skills": {
    "add_here": ["Vitest", "Zustand"]
  },
  "preferences": {
    "salary_minimum_usd": 120000,
    "company_location_bonus": {
      "USA": "+1 point"
    },
    "industry_bonus": {
      "gaming": "+1 point"
    }
  }
}
```

The Evaluator reads this file on every run — no code changes needed.

---

## Project structure

```
job_scout/
├── pipeline.py              # Full pipeline: Scout → Evaluator → Dashboard sync
├── main.py                  # Scout only
├── evaluate.py              # Evaluator only
├── crew.py                  # Scout agent definition
├── evaluator.py             # Evaluator agent definition
├── profile.json             # Your profile and scoring preferences (edit this)
├── jobs_output.json         # Scout output
├── jobs_evaluated.json      # Evaluator output
├── tools/
│   ├── save_jobs_tool.py
│   └── save_evaluations_tool.py
├── dashboard/               # React frontend (Vite + TypeScript + Tailwind)
│   └── src/
│       ├── App.tsx
│       ├── jobs_output.json
│       └── jobs_evaluated.json
└── pyproject.toml
```

---

## Output format

**`jobs_output.json`**
```json
{
  "search_date": "2026-03-18",
  "total": 19,
  "jobs": [
    {
      "title": "Senior Frontend Engineer",
      "company": "Chess.com",
      "url": "https://...",
      "source": "Chess.com",
      "technologies": ["React", "TypeScript"],
      "salary": "$120k",
      "remote": true,
      "posted_date": "2026-03-18",
      "description": "..."
    }
  ]
}
```

**`jobs_evaluated.json`**
```json
{
  "evaluation_date": "2026-03-18",
  "total_evaluated": 19,
  "summary": { "apply": 15, "consider": 4, "discard": 0, "avg_score": 7.2 },
  "evaluations": [
    {
      "title": "Senior Frontend Engineer",
      "company": "Chess.com",
      "score": 10,
      "verdict": "Aplicar",
      "match_highlights": ["..."],
      "gaps": [],
      "reasoning": "..."
    }
  ]
}
```

---

## Roadmap

- [x] Phase 1 — Scout Agent (job search)
- [x] Phase 2 — Evaluator Agent (profile scoring)
- [x] Phase 3 — React Dashboard
- [ ] Phase 4 — Cover Letter Writer Agent
