"""Zero-dependency Python evaluation harness for NVIDIA NIM APIs.

Evaluates one or more NVIDIA NIM models against rubric-based tasks covering:
- Python code review & bug detection
- Algorithm design & edge cases
- Strict JSON instruction following
- LLM output evaluation & hallucination resistance

Usage:
    python eval_harness.py --list-models
    python eval_harness.py --models nvidia/nemotron-3.5-lightning-30b-a3b
    python eval_harness.py --models model_a,model_b --output-dir results
"""

from __future__ import annotations

import argparse
import ast
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

NVIDIA_BASE_URL = os.environ.get("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1").rstrip("/")
DEFAULT_MODELS = [
    "nvidia/nemotron-3.5-lightning-30b-a3b",
    "z-ai/glm-5.3-flash",
]


@dataclass
class TaskResult:
    model: str
    task_id: str
    category: str
    title: str
    passed: bool
    score: float
    latency_ms: int
    prompt_tokens: int
    completion_tokens: int
    check_details: dict[str, bool]
    response_preview: str
    error: str | None = None
    used_reasoning_fallback: bool = False


def get_api_key() -> str:
    """Read NVIDIA_API_KEY from environment (or Windows HKCU\\Environment fallback)."""
    key = os.environ.get("NVIDIA_API_KEY", "").strip()
    if key:
        return key
    if sys.platform == "win32":
        try:
            import winreg

            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Environment") as reg:
                val, _ = winreg.QueryValueEx(reg, "NVIDIA_API_KEY")
                if val:
                    return str(val).strip()
        except OSError:
            pass
    return ""


