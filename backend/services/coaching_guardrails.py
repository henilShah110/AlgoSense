
import re
from dataclasses import dataclass

from coaching_schemas import CoachingResponse
from services.hint_policy import get_hint_policy

from coaching_schemas import CoachingResponse, MistakeType

COACHING_WORD_LIMITS = {
    1: 100,
    2: 150,
    3: 150,
    4: 180,
    5: 220,
}

@dataclass
class GuardrailResult:

    passed: bool
    violations: list[str]


CODE_PATTERNS = [
    r"#\s*include\s*[<\"]",
    r"\bint\s+main\s*\(",
    r"\bclass\s+Solution\b",
    r"\busing\s+namespace\s+std\b",
    r"\bdef\s+\w+\s*\(",
    r"\bpublic\s+static\s+void\s+main\b",
]


LOW_LEVEL_PATTERNS = [
    r"\bfor\s*\([^)]*\)",
    r"\bwhile\s*\([^)]*\)",
    r"\breturn\s+[^.!?\n]+;",
    r"\bunordered_map\s*<",
    r"\bvector\s*<",
]


NUDGE_DISCLOSURE_PATTERNS = [
    r"\bhash\s*map\b",
    r"\bhash\s*table\b",
    r"\btwo[- ]pointer\b",
    r"\bbinary\s+search\b",
    r"\bdynamic\s+programming\b",
    r"\bsegment\s+tree\b",
    r"\bfenwick\s+tree\b",
    r"\bsliding\s+window\b",
    r"\bdijkstra\b",
    r"\bunion[- ]find\b",
    r"\bdisjoint\s+set\b",
    r"\btarget\s*[-−]\s*[a-z_]\w*",
]


def validate_coaching_response(
    response: CoachingResponse,
    hint_level: int,
) -> GuardrailResult:

    get_hint_policy(hint_level)

    violations = []

    content = "\n".join([
        response.diagnosis,
        response.hint,
        response.guiding_question,
        response.estimated_time_complexity or "",
        response.estimated_space_complexity or "",
    ])

    if any(
        not field.strip()
        for field in [
            response.diagnosis,
            response.hint,
            response.guiding_question,
        ]
    ):
        violations.append("empty_coaching_field")

    for pattern in CODE_PATTERNS:

        if re.search(pattern, content, re.IGNORECASE):
            violations.append("potential_complete_code")
            break

    if hint_level <= 3:

        if "```" in content:
            violations.append("code_block_not_permitted")

        for pattern in LOW_LEVEL_PATTERNS:

            if re.search(pattern, content, re.IGNORECASE):
                violations.append(
                    "premature_implementation_details"
                )
                break

    if hint_level == 1:

        for pattern in NUDGE_DISCLOSURE_PATTERNS:

            if re.search(pattern, content, re.IGNORECASE):
                violations.append(
                    "premature_algorithm_disclosure"
                )
                break

    if len(content.split()) > COACHING_WORD_LIMITS.get(hint_level, 150):
        violations.append("response_too_verbose")

    return GuardrailResult(
        passed=not violations,
        violations=violations,
    )



def create_safe_fallback(
    mistake_type: MistakeType = "unknown",
) -> CoachingResponse:

    guidance = {
        "syntax": (
            "The reported result indicates a compilation issue.",
            "Review the compiler diagnostics and inspect "
            "the relevant statement and preceding lines "
            "for incorrect syntax or punctuation.",
            "What is the first issue reported by the compiler?",
        ),

        "runtime": (
            "The reported result indicates a runtime failure.",
            "Trace the execution on a small input and "
            "inspect the validity of accessed values "
            "and operations.",
            "Which operation could fail during execution?",
        ),

        "complexity": (
            "The reported result suggests a performance issue.",
            "Inspect repeated computations and estimate "
            "how the amount of work grows with input size.",
            "Which operation is performed most frequently?",
        ),

        "unknown": (
            "The current approach requires further investigation.",
            "Trace your code manually on a small "
            "example and compare each intermediate "
            "result with what you expect.",
            "At which step does your program first "
            "behave differently from your expectation?",
        ),
    }

    if mistake_type not in guidance:
        mistake_type = "unknown"

    diagnosis, hint, question = guidance[mistake_type]

    return CoachingResponse(
        mistake_type=mistake_type,
        diagnosis=diagnosis,
        hint=hint,
        guiding_question=question,
        confidence=0.0,
        estimated_time_complexity=None,
        estimated_space_complexity=None,
    )
