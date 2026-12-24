import os

from dotenv import load_dotenv

from services.executor import execute_code
from services.wandbox_executor import execute_wandbox
from services.output_checker import outputs_match


load_dotenv()


RUN_PROVIDER = os.getenv(
    "RUN_EXECUTION_PROVIDER",
    "judge0",
).strip().lower()


SUBMIT_PROVIDER = os.getenv(
    "SUBMIT_EXECUTION_PROVIDER",
    "judge0",
).strip().lower()


SUPPORTED_PROVIDERS = {
    "judge0",
    "wandbox",
}


for provider in (RUN_PROVIDER, SUBMIT_PROVIDER):
    if provider not in SUPPORTED_PROVIDERS:
        raise ValueError(
            f"Unsupported execution provider: {provider}"
        )


async def execute_run(
    code: str,
    stdin: str = "",
) -> dict:

    if RUN_PROVIDER == "wandbox":
        return await execute_wandbox(
            code=code,
            stdin=stdin,
        )

    return await execute_code(
        code=code,
        stdin=stdin,
    )


async def execute_test_case(
    code: str,
    stdin: str,
    expected_output: str,
) -> dict:

    if SUBMIT_PROVIDER == "judge0":

        return await execute_code(
            code=code,
            stdin=stdin,
            expected_output=expected_output,
        )

    result = await execute_wandbox(
        code=code,
        stdin=stdin,
    )

    status_id = result["status"]["id"]

    if status_id != 3:
        return result

    if not outputs_match(
        result.get("stdout"),
        expected_output,
    ):
        return {
            **result,
            "status": {
                "id": 4,
                "description": "Wrong Answer",
            },
        }

    return result