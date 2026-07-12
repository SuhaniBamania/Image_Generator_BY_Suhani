"""
test_prompts.py
Runs the sample prompts in data/prompts.json through the local Flask
API (must already be running on localhost:5000) and writes a short
Markdown report summarizing what was generated. This satisfies the
"test outputs with different prompt styles and document results" step.

Usage:
    python app.py                 # in one terminal
    python test_prompts.py        # in another terminal
"""

import json
import os
import time
import requests

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROMPTS_FILE = os.path.join(BASE_DIR, "data", "prompts.json")
REPORT_FILE = os.path.join(BASE_DIR, "data", "test_report.md")
API_BASE = "http://localhost:5000/api"


def run_tests():
    with open(PROMPTS_FILE, "r") as f:
        data = json.load(f)

    results = []
    for item in data["sample_prompts"]:
        prompt, style = item["prompt"], item["style"]
        print(f"Generating: '{prompt}' [{style}]")

        start = time.time()
        try:
            resp = requests.post(
                f"{API_BASE}/generate",
                json={"prompt": prompt, "style": style},
                timeout=120,
            )
            elapsed = round(time.time() - start, 2)
            if resp.status_code == 200:
                body = resp.json()
                results.append({
                    "prompt": prompt,
                    "style": style,
                    "status": "success",
                    "time_seconds": elapsed,
                    "image_url": body.get("image_url"),
                    "params": body.get("params"),
                })
            else:
                results.append({
                    "prompt": prompt,
                    "style": style,
                    "status": "failed",
                    "time_seconds": elapsed,
                    "error": resp.text,
                })
        except requests.RequestException as e:
            results.append({
                "prompt": prompt,
                "style": style,
                "status": "error",
                "error": str(e),
            })

    write_report(results)
    print(f"\nDone. Report written to {REPORT_FILE}")


def write_report(results):
    lines = ["# Test Report: Prompt Style Comparison\n"]
    success_count = sum(1 for r in results if r["status"] == "success")
    lines.append(f"**{success_count}/{len(results)} prompts generated successfully.**\n")

    for r in results:
        lines.append(f"## \"{r['prompt']}\"  ({r['style']})")
        lines.append(f"- Status: {r['status']}")
        if r["status"] == "success":
            lines.append(f"- Time: {r['time_seconds']}s")
            lines.append(f"- Image URL: {r['image_url']}")
            lines.append(f"- Params: `{r['params']}`")
        else:
            lines.append(f"- Error: {r.get('error')}")
        lines.append("")

    os.makedirs(os.path.dirname(REPORT_FILE), exist_ok=True)
    with open(REPORT_FILE, "w") as f:
        f.write("\n".join(lines))


if __name__ == "__main__":
    run_tests()
