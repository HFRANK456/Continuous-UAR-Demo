import json
import re
from pathlib import Path
from datetime import datetime
import requests  # ONLY this, no openai import

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3"           # or whatever you pulled with `ollama pull`

def load_latest_report():
    md_files = sorted(Path(".").glob("uar_report_*.md"))
    if not md_files:
        raise FileNotFoundError("No uar_report_*.md files found")
    return md_files[-1].read_text(encoding="utf-8")

def extract_json_blocks(markdown: str) -> str:
    pattern = r"```json(.*?)```"
    blocks = re.findall(pattern, markdown, flags=re.DOTALL | re.IGNORECASE)
    json_blocks = []
    for block in blocks:
        block = block.strip()
        try:
            json.loads(block)
            json_blocks.append(block)
        except json.JSONDecodeError:
            continue
    if not json_blocks:
        return ""
    return "[\n" + ",\n".join(json_blocks) + "\n]"

def call_ollama(prompt: str) -> str:
    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False,
    }
    resp = requests.post(OLLAMA_URL, json=payload)
    resp.raise_for_status()
    data = resp.json()
    return data.get("response", "").strip()

def summarize(json_text: str) -> str:
    prompt = f"""
You are an access review assistant.

You are given JSON describing:
- unapproved access
- orphaned accounts
- SoD (segregation of duties) conflicts
- user access details

JSON input:
{json_text}

Write a concise summary report for security or audit stakeholders.
Use clear sections and bullet points where helpful.
"""
    return call_ollama(prompt)

def save_summary(summary: str) -> str:
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    fname = f"uar_summary_{ts}.md"
    Path(fname).write_text(summary, encoding="utf-8")
    return fname

def main():
    markdown = load_latest_report()
    json_text = extract_json_blocks(markdown)
    if not json_text.strip():
        raise RuntimeError("No JSON blocks found in latest report.")
    summary = summarize(json_text)
    fname = save_summary(summary)
    print(f"✅ Summary written to {fname}")

if __name__ == "__main__":
    main()
    