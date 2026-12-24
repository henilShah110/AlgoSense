import asyncio

from unittest.mock import AsyncMock, patch

from services.output_checker import outputs_match
from services.execution_provider import execute_test_case


def test_output_checker():

    assert outputs_match("true", "true")
    assert outputs_match("true\n", "true")
    assert outputs_match("true\r\n", "true\n")
    assert outputs_match("true  ", "true")
    assert outputs_match("10\n20\n", "10\n20")
    assert outputs_match(None, "")

    assert not outputs_match("false", "true")
    assert not outputs_match("True", "true")
    assert not outputs_match("1020", "10 20")
    assert not outputs_match("30\nDebug", "30")
    assert not outputs_match(None, "true")

    print("PASS: Output normalization and comparison")


def simulated_result(
    status_id: int,
    description: str,
    stdout: str | None = None,
) -> dict:

    return {
        "status": {
            "id": status_id,
            "description": description,
        },
        "stdout": stdout,
        "stderr": None,
        "compile_output": None,
        "message": None,
        "time": None,
        "memory": None,
    }


async def test_wandbox_provider():

    cases = [
        (
            simulated_result(3, "Accepted", "true\n"),
            3,
            "Accepted submission",
        ),
        (
            simulated_result(3, "Accepted", "false\n"),
            4,
            "Wrong Answer detection",
        ),
        (
            simulated_result(6, "Compilation Error"),
            6,
            "Compilation error preservation",
        ),
        (
            simulated_result(12, "Runtime Error"),
            12,
            "Runtime error preservation",
        ),
        (
            simulated_result(13, "Internal Error"),
            13,
            "Infrastructure error preservation",
        ),
    ]

    for response, expected_id, test_name in cases:

        with (
            patch(
                "services.execution_provider.SUBMIT_PROVIDER",
                "wandbox",
            ),
            patch(
                "services.execution_provider.execute_wandbox",
                new_callable=AsyncMock,
            ) as mock_executor,
        ):

            mock_executor.return_value = response

            result = await execute_test_case(
                code="example code",
                stdin="4 9\n2 7 11 15",
                expected_output="true",
            )

            assert result["status"]["id"] == expected_id

            assert result["time"] is None
            assert result["memory"] is None

            mock_executor.assert_awaited_once_with(
                code="example code",
                stdin="4 9\n2 7 11 15",
            )

            print(f"PASS: {test_name}")


async def test_judge0_provider():

    with (
        patch(
            "services.execution_provider.SUBMIT_PROVIDER",
            "judge0",
        ),
        patch(
            "services.execution_provider.execute_code",
            new_callable=AsyncMock,
        ) as mock_executor,
    ):

        mock_executor.return_value = simulated_result(
            3,
            "Accepted",
            "true\n",
        )

        result = await execute_test_case(
            code="example code",
            stdin="4 9\n2 7 11 15",
            expected_output="true",
        )

        assert result["status"]["id"] == 3

        mock_executor.assert_awaited_once_with(
            code="example code",
            stdin="4 9\n2 7 11 15",
            expected_output="true",
        )

        print("PASS: Judge0 backward compatibility")


async def main():

    test_output_checker()

    await test_wandbox_provider()

    await test_judge0_provider()

    print("\nAll execution provider tests passed!")


if __name__ == "__main__":
    asyncio.run(main())