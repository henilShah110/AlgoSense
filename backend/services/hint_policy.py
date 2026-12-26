
from dataclasses import dataclass


@dataclass(frozen=True)
class HintPolicy:
    level: int
    name: str
    instructions: str


HINT_POLICIES = {
    1: HintPolicy(
        level=1,
        name="Nudge",
        instructions=(
            "Provide a small conceptual nudge. "
            "Do not introduce the target algorithm, "
            "specific data structure, pseudocode, "
            "or implementation steps."
        ),
    ),
    2: HintPolicy(
        level=2,
        name="Direction",
        instructions=(
            "Identify a useful observation or property. "
            "Guide the student toward a technique. "
            "Do not reveal the complete algorithm "
            "or exact implementation."
        ),
    ),
    3: HintPolicy(
        level=3,
        name="Approach",
        instructions=(
            "Explain the relevant algorithmic insight "
            "and outline the next logical steps. "
            "Do not provide complete pseudocode "
            "or a complete implementation."
        ),
    ),
    4: HintPolicy(
        level=4,
        name="Implementation",
        instructions=(
            "Provide targeted implementation guidance. "
            "Small pseudocode fragments are permitted. "
            "Focus on the student's specific mistake. "
            "Do not provide a complete implementation."
        ),
    ),
    5: HintPolicy(
        level=5,
        name="Walkthrough",
        instructions=(
            "Provide a detailed conceptual walkthrough "
            "of the algorithm, correctness and complexity. "
            "Do not provide complete executable code."
        ),
    ),
}


def get_hint_policy(level: int) -> HintPolicy:
    if level not in HINT_POLICIES:
        raise ValueError(f"Invalid hint level: {level}")

    return HINT_POLICIES[level]


def resolve_hint_level(
    requested_level: int,
    previous_levels: list[int],
) -> int:

    get_hint_policy(requested_level)

    for level in previous_levels:
        get_hint_policy(level)

    highest_previous = max(previous_levels, default=0)

    maximum_allowed = min(
        highest_previous + 1,
        5,
    )

    return min(
        requested_level,
        maximum_allowed,
    )
