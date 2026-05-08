"""Demo: complex prompt + strict cleaner for RV generation."""

from src.generative_rv_full import (
    RV_FOLLOW_UP_GUIDE_SYSTEM_PROMPT,
    RV_FOLLOW_UP_VALIDATION_SYSTEM_PROMPT,
    build_guide_prompt,
    build_validation_prompt,
    clean_guide_text,
    clean_validation_text,
    route_rv_branch,
)


def main() -> None:
    topic = "Managing mood"
    original = "I am sad recently."
    followup = "I started painting, but I still feel low."

    guide_payload = build_guide_prompt(topic, original, followup)
    validation_payload = build_validation_prompt(topic, original, followup)

    print("Guide prompt chars:", len(RV_FOLLOW_UP_GUIDE_SYSTEM_PROMPT))
    print("Validation prompt chars:", len(RV_FOLLOW_UP_VALIDATION_SYSTEM_PROMPT))
    print("Guide payload:", guide_payload)
    print("Validation payload:", validation_payload)

    raw_guide = (
        "Guide: You shared that you started painting recently. "
        "Since you mentioned feeling low, could you share more about what contributes to that feeling?"
    )
    raw_validation = (
        "VALIDATION: You mentioned still feeling low while trying painting. "
        "It makes sense this feels heavy, and noticing it is an important first step."
    )

    print("Clean guide:", clean_guide_text(raw_guide))
    print("Clean validation:", clean_validation_text(raw_validation))
    print("Route(decision=0):", route_rv_branch(0))
    print("Route(decision=1):", route_rv_branch(1))


if __name__ == "__main__":
    main()
