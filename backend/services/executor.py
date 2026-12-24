import os
import asyncio
import httpx

from dotenv import load_dotenv

load_dotenv()

API_URL = os.getenv(
    "JUDGE0_API_URL",
    "https://ce.judge0.com"
).rstrip("/")

LANGUAGE_ID = int(
    os.getenv("JUDGE0_LANGUAGE_ID", "105")
)

CPU_TIME_LIMIT = 2
MEMORY_LIMIT = 128000

POLL_INTERVAL = 1.0
EXECUTION_TIMEOUT = 30.0


async def execute_code(
    code: str,
    stdin: str = "",
    expected_output: str | None = None
) -> dict:

    payload = {
        "source_code": code,
        "language_id": LANGUAGE_ID,
        "stdin": stdin,
        "cpu_time_limit": CPU_TIME_LIMIT,
        "memory_limit": MEMORY_LIMIT,
        "enable_network": False,
    }

    if expected_output is not None:
        payload["expected_output"] = expected_output

    async with asyncio.timeout(EXECUTION_TIMEOUT):

        async with httpx.AsyncClient(
            timeout=10.0
        ) as client:

            response = await client.post(
                f"{API_URL}/submissions",
                params={
                    "base64_encoded": "false",
                    "wait": "false",
                },
                json=payload,
            )

            response.raise_for_status()

            token = response.json()["token"]

            while True:

                response = await client.get(
                    f"{API_URL}/submissions/{token}",
                    params={
                        "base64_encoded": "false",
                    },
                )

                response.raise_for_status()

                result = response.json()

                status_id = result["status"]["id"]

                if status_id not in (1, 2):
                    return result
                await asyncio.sleep(POLL_INTERVAL)

                await asyncio.sleep(POLL_INTERVAL)