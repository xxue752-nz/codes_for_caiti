# codes_for_caiti

Clean reference code for CaiTI task integration and deployment.

This repository now contains both:

- compact deployment-oriented utilities
- full prompt snapshots from the adjusted production code

It focuses on:

- prompt design used by each CaiTI task
- output parsing and post-processing logic
- task-to-adapter routing for deployment
- a minimal local runtime for hot-swap LoRA inference

## What this repo is for

This code is for engineers who want to quickly understand:

1. which prompt applies to which task
2. how each task output is parsed
3. how to route to the right adapter at inference time
4. how to plug the logic into deployment backends

## Task and adapter mapping

Artifacts are expected from:

- `xxue752/caiti_best_model` on Hugging Face

Default adapter routing:

- Task 1 (`task1`) -> `adapters/task1_response_analyzer`
- Task 2 (`task2`) -> `adapters/task2_general_response`
- Task 3 RV reasoner (`task3_reasoner`) -> `adapters/task3_rv_reasoner`
- Task 4 CBT stage 1 (`task4_stage1`) -> `adapters/task4_cbt_stage1`
- Task 4 CBT stage 2 (`task4_stage2`) -> `adapters/task4_cbt_stage2`
- Task 4 CBT stage 3 (`task4_stage3`) -> `adapters/task4_cbt_stage3`

## Repository layout

- `src/prompts.py`: compact prompts for quick onboarding
- `src/prompts_full_response_analyzer.py`: full prompt snapshot from `LLM_therapist/src/response_analyzer.py`
- `src/prompts_full_reflection_validation.py`: full prompt snapshot from `LLM_therapist/src/reflection_validation.py`
- `src/prompts_full_cbt.py`: full prompt snapshot from `LLM_therapist/src/CBT.py` (prompt constants)
- `src/parsers.py`: robust parsing and text cleaning utilities
- `src/generative_rv_full.py`: full RV generative prompt/cleaning logic from `generate_rv_guide.py` + `generate_rv_validation.py`
- `src/router.py`: task-to-adapter routing map
- `src/local_runtime.py`: minimal local PEFT hot-swap runtime
- `examples/demo_rv.py`: RV reasoner/guide/validation usage example
- `examples/demo_rv_generation.py`: full RV generation prompt and cleaning demo

## Install

```bash
pip install torch transformers peft accelerate bitsandbytes
```

## Quick start (local)

```bash
export HF_REPO_ID=xxue752/caiti_best_model
export BASE_MODEL=meta-llama/Llama-3.2-3B-Instruct
python examples/demo_rv.py
```

## Notes

- For classification tasks, use deterministic decoding (`do_sample=False`).
- For RV generation tasks, strict output cleaning is recommended.
- Task2 parser includes numeric fallback (`1 -> Yes`, `2 -> No`) for compressed model compatibility.
- Full prompts are intentionally verbose and mirror adjusted deployment versions for traceability.
