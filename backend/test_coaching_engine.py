
from unittest.mock import patch

from coaching_schemas import CoachingResponse
from schemas import ExecutionContext

from services.hint_policy import (
    get_hint_policy,
    resolve_hint_level,
)
from services.mistake_classifier import (
    classify_execution,
    resolve_mistake_type,
)
from services.coaching_service import (
    build_coaching_prompt,
    generate_coaching_response,
)


def test_hint_policy():

    for level in range(1, 6):
        assert get_hint_policy(level).level == level

    assert resolve_hint_level(5, []) == 1
    assert resolve_hint_level(5, [1]) == 2
    assert resolve_hint_level(5, [1, 2]) == 3
    assert resolve_hint_level(5, [1, 2, 3]) == 4
    assert resolve_hint_level(5, [1, 2, 3, 4]) == 5
    assert resolve_hint_level(5, [5]) == 5

    assert resolve_hint_level(1, [1, 2, 3]) == 1

    for invalid in [0, 6, -1]:
        try:
            get_hint_policy(invalid)
        except ValueError:
            pass
        else:
            raise AssertionError(
                "Invalid level was accepted"
            )

    print("PASS: Progressive hint policy")


def test_mistake_classifier():

    cases = [
        ("Compilation Error", "syntax"),
        ("Runtime Error (NZEC)", "runtime"),
        ("Time Limit Exceeded", "complexity"),
        ("Memory Limit Exceeded", "complexity"),
        ("Wrong Answer", "unknown"),
        ("Accepted", "unknown"),
    ]

    for status, expected in cases:

        context = ExecutionContext(
            source="submit",
            status=status,
        )

        assert classify_execution(context) == expected

    assert classify_execution(None) == "unknown"

    context = ExecutionContext(
        source="submit",
        status="Time Limit Exceeded",
    )

    assert resolve_mistake_type(
        context,
        "logical",
    ) == "complexity"

    assert resolve_mistake_type(
        None,
        "edge_case",
    ) == "edge_case"

    print("PASS: Hybrid mistake classification")


def test_prompt_builder():

    prompt = build_coaching_prompt(
        problem_statement="Two Sum",
        code="Student code",
        question="How can I improve this?",
        hint_level=2,
        previous_hints=["Think about repeated work."],
    )

    assert "Assistance level: 2" in prompt
    assert "Student code" in prompt
    assert "CURRENT algorithm" in prompt
    assert "Think about repeated work." in prompt

    print("PASS: Context-aware prompt construction")


def test_coaching_generation():

    mock_response = CoachingResponse(
        mistake_type="logical",
        diagnosis="Repeated searches are expensive.",
        hint="Think about avoiding repeated work.",
        guiding_question="What can you reuse?",
        confidence=0.8,
        estimated_time_complexity="O(n^2)",
        estimated_space_complexity="O(1)",
    )

    context = ExecutionContext(
        source="submit",
        status="Time Limit Exceeded",
    )

    with patch(
        "services.coaching_service.llm."
        "generate_structured_response",
        return_value=mock_response,
    ) as mock:

        response = generate_coaching_response(
            problem_statement="Two Sum",
            code="Nested loop implementation",
            question="Why is this slow?",
            hint_level=1,
            execution_context=context,
        )

        mock.assert_called_once()

        assert response.mistake_type == "complexity"
        assert response.estimated_time_complexity == "O(n^2)"
        assert response.hint == mock_response.hint

    print("PASS: Structured coaching pipeline")


if __name__ == "__main__":

    test_hint_policy()
    test_mistake_classifier()
    test_prompt_builder()
    test_coaching_generation()

    print("\nALL COACHING ENGINE TESTS PASSED")
