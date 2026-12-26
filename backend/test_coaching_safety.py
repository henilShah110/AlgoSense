
from types import SimpleNamespace
from unittest.mock import patch
from uuid import uuid4

from coaching_schemas import CoachingResponse

from services.coaching_context import (
    aggregate_coaching_context,
)
from services.coaching_guardrails import (
    validate_coaching_response,
    create_safe_fallback,
)
from services.coaching_service import (
    generate_coaching_response,
)


def make_response(hint, **changes):

    data = {
        "mistake_type": "logical",
        "diagnosis": "Repeated computation detected.",
        "hint": hint,
        "guiding_question": "What can you reuse?",
        "confidence": 0.8,
        "estimated_time_complexity": "O(n^2)",
        "estimated_space_complexity": "O(1)",
    }

    data.update(changes)

    return CoachingResponse.model_validate(data)


def test_context_aggregation():

    rows = [
        SimpleNamespace(
            hint_content=f"Hint {i}",
            hint_level=2,
        )
        for i in range(5, 0, -1)
    ]

    with patch(
        "services.coaching_context.HintRepository"
    ) as repository:

        instance = repository.return_value

        instance.get_history.return_value = rows
        instance.get_highest_hint_level.return_value = 4

        sid = uuid4()

        context = aggregate_coaching_context(
            db=None,
            session_id=sid,
            user_identifier="local-user",
        )

        assert context.previous_levels == [4]

        assert context.previous_hints == [
            "Hint 1",
            "Hint 2",
            "Hint 3",
            "Hint 4",
            "Hint 5",
        ]

        instance.get_history.assert_called_once_with(
            user_identifier="local-user",
            session_id=sid,
            limit=5,
        )

        instance.get_highest_hint_level.assert_called_once_with(
            session_id=sid,
            user_identifier="local-user",
        )

        instance.get_history.return_value = [
            SimpleNamespace(
                hint_content="x" * 5000,
                hint_level=1,
            )
            for _ in range(5)
        ]

        context = aggregate_coaching_context(
            db=None,
            session_id=sid,
            user_identifier="local-user",
        )

        assert all(
            len(hint) <= 1000
            for hint in context.previous_hints
        )

        assert sum(
            len(hint)
            for hint in context.previous_hints
        ) <= 4000

        instance.get_history.return_value = []
        instance.get_highest_hint_level.return_value = 0

        context = aggregate_coaching_context(
            db=None,
            session_id=sid,
            user_identifier="local-user",
        )

        assert context.previous_hints == []
        assert context.previous_levels == []

    print("PASS: Historical context and budget")


def test_guardrails():

    safe = make_response(
        "Think about avoiding repeated work."
    )

    assert validate_coaching_response(
        safe, 1
    ).passed

    leakage = make_response(
        "Use a hash map to find the complement."
    )

    result = validate_coaching_response(
        leakage, 1
    )

    assert not result.passed

    assert (
        "premature_algorithm_disclosure"
        in result.violations
    )

    assert validate_coaching_response(
        leakage, 3
    ).passed

    complete_code = make_response(
        "int main() { return 0; }"
    )

    for level in range(1, 6):

        assert not validate_coaching_response(
            complete_code, level
        ).passed

    code_block = make_response(
        "```cpp\nx++;\n```"
    )

    assert not validate_coaching_response(
        code_block, 2
    ).passed

    assert validate_coaching_response(
        code_block, 4
    ).passed

    verbose = make_response(
        "word " * 160
    )

    assert not validate_coaching_response(
        verbose, 3
    ).passed

    diagnosis_leak = make_response(
        "Think about repeated work.",
        diagnosis="Use dynamic programming.",
    )

    assert not validate_coaching_response(
        diagnosis_leak, 1
    ).passed

    question_leak = make_response(
        "Think about repeated work.",
        guiding_question="Can you use binary search?",
    )

    assert not validate_coaching_response(
        question_leak, 1
    ).passed

    print("PASS: Solution leakage guardrails")


def test_safe_fallback():

    fallback = create_safe_fallback()

    assert fallback.confidence == 0.0

    for level in range(1, 6):

        assert validate_coaching_response(
            fallback, level
        ).passed

    print("PASS: Safe fallback validation")


def test_pipeline_guardrail_integration():

    unsafe_response = make_response(
        "Use a hash map."
    )

    with patch(
        "services.coaching_service.llm."
        "generate_structured_response",
        return_value=unsafe_response,
    ) as mock:

        response = generate_coaching_response(
            problem_statement="Two Sum",
            code="Student code",
            question="Help me",
            hint_level=1,
        )

        assert response == create_safe_fallback()

        mock.assert_called_once()

    print("PASS: Guardrail pipeline integration")

def test_optimized_guardrails():

    verbose = make_response(
        "word " * 180
    )

    assert validate_coaching_response(
        verbose, 5
    ).passed

    assert not validate_coaching_response(
        verbose, 3
    ).passed

    leakage = make_response(
        "Calculate target - current_element."
    )

    assert not validate_coaching_response(
        leakage, 1
    ).passed

    for category in [
        "syntax",
        "runtime",
        "complexity",
        "unknown",
    ]:

        fallback = create_safe_fallback(category)

        assert fallback.mistake_type == category

        for level in range(1, 6):

            assert validate_coaching_response(
                fallback, level
            ).passed

    print("PASS: Optimized guardrails and evidence-aware fallbacks")

if __name__ == "__main__":

    test_context_aggregation()
    test_guardrails()
    test_safe_fallback()
    test_pipeline_guardrail_integration()
    test_optimized_guardrails()

    print("\nALL COACHING SAFETY TESTS PASSED")
