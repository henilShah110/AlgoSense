from fastapi.testclient import TestClient

from main import app
from database import SessionLocal
from repositories.problem_repository import (
    ProblemRepository,
)


client = TestClient(app)


def test_problem_api():

    response = client.get("/problems")

    assert response.status_code == 200

    problems = response.json()

    assert any(
        problem["id"] == "1"
        for problem in problems
    )

    print("PASS: Problem list endpoint")

    response = client.get("/problems/1")

    assert response.status_code == 200

    data = response.json()

    with SessionLocal() as db:

        repository = ProblemRepository(db)

        samples = (
            repository.get_sample_test_cases("1")
        )

        all_cases = (
            repository.get_all_test_cases("1")
        )

        expected_examples = [
            {
                "input_data": case.input_data,
                "expected_output": case.expected_output,
            }
            for case in samples
        ]

        assert data["examples"] == expected_examples

        assert len(data["examples"]) < len(all_cases)

    assert "test_cases" not in data
    assert "hidden_test_cases" not in data

    print("PASS: Problem detail endpoint")
    print("PASS: Hidden test case protection")

    response = client.get(
        "/problems/nonexistent-problem"
    )

    assert response.status_code == 404

    print("PASS: Missing problem response")

    response = client.get(
        "/problems?limit=0"
    )

    assert response.status_code == 422

    print("PASS: Query parameter validation")

    print("\nAll problem API tests passed!")


if __name__ == "__main__":
    test_problem_api()