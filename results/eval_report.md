# NVIDIA NIM Evaluation Report

Generated: `2026-12-29T15:56:19.506860+00:00`  
Endpoint: `https://integrate.api.nvidia.com/v1`

## Model Leaderboard

| Model | Pass Rate | Avg Score | Avg Latency | Tokens (In / Out) |
| :--- | :---: | :---: | :---: | :---: |
| `nvidia/nemotron-3.5-lightning-30b-a3b` | 0/5 (0%) | 0.45 | 14303 ms | 385 / 2560 |
| `z-ai/glm-5.3-flash` | 0/5 (0%) | 0.00 | 90624 ms | 0 / 0 |

## Task-Level Breakdown

| Model | Task | Category | Score | Status | Latency | Notes |
| :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| `nvidia/nemotron-3.5-lightning-30b-a3b` | Spot mutable default argument bug (`py_mutable_default_bug`) | `code_review` | 0.75 | FAIL | 27694 ms | Failed: within_max_words(220) |
| `nvidia/nemotron-3.5-lightning-30b-a3b` | O(n) duplicate detection with edge cases (`py_on_duplicates`) | `algorithms` | 0.25 | FAIL | 11073 ms | Failed: includes:def find_duplicates, within_max_words(180), valid_python_syntax |
| `nvidia/nemotron-3.5-lightning-30b-a3b` | Strict JSON schema output (no fences) (`structured_json_constraint`) | `instruction_following` | 0.33 | FAIL | 10961 ms | Failed: valid_raw_json, has_required_json_keys |
| `nvidia/nemotron-3.5-lightning-30b-a3b` | Late-binding closure in loop (`py_late_binding_closure`) | `code_review` | 0.25 | FAIL | 9318 ms | Failed: includes:late, includes_any_key_concept, within_max_words(180) |
| `nvidia/nemotron-3.5-lightning-30b-a3b` | Rubric-based bug & hallucination review (`llm_eval_rubric_check`) | `llm_evaluation` | 0.67 | FAIL | 12471 ms | Failed: within_max_words(120) |
| `z-ai/glm-5.3-flash` | Spot mutable default argument bug (`py_mutable_default_bug`) | `code_review` | 0.00 | ERROR | 90504 ms | The read operation timed out |
| `z-ai/glm-5.3-flash` | O(n) duplicate detection with edge cases (`py_on_duplicates`) | `algorithms` | 0.00 | ERROR | 90507 ms | The read operation timed out |
| `z-ai/glm-5.3-flash` | Strict JSON schema output (no fences) (`structured_json_constraint`) | `instruction_following` | 0.00 | ERROR | 90538 ms | The read operation timed out |
| `z-ai/glm-5.3-flash` | Late-binding closure in loop (`py_late_binding_closure`) | `code_review` | 0.00 | ERROR | 91035 ms | The read operation timed out |
| `z-ai/glm-5.3-flash` | Rubric-based bug & hallucination review (`llm_eval_rubric_check`) | `llm_evaluation` | 0.00 | ERROR | 90538 ms | The read operation timed out |
