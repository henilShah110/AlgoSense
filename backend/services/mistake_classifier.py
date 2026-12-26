
from coaching_schemas import MistakeType
from schemas import ExecutionContext


STATUS_CLASSIFICATIONS: dict[str, MistakeType] = {
    "compilation error": "syntax",
    "compile error": "syntax",
    "runtime error": "runtime",
    "time limit exceeded": "complexity",
    "memory limit exceeded": "complexity",
    "wrong answer": "unknown",
}


def classify_execution(
    context: ExecutionContext | None,
) -> MistakeType:

    if context is None:
        return "unknown"

    status = context.status.strip().lower()

    if status in STATUS_CLASSIFICATIONS:
        return STATUS_CLASSIFICATIONS[status]

    if status.startswith("runtime error"):
        return "runtime"

    return "unknown"


def resolve_mistake_type(
    context: ExecutionContext | None,
    model_classification: MistakeType,
) -> MistakeType:

    evidence_classification = classify_execution(
        context
    )

    if evidence_classification != "unknown":
        return evidence_classification

    return model_classification
