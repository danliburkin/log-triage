# Log Triage

A web tool that takes a log dump + a short error description and uses an LLM to pinpoint the **root cause in plain English** — what failed, why, where, and what to check next.

Built from a real production workflow: pairing logs with an LLM to cut incident triage from ~2 hours down to ~20 minutes.

![Python](https://img.shields.io/badge/Python-3.12-blue?style=flat-square)
![Claude](https://img.shields.io/badge/LLM-Claude%20Haiku%204.5-00e5a0?style=flat-square)
![Flask](https://img.shields.io/badge/Backend-Flask-lightgrey?style=flat-square)

---

## What it does

Paste a log dump (or upload a log file) and describe what went wrong. Get back a structured, plain-English triage — written like a senior engineer explaining the incident to a junior dev.

Every answer follows the same shape:

1. **What failed** — the single thing that broke
2. **Why it happened** — the actual root cause, traced from the log evidence
3. **Where** — the file, service, line, or component
4. **What to check next** — concrete, ordered steps to confirm and fix

**Two modes:**

| Mode | Use when |
|------|----------|
| **Quick** | Just paste an error description + logs and get the root cause |
| **+ Context** | Add a system/service description so the analysis understands how your components connect |

**Input options:** paste directly or drag & drop a `.log` / `.txt` file.

---

## Demo

See [`examples/sample_input.log`](examples/sample_input.log) and [`examples/sample_output.md`](examples/sample_output.md) for a real example: an End-of-Day risk batch failing on database connection-pool exhaustion.

---

## Setup

**1. Clone**
```bash
git clone https://github.com/danliburkin/log-triage.git
cd log-triage
```

**2. Create and activate a virtual environment**
```bash
python3 -m venv venv
source venv/bin/activate
```

**3. Install dependencies**
```bash
pip install -r requirements.txt
```

**4. Get an Anthropic API key**

Create one at [console.anthropic.com](https://console.anthropic.com) → API Keys.

**5. Configure**
```bash
cp .env.example .env
# Edit .env and paste your key
```

**6. Run**
```bash
python app.py
```

Open [http://localhost:5000](http://localhost:5000)

---

## Project structure

```
log-triage/
├── app.py                  # Flask backend + Claude triage prompts
├── templates/
│   └── index.html          # Single-page UI
├── examples/
│   ├── sample_input.log    # Example logs (EOD risk batch failure)
│   └── sample_output.md    # Example triage output
├── requirements.txt
├── .env.example
└── .gitignore
```

---

## Background

This tool mirrors a production workflow where logs were fed through an LLM pipeline to find root causes fast — turning multi-hour log spelunking into a few minutes of focused investigation.

---

## License

MIT
