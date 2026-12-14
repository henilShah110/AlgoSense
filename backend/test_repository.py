from database import SessionLocal

from repositories.problem_repository import (
    ProblemRepository,
)


def test_repository():

    with SessionLocal() as db:

        repository = ProblemRepository(db)

        # Test problem retrieval.
        problem = repository.get_by_id("1")

        assert problem is not None
        assert problem.title == "Two Sum"

        print("PASS: Problem retrieval")

        # Test missing problem.
        assert repository.get_by_id(
            "nonexistent-problem"
        ) is None

        print("PASS: Missing problem handling")

        # Test difficulty filtering.
        easy_problems = repository.get_all(
            difficulty="easy"
        )

        assert any(
            p.id == "1"
            for p in easy_problems
        )

        print("PASS: Difficulty filtering")

        # Test tag filtering.
        hashing_problems = repository.get_all(
            tag="hashing"
        )

        assert any(
            p.id == "1"
            for p in hashing_problems
        )

        print("PASS: Tag filtering")

        # Test pagination.
        paginated = repository.get_all(
            limit=1,
            offset=0,
        )

        assert len(paginated) == 1

        print("PASS: Pagination")

        # Test sample cases.
        sample_cases = (
            repository.get_sample_test_cases("1")
        )

        assert len(sample_cases) > 0

        assert all(
            case.is_sample
            for case in sample_cases
        )

        print("PASS: Sample test case retrieval")

        # Test complete test suite.
        all_cases = (
            repository.get_all_test_cases("1")
        )

        assert len(all_cases) == 8

        assert len(all_cases) > len(sample_cases)

        print("PASS: Complete test case retrieval")

        # Test deterministic ordering.
        positions = [
            case.position
            for case in all_cases
        ]

        assert positions == sorted(positions)

        print("PASS: Test case ordering")

        print("\nAll repository tests passed!")


if __name__ == "__main__":
    test_repository()