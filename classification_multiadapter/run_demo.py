"""Demo: successful multi-adapter classification path.

Reasoner uses plain prompt + deterministic decoding.
Guide/validation generation is routed by reasoner decision.
"""

from src.local_runtime import CaiTIRuntime
from src.parsers import clean_guide_text, clean_validation_text, parse_binary_decision
from src.prompts_full_reflection_validation import RV_FOLLOW_UP_SYSTEM_REASONER_PROMPT
from src.generative_rv_full import (
    RV_FOLLOW_UP_GUIDE_SYSTEM_PROMPT,
    RV_FOLLOW_UP_VALIDATION_SYSTEM_PROMPT,
    build_guide_prompt,
    build_validation_prompt,
)
from src.router import resolve_adapter


def main() -> None:
    runtime = CaiTIRuntime()

    topic = "Managing mood"
    original = "I feel sad recently."
    followup = "I bought a new jacket yesterday."

    payload_reasoner = (
        f'{{"Topic": "{topic}", "Original Response": "{original}", "Follow Up Response": "{followup}"}}'
    )
    payload_guide = build_guide_prompt(topic, original, followup)
    payload_validation = build_validation_prompt(topic, original, followup)

    runtime.activate_adapter(resolve_adapter("task3_reasoner"))
    reason_raw = runtime.generate_plain(
        f"{RV_FOLLOW_UP_SYSTEM_REASONER_PROMPT}\n{payload_reasoner}",
        max_new_tokens=8,
    )
    decision = parse_binary_decision(reason_raw, default="1")
    print("[Reasoner]", reason_raw)
    print("[Decision]", decision)

    if decision == "1":
        guide_raw = runtime.generate(RV_FOLLOW_UP_GUIDE_SYSTEM_PROMPT, payload_guide, deterministic=True)
        print("[Guide]", clean_guide_text(guide_raw))
    else:
        validation_raw = runtime.generate(
            RV_FOLLOW_UP_VALIDATION_SYSTEM_PROMPT,
            payload_validation,
            deterministic=True,
        )
        print("[Validation]", clean_validation_text(validation_raw))


if __name__ == "__main__":
    main()
