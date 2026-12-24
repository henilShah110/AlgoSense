from sqlalchemy.orm import Session

from database import SessionLocal
from models import Problem, TestCase
from problems import TWO_SUM


def seed_two_sum(db: Session) -> bool:

    problem_id = str(TWO_SUM.id)

    existing_problem = db.get(
        Problem,
        problem_id,
    )

    if existing_problem is not None:
        print(
            f"Problem {problem_id} already exists. "
            "Skipping."
        )
        return False

    problem = Problem(
        id=problem_id,
        title=TWO_SUM.title,
        statement=TWO_SUM.statement,
        difficulty=TWO_SUM.difficulty.lower(),
        tags=["arrays", "hashing"],
        constraints="\n".join(TWO_SUM.constraints),
        input_format=TWO_SUM.input_format,
        output_format=TWO_SUM.output_format,
        time_limit_ms=1000,
        memory_limit_mb=256,
    )

    db.add(problem)

    for position, test_case in enumerate(
        TWO_SUM.test_cases
    ):
        db.add(
            TestCase(
                problem=problem,
                input_data=test_case.stdin,
                expected_output=test_case.expected_output,
                is_sample=not test_case.is_hidden,
                position=position,
            )
        )

    print(
        f"Prepared problem {problem_id}: "
        f"{problem.title} with "
        f"{len(TWO_SUM.test_cases)} test cases."
    )

    return True


def main() -> None:

    with SessionLocal() as db:

        try:
            inserted = seed_two_sum(db)

            db.commit()

            if inserted:
                print("Database seeding completed successfully.")
            else:
                print("No new problems inserted.")

        except Exception:
            db.rollback()
            print("Database seeding failed. Changes rolled back.")
            raise


if __name__ == "__main__":
    main()