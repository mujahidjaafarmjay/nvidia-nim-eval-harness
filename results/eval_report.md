# NVIDIA NIM Evaluation Report

Generated: `2026-12-29T15:25:35.486152+00:00`  
Endpoint: `https://integrate.api.nvidia.com/v1`

## Model Leaderboard

| Model | Pass Rate | Avg Score | Avg Latency | Tokens (In / Out) |
| :--- | :---: | :---: | :---: | :---: |
| `nvidia/nemotron-3.5-lightning-30b-a3b` | 1/5 (20%) | 0.63 | 11492 ms | 385 / 2344 |

## Task-Level Breakdown

| Model | Task | Category | Score | Status | Latency | Notes |
| :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| `nvidia/nemotron-3.5-lightning-30b-a3b` | Spot mutable default argument bug (`py_mutable_default_bug`) | `code_review` | 0.75 | FAIL | 7947 ms | Failed: within_max_words(220) |
| `nvidia/nemotron-3.5-lightning-30b-a3b` | O(n) duplicate detection with edge cases (`py_on_duplicates`) | `algorithms` | 0.25 | FAIL | 21573 ms | Failed: includes:def find_duplicates, within_max_words(180), valid_python_syntax |
| `nvidia/nemotron-3.5-lightning-30b-a3b` | Strict JSON schema output (no fences) (`structured_json_constraint`) | `instruction_following` | 1.00 | PASS | 5646 ms | All checks passed |
| `nvidia/nemotron-3.5-lightning-30b-a3b` | Late-binding closure in loop (`py_late_binding_closure`) | `code_review` | 0.50 | FAIL | 13072 ms | Failed: includes:late, within_max_words(180) |
| `nvidia/nemotron-3.5-lightning-30b-a3b` | Rubric-based bug & hallucination review (`llm_eval_rubric_check`) | `llm_evaluation` | 0.67 | FAIL | 9222 ms | Failed: within_max_words(120) |
