import os

import httpx

from dotenv import load_dotenv


load_dotenv()


WANDBOX_URL = "https://wandbox.org/api/compile.json"

WANDBOX_COMPILER = os.getenv(
    "WANDBOX_COMPILER",
    "gcc-13.2.0",
)

EXECUTION_TIMEOUT = 30.0


def normalize_wandbox_response(data: dict) -> dict:

    status = str(data.get("status", ""))

    signal = data.get("signal") or ""

    stdout = data.get("program_output") or ""

    stderr = data.get("program_error") or ""

    compiler_error = data.get("compiler_error") or ""

    compiler_output = data.get("compiler_output") or ""

    diagnostics = "\n".join(
        part for part in (compiler_error, compiler_output)
        if part
    )

    if signal:

        status_id = 12
        description = "Runtime Error"

    elif status == "0":

        status_id = 3
        description = "Accepted"

    elif status.isdigit():

        if diagnostics and (
            "error:" in diagnostics.lower()
            or "undefined reference" in diagnostics.lower()
        ):
            status_id = 6
            description = "Compilation Error"

        else:
            status_id = 12
            description = "Runtime Error"

    else:

        status_id = 13
        description = "Internal Error"

    return {
        "status": {
            "id": status_id,
            "description": description,
        },
        "stdout": stdout or None,
        "stderr": stderr or None,
        "compile_output": diagnostics or None,
        "message": signal or None,
        "time": None,
        "memory": None,
    }


async def execute_wandbox(
    code: str,
    stdin: str = "",
) -> dict:

    payload = {
        "compiler": WANDBOX_COMPILER,
        "code": code,
        "stdin": stdin,
        "save": False,
    }

    async with httpx.AsyncClient(
        timeout=EXECUTION_TIMEOUT
    ) as client:

        response = await client.post(
            WANDBOX_URL,
            json=payload,
        )

        response.raise_for_status()

        try:
            data = response.json()
        except ValueError:
            data = {}

        if not isinstance(data, dict):
            data = {}

        return normalize_wandbox_response(data)