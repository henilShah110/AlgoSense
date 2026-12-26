from coaching_schemas import CoachingResponse
from services.llm import generate_structured_response


def main():

    response = generate_structured_response(
        prompt="""
        Problem: Two Sum.

        The student uses two nested loops to find
        two elements whose sum equals the target.

        The submission exceeds the time limit.

        Provide a directional hint without revealing
        the complete algorithm.
        """,
        system_instruction="""
        You are an expert competitive programming coach.

        Identify the student's mistake and provide
        concise, actionable guidance.

        Do not provide a complete solution.

        Distinguish observations from assumptions.
        """,
        response_schema=CoachingResponse,
    )

    print(response.model_dump_json(indent=4))

    print("\nPASS: Structured LLM generation")


if __name__ == "__main__":
    main()