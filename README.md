# codes_for_caiti

Clean reference code for CaiTI task integration and deployment.

This repository now contains both:

- full prompt snapshots from the adjusted production code
- the prompt/parse/runtime path that produced the current best stable results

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

## Folder split (production-success paths)

- `classification_multiadapter/`
  - Multi-adapter classification/reasoner path that matched successful evaluation
  - Uses plain-prompt deterministic inference
- `generative_complex/`
  - Complex prompt generation path for RV Guide/Validation
  - Uses strict post-cleaning and <=3 sentence output cap

## Shared source modules

- `src/prompts_full_response_analyzer.py`: full prompt snapshot from `LLM_therapist/src/response_analyzer.py`
- `src/prompts_full_reflection_validation.py`: full prompt snapshot from `LLM_therapist/src/reflection_validation.py`
- `src/prompts_full_cbt.py`: full prompt snapshot from `LLM_therapist/src/CBT.py` (prompt constants)
- `src/parsers.py`: robust parsing (includes Task2 numeric fallback 1..5) and text cleaning utilities
- `src/generative_rv_full.py`: full RV generative prompt/cleaning logic (includes <=3 sentence cap)
- `src/router.py`: task-to-adapter routing map
- `src/local_runtime.py`: minimal local PEFT hot-swap runtime (`generate_plain` + chat-template `generate`)
- `classification_multiadapter/run_demo.py`: RV reasoner -> branch demo using successful path
- `generative_complex/run_demo.py`: complex prompt + cleaner demo

## Install

```bash
pip install torch transformers peft accelerate bitsandbytes
```

## Quick start (local)

```bash
export HF_REPO_ID=xxue752/caiti_best_model
export BASE_MODEL=meta-llama/Llama-3.2-3B-Instruct
python classification_multiadapter/run_demo.py
```

Or run by folder:

```bash
python classification_multiadapter/run_demo.py
python generative_complex/run_demo.py
```

## Notes

- For classification/reasoner tasks, use deterministic plain-prompt decoding (`do_sample=False`).
- For RV generation tasks, use the full prompts plus strict cleaning and keep outputs concise (<=3 sentences).
- Task2 parser includes numeric fallback (`1..5 -> Yes/No/Maybe/Question/Stop`) for compressed model compatibility.
- Full prompts are intentionally verbose and mirror adjusted deployment versions for traceability.
