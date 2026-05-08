# Generative Complex-Prompt Flow

This folder contains the successful complex prompt path for RV Guide and RV Validation generation.

## Scope

- RV Guide generation (`reasoner decision = 1`)
- RV Validation generation (`reasoner decision = 0`)

## Prompt and cleaning policy

- Prompt source:
  - `src/generative_rv_full.py`
- Prompt style:
  - full/verbose system prompts (paper-aligned constraints)
- Cleaning:
  - strict post-cleaning for leaked headers/meta text
  - concise output cap: at most 3 sentences

## Decoding policy

- chat-template generation
- deterministic decode (`do_sample=False`)
- slightly increased token budget to avoid truncation in long responses

## Quick demo

From repo root:

```bash
python generative_complex/run_demo.py
```