def call_nim(path: str, api_key: str, payload: dict[str, Any] | None = None, timeout: int = 90) -> dict[str, Any]:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(
        f"{NVIDIA_BASE_URL}{path}",
        data=data,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
        method="POST" if data is not None else "GET",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def extract_python_block(text: str) -> str | None:
    match = re.search(r"```(?:python|py)?\s*\n(.*?)```", text, flags=re.DOTALL | re.IGNORECASE)
    if match:
        return match.group(1).strip()
    if "def " in text:
        return text.strip()
    return None


def score_response(text: str, checks: dict[str, Any]) -> tuple[float, bool, dict[str, bool]]:
    """Evaluate a model response objectively against task rubric checks."""
    details: dict[str, bool] = {}
    lower = text.lower()

    if "must_include_all" in checks:
        for kw in checks["must_include_all"]:
            details[f"includes:{kw}"] = kw.lower() in lower

    if "must_include_any" in checks:
        terms = checks["must_include_any"]
        details["includes_any_key_concept"] = any(t.lower() in lower for t in terms)

    if "forbid_substrings" in checks:
        for bad in checks["forbid_substrings"]:
            details[f"forbids:{bad}"] = bad not in text

    if "max_words" in checks:
        word_count = len(text.split())
        details[f"within_max_words({checks['max_words']})"] = word_count <= int(checks["max_words"])

    if checks.get("extract_python_ast"):
        code = extract_python_block(text)
        valid_ast = False
        if code:
            try:
                ast.parse(code)
                valid_ast = True
            except SyntaxError:
                valid_ast = False
        details["valid_python_syntax"] = valid_ast

    if checks.get("require_raw_json"):
        parsed_ok = False
        keys_ok = True
        try:
            obj = json.loads(text.strip())
            parsed_ok = isinstance(obj, dict)
            if parsed_ok and "required_json_keys" in checks:
                keys_ok = all(k in obj for k in checks["required_json_keys"])
        except json.JSONDecodeError:
            parsed_ok = False
            keys_ok = False
        details["valid_raw_json"] = parsed_ok
        if "required_json_keys" in checks:
            details["has_required_json_keys"] = keys_ok

    if not details:
        return 1.0, True, {}

    passed_count = sum(1 for v in details.values() if v)
    score = round(passed_count / len(details), 3)
    return score, all(details.values()), details


def evaluate_model(
    model: str,
    tasks: list[dict[str, Any]],
    api_key: str,
    max_tokens: int = 2048,
    temperature: float = 0.0,
    timeout: int = 45,
) -> list[TaskResult]:
    results: list[TaskResult] = []
    for task in tasks:
        payload = {
            "model": model,
            "messages": [
                {
                    "role": "system",
                    "content": "You are a precise software engineering and Python evaluation assistant. Follow formatting rules strictly.",
                },
                {"role": "user", "content": task["prompt"]},
            ],
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        start = time.perf_counter()
        try:
            resp = call_nim("/chat/completions", api_key=api_key, payload=payload, timeout=timeout)
            latency_ms = int((time.perf_counter() - start) * 1000)
            choice = (resp.get("choices") or [{}])[0]
            msg = choice.get("message") or {}
            final_content = (msg.get("content") or "").strip()
            used_fallback = False
            if not final_content:
                final_content = (msg.get("reasoning_content") or "").strip()
                used_fallback = bool(final_content)
            content = final_content
            usage = resp.get("usage") or {}
            score, passed, details = score_response(content, task.get("checks", {}))
            if used_fallback:
                details["no_reasoning_truncation"] = False
                passed = False
                score = round(sum(1 for v in details.values() if v) / len(details), 3)
            preview = content[:240].replace("\n", " ") + ("..." if len(content) > 240 else "")
            results.append(
                TaskResult(
                    model=model,
                    task_id=task["id"],
                    category=task["category"],
                    title=task["title"],
                    passed=passed,
                    score=score,
                    latency_ms=latency_ms,
                    prompt_tokens=int(usage.get("prompt_tokens", 0)),
                    completion_tokens=int(usage.get("completion_tokens", 0)),
                    check_details=details,
                    response_preview=preview,
                    used_reasoning_fallback=used_fallback,
                )
            )
            tag = "TRUNC" if used_fallback else ("PASS" if passed else "PARTIAL")
            print(f"  [{tag}] {task['id']} | score={score:.2f} | {latency_ms}ms")
        except urllib.error.HTTPError as exc:
            latency_ms = int((time.perf_counter() - start) * 1000)
            err_text = exc.read().decode("utf-8", errors="replace")[:240]
            results.append(
                TaskResult(
                    model=model,
                    task_id=task["id"],
                    category=task["category"],
                    title=task["title"],
                    passed=False,
                    score=0.0,
                    latency_ms=latency_ms,
                    prompt_tokens=0,
                    completion_tokens=0,
                    check_details={},
                    response_preview="",
                    error=f"HTTP {exc.code}: {err_text}",
                )
            )
            print(f"  [ERROR] {task['id']} | HTTP {exc.code} | {latency_ms}ms")
        except Exception as exc:
            latency_ms = int((time.perf_counter() - start) * 1000)
            results.append(
                TaskResult(
                    model=model,
                    task_id=task["id"],
                    category=task["category"],
                    title=task["title"],
                    passed=False,
                    score=0.0,
                    latency_ms=latency_ms,
                    prompt_tokens=0,
                    completion_tokens=0,
                    check_details={},
                    response_preview="",
                    error=str(exc),
                )
            )
            print(f"  [ERROR] {task['id']} | {exc} | {latency_ms}ms")
    return results


def build_markdown_report(results: list[TaskResult], generated_at: str) -> str:
    by_model: dict[str, list[TaskResult]] = {}
    for r in results:
        by_model.setdefault(r.model, []).append(r)

    lines = [
        "# NVIDIA NIM Evaluation Report",
        "",
        f"Generated: `{generated_at}`  ",
        f"Endpoint: `{NVIDIA_BASE_URL}`",
        "",
        "## Model Leaderboard",
        "",
        "| Model | Pass Rate | Avg Score | Avg Latency | Tokens (In / Out) |",
        "| :--- | :---: | :---: | :---: | :---: |",
    ]

    for model, items in by_model.items():
        total = len(items)
        passed = sum(1 for i in items if i.passed)
        avg_score = sum(i.score for i in items) / total if total else 0.0
        avg_latency = int(sum(i.latency_ms for i in items) / total) if total else 0
        in_tok = sum(i.prompt_tokens for i in items)
        out_tok = sum(i.completion_tokens for i in items)
        lines.append(
            f"| `{model}` | {passed}/{total} ({(passed/total*100):.0f}%) | {avg_score:.2f} | {avg_latency} ms | {in_tok} / {out_tok} |"
        )

    lines.extend([
        "",
        "## Task-Level Breakdown",
        "",
        "| Model | Task | Category | Score | Status | Latency | Notes |",
        "| :--- | :--- | :--- | :---: | :---: | :---: | :--- |",
    ])

    for r in results:
        if r.error:
            status = "ERROR"
            notes = r.error.replace("|", "\\|")[:80]
        else:
            status = "PASS" if r.passed else "FAIL"
            failed_checks = [k for k, v in r.check_details.items() if not v]
            notes = "All checks passed" if not failed_checks else f"Failed: {', '.join(failed_checks)}"
        lines.append(
            f"| `{r.model}` | {r.title} (`{r.task_id}`) | `{r.category}` | {r.score:.2f} | {status} | {r.latency_ms} ms | {notes} |"
        )

    lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluate NVIDIA NIM models with rubric-based checks.")
    parser.add_argument("--tasks", default="tasks.json", help="Path to tasks JSON file.")
    parser.add_argument("--models", default=",".join(DEFAULT_MODELS), help="Comma-separated NIM model IDs.")
    parser.add_argument("--max-tokens", type=int, default=2048, help="Max completion tokens per task (higher avoids reasoning truncation).")
    parser.add_argument("--timeout", type=int, default=45, help="Per-request HTTP timeout in seconds.")
    parser.add_argument("--output-dir", default="results", help="Directory to write JSON and Markdown reports.")
    parser.add_argument("--list-models", action="store_true", help="List available models from NVIDIA NIM API.")
    args = parser.parse_args()

    api_key = get_api_key()
    if not api_key:
        print("ERROR: NVIDIA_API_KEY is not set. Export it in your environment and retry.", file=sys.stderr)
        return 1

    if args.list_models:
        data = call_nim("/models", api_key=api_key, timeout=args.timeout)
        for m in data.get("data", []):
            print(m.get("id"))
        return 0

    tasks_path = Path(args.tasks)
    tasks = json.loads(tasks_path.read_text(encoding="utf-8"))
    models = [m.strip() for m in args.models.split(",") if m.strip()]

    all_results: list[TaskResult] = []
    for model in models:
        print(f"\nEvaluating model: {model} ({len(tasks)} tasks)")
        all_results.extend(evaluate_model(model, tasks, api_key=api_key, max_tokens=args.max_tokens, timeout=args.timeout))

    generated_at = datetime.now(timezone.utc).isoformat()
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    json_path = out_dir / "eval_report.json"
    md_path = out_dir / "eval_report.md"

    json_path.write_text(
        json.dumps(
            {
                "generated_at": generated_at,
                "endpoint": NVIDIA_BASE_URL,
                "results": [asdict(r) for r in all_results],
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    md_path.write_text(build_markdown_report(all_results, generated_at), encoding="utf-8")

    print(f"\nSaved JSON report: {json_path}")
    print(f"Saved Markdown report: {md_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
