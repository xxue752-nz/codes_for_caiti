"""Example: RV reasoner -> guide/validation with adapter routing."""

from src.local_runtime import CaiTIRuntime
from src.parsers import clean_guide_text, clean_validation_text, parse_binary_decision
from src.prompts import RV_GUIDE_PROMPT, RV_REASONER_PROMPT, RV_VALIDATION_PROMPT
from src.router import resolve_adapter


def main() -> None:
    runtime = CaiTIRuntime()

    topic = "Managing mood"
    original = "I feel sad recently."
    followup = "I bought a new jacket yesterday."
    payload = f'{{"Topic": "{topic}", "Original Response": "{original}", "Follow Up Response": "{followup}"}}'

    runtime.activate_adapter(resolve_adapter("task3_reasoner"))
    reason_raw = runtime.generate(RV_REASONER_PROMPT, payload, deterministic=True)
    decision = parse_binary_decision(reason_raw, default="1")
    print("[Reasoner]", reason_raw)
    print("[Decision]", decision)

    if decision == "1":
        guide_raw = runtime.generate(RV_GUIDE_PROMPT, payload, deterministic=True)
        print("[Guide]", clean_guide_text(guide_raw))
    else:
        validation_raw = runtime.generate(RV_VALIDATION_PROMPT, payload, deterministic=True)
        print("[Validation]", clean_validation_text(validation_raw))


if __name__ == "__main__":
    main()
