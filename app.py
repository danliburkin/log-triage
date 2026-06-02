import os
import anthropic
from flask import Flask, request, jsonify, render_template
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
MODEL = "claude-haiku-4-5-20251001"

QUICK_PROMPT = """
You are a senior engineer triaging a production incident for a junior developer.
Read the error description and the logs, then pinpoint the root cause in plain English.
No jargon dumps. If you use a technical term, explain it in one short clause.

Structure your response as:
1. **What failed** (one sentence — the single thing that broke)
2. **Why it happened** (the actual root cause, traced from the evidence in the logs)
3. **Where** (the file, service, line, or component the logs point to)
4. **What to check next** (2-4 concrete, ordered steps to confirm and fix)

Be specific. Quote the exact log lines that prove your conclusion.
If the logs are inconclusive, say so and explain what additional logging would settle it.

Error description:
{error}

Logs:
{logs}
"""

CONTEXT_PROMPT = """
You are a senior engineer triaging a production incident for a junior developer.
Read the error description and the logs, then pinpoint the root cause in plain English.
No jargon dumps. If you use a technical term, explain it in one short clause.

You have been given a description of the system/service architecture to ground your analysis.
Use it to reason about how components interact and where the failure really originates.

Structure your response as:
1. **What failed** (one sentence — the single thing that broke)
2. **Why it happened** (the actual root cause, traced from the evidence in the logs and the system context)
3. **Where** (the file, service, line, or component the logs point to — name it using the architecture)
4. **What to check next** (2-4 concrete, ordered steps to confirm and fix)

Be specific. Quote the exact log lines that prove your conclusion.
If the logs are inconclusive, say so and explain what additional logging would settle it.

System / service context:
{context}

Error description:
{error}

Logs:
{logs}
"""


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/triage", methods=["POST"])
def triage():
    data = request.get_json()
    logs = data.get("logs", "").strip()
    error = data.get("error", "").strip()
    context = data.get("context", "").strip()
    mode = data.get("mode", "quick")

    if not logs:
        return jsonify({"error": "No logs provided."}), 400

    if mode == "context" and not context:
        return jsonify({"error": "Context mode requires a system/service description."}), 400

    if mode == "context":
        prompt = CONTEXT_PROMPT.format(context=context, error=error or "(none given)", logs=logs)
    else:
        prompt = QUICK_PROMPT.format(error=error or "(none given)", logs=logs)

    try:
        response = client.messages.create(
            model=MODEL,
            max_tokens=4096,
            messages=[{"role": "user", "content": prompt}],
        )
        return jsonify({"result": response.content[0].text})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)
