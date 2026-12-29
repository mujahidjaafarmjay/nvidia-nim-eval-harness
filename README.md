# NVIDIA NIM LLM Evaluation Harness

A lightweight, **zero-dependency** Python evaluation harness for benchmarking **NVIDIA NIM** models (`https://integrate.api.nvidia.com/v1`) on real-world software engineering and AI evaluation tasks.

Built by [Mujahid Jaafar](https://github.com/mujahidjaafarmjay) to demonstrate hands-on LLM evaluation, rubric design, Python code-review checks, and clean API integration.

---

## Features
- **Zero external packages required** — uses Python's standard library (`urllib`, `ast`, `json`, `argparse`, `unittest`).
- **Objective rubric scoring:**
  - Python syntax validation via `ast.parse()`
  - Required / forbidden concept & substring checks
  - Strict raw JSON schema verification (catches unwanted markdown fences)
  - Word-budget / conciseness enforcement
- **Performance telemetry:** Tracks latency (ms) and prompt/completion token usage per task.
- **Automated reporting:** Saves both `results/eval_report.json` and a readable Markdown leaderboard (`results/eval_report.md`).
- **Safe credential handling:** Reads `NVIDIA_API_KEY` from the environment (no hardcoded keys).

---

## Tasks Included (`tasks.json`)
| Task ID | Category | What It Tests |
| :--- | :--- | :--- |
| `py_mutable_default_bug` | `code_review` | Identifies mutable default argument bug + valid fix |
| `py_on_duplicates` | `algorithms` | Writes O(n) order-preserving duplicate finder + edge case handling |
| `structured_json_constraint` | `instruction_following` | Strict raw JSON with exact keys and zero markdown fences |
| `py_late_binding_closure` | `code_review` | Explains late-binding closure behavior and provides fix |
| `llm_eval_rubric_check` | `llm_evaluation` | Diagnoses `.sort().reverse()` `AttributeError` concisely |

---

## Quick Start

### 1. Set your free NVIDIA NIM API key
Get a free key from [build.nvidia.com](https://build.nvidia.com), then export it:

**Windows (PowerShell):**
```powershell
$env:NVIDIA_API_KEY = "nvapi-YOUR_KEY_HERE"
```

**macOS / Linux:**
```bash
export NVIDIA_API_KEY="nvapi-YOUR_KEY_HERE"
```

### 2. List available NIM models on your account
```bash
python eval_harness.py --list-models
```

### 3. Run the evaluation benchmark
```bash
python eval_harness.py --models nvidia/nemotron-3.5-lightning-30b-a3b,z-ai/glm-5.3-flash
```

Reports are written to:
- `results/eval_report.md`
- `results/eval_report.json`

### 4. Run unit tests (no API key needed)
```bash
python -m unittest discover -s tests -v
```

---

## License
MIT
