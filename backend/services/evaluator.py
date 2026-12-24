from schemas import (
    Problem,
    TestCaseResult,
    EvaluationResult
)

from services.execution_provider import execute_test_case


async def evaluate_submission(
    code: str,
    problem: Problem
) -> EvaluationResult:

    results: list[TestCaseResult] = []

    passed_tests = 0

    total_runtime: float | None = None
    max_memory: int | None = None

    final_status_id = 3
    final_verdict = "Accepted"

    if not problem.test_cases:
        raise ValueError("Problem has no test cases.")

    for test_case in problem.test_cases:

        result = await execute_test_case(
            code=code,
            stdin=test_case.stdin,
            expected_output=test_case.expected_output,
        )

        status_id = result["status"]["id"]
        status = result["status"]["description"]

        # Infrastructure failure is not a user verdict.
        if status_id == 13:
            raise RuntimeError(
                "Execution provider encountered an internal error."
            )

        passed = status_id == 3

        runtime = (
            float(result["time"])
            if result.get("time") is not None
            else None
        )

        memory = result.get("memory")

        if runtime is not None:
            total_runtime = (
                runtime
                if total_runtime is None
                else total_runtime + runtime
            )

        if memory is not None:
            max_memory = (
                memory
                if max_memory is None
                else max(max_memory, memory)
            )

        test_result = TestCaseResult(
            test_case_id=test_case.id,

            passed=passed,

            status_id=status_id,
            status=status,

            is_hidden=test_case.is_hidden,

            stdin=test_case.stdin,
            expected_output=test_case.expected_output,
            actual_output=result.get("stdout"),

            stderr=result.get("stderr"),
            compile_output=result.get("compile_output"),
            message=result.get("message"),

            time=runtime,
            memory=memory
        )

        results.append(test_result)

        if passed:

            passed_tests += 1

        else:

            final_status_id = status_id
            final_verdict = status

            # Stop evaluation at the first failed test.
            break

    return EvaluationResult(
        problem_id=problem.id,

        status_id=final_status_id,
        verdict=final_verdict,

        total_tests=len(problem.test_cases),
        passed_tests=passed_tests,
        executed_tests=len(results),

        results=results,

        total_runtime=(
            round(total_runtime, 6)
            if total_runtime is not None
            and all(r.time is not None for r in results)
            else None
        ),
        max_memory=(
            max_memory
            if all(r.memory is not None for r in results)
            else None
        ),
    )


def sanitize_evaluation(
    evaluation: EvaluationResult
) -> EvaluationResult:

    sanitized_results = []

    for result in evaluation.results:

        if result.is_hidden:

            sanitized_result = result.model_copy(
                update={
                    "stdin": None,
                    "expected_output": None,
                    "actual_output": None,
                    "stderr": None,
                    "compile_output": None,
                    "message": None
                }
            )

        else:

            sanitized_result = result.model_copy()

        sanitized_results.append(sanitized_result)

    return evaluation.model_copy(
        update={
            "results": sanitized_results
        }
    )