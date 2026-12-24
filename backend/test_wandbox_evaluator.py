import asyncio

from types import SimpleNamespace
from unittest.mock import patch

from services.evaluator import (
    evaluate_submission,
    sanitize_evaluation,
)


CORRECT_CODE = r"""
#include <iostream>
using namespace std;

int main() {
    int a, b;
    cin >> a >> b;
    cout << a + b << endl;
    return 0;
}
"""


WRONG_CODE = r"""
#include <iostream>
using namespace std;

int main() {
    int a, b;
    cin >> a >> b;
    cout << a - b << endl;
    return 0;
}
"""


def create_problem():

    return SimpleNamespace(
        id=1,
        test_cases=[
            SimpleNamespace(
                id=0,
                stdin="10 20\n",
                expected_output="30\n",
                is_hidden=False,
            ),
            SimpleNamespace(
                id=1,
                stdin="15 25\n",
                expected_output="40\n",
                is_hidden=True,
            ),
            SimpleNamespace(
                id=2,
                stdin="-5 10\n",
                expected_output="5\n",
                is_hidden=True,
            ),
        ],
    )


async def test_accepted_submission():

    result = await evaluate_submission(
        code=CORRECT_CODE,
        problem=create_problem(),
    )

    assert result.status_id == 3
    assert result.verdict == "Accepted"

    assert result.total_tests == 3
    assert result.passed_tests == 3
    assert result.executed_tests == 3

    assert result.total_runtime is None
    assert result.max_memory is None

    print("PASS: Accepted submission")
    print("PASS: Multiple test case execution")
    print("PASS: Nullable aggregate metrics")

    sanitized = sanitize_evaluation(result)

    assert sanitized.results[0].stdin is not None
    assert sanitized.results[0].actual_output is not None

    for test in sanitized.results[1:]:

        assert test.is_hidden
        assert test.stdin is None
        assert test.expected_output is None
        assert test.actual_output is None
        assert test.stderr is None
        assert test.compile_output is None
        assert test.message is None

    print("PASS: Hidden result sanitization")


async def test_wrong_submission():

    result = await evaluate_submission(
        code=WRONG_CODE,
        problem=create_problem(),
    )

    assert result.status_id == 4
    assert result.verdict == "Wrong Answer"

    assert result.total_tests == 3
    assert result.passed_tests == 0
    assert result.executed_tests == 1

    print("PASS: Wrong Answer")
    print("PASS: Early termination")


async def main():

    with patch(
        "services.execution_provider.SUBMIT_PROVIDER",
        "wandbox",
    ):

        await test_accepted_submission()
        await test_wrong_submission()

    print("\nAll live evaluator tests passed!")


if __name__ == "__main__":
    asyncio.run(main())