"""Demo for full RV generation prompt + cleaning flow."""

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

    # Example prompt payloads
    user_payload = build_guide_prompt(topic, original, followup)
    print("Guide payload:", user_payload)
    print("Guide system prompt chars:", len(RV_FOLLOW_UP_GUIDE_SYSTEM_PROMPT))
    print("Validation system prompt chars:", len(RV_FOLLOW_UP_VALIDATION_SYSTEM_PROMPT))

    # Example cleaner usage
    raw_guide = "Guide: You shared that you started painting. Could you tell me more about what contributes to feeling low?"
    raw_validation = "VALIDATION: You mentioned still feeling low even while painting. That sounds really hard, and acknowledging it is an important step."
    print("Clean guide:", clean_guide_text(raw_guide))
    print("Clean validation:", clean_validation_text(raw_validation))

    # Example branch route
    print("Route for reasoner score 0:", route_rv_branch(0))
    print("Route for reasoner score 1:", route_rv_branch(1))


if __name__ == "__main__":
    main()
