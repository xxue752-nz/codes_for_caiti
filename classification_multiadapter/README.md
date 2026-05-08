# Classification Multi-Adapter Flow

This folder contains the prompt and runtime path used by the successful multi-adapter evaluation results.

## Scope

- Task1: Response Analyzer (dimension + score)
- Task2: General Response (Yes/No/Maybe/Question/Stop)
- Task3: RV Reasoner (DECISION 0/1)
- Task4: CBT Stage1/2/3 reasoners

## Prompt and decoding policy

- Prompt source:
  - `src/prompts_full_response_analyzer.py`
  - `src/prompts_full_reflection_validation.py` (reasoner part)
  - `src/prompts_full_cbt.py`
- Decoding:
  - Use deterministic plain-prompt generation
  - `do_sample=False`
  - short `max_new_tokens` for classification/reasoner tasks

## Runtime and parser

- Runtime:
  - `src/local_runtime.py` -> `generate_plain(...)`
- Routing:
  - `src/router.py`
- Parsing:
  - `src/parsers.py`
  - Task2 parser includes numeric fallback `1..5 -> Yes/No/Maybe/Question/Stop`

## Quick demo

From repo root:

```bash
python classification_multiadapter/run_demo.py
```
