from sqlalchemy import select
from sqlalchemy.orm import Session

from models import Problem, TestCase


class ProblemRepository:

    def __init__(self, db: Session):
        self.db = db

    def get_by_id(
        self,
        problem_id: str,
    ) -> Problem | None:

        return self.db.get(
            Problem,
            problem_id,
        )

    def get_all(
        self,
        difficulty: str | None = None,
        tag: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> list[Problem]:

        stmt = select(Problem)

        if difficulty is not None:
            stmt = stmt.where(
                Problem.difficulty == difficulty
            )

        if tag is not None:
            stmt = stmt.where(
                Problem.tags.contains([tag])
            )

        stmt = (
            stmt
            .order_by(Problem.title, Problem.id)
            .offset(offset)
            .limit(limit)
        )

        return list(
            self.db.scalars(stmt).all()
        )

    def get_sample_test_cases(
        self,
        problem_id: str,
    ) -> list[TestCase]:

        stmt = (
            select(TestCase)
            .where(
                TestCase.problem_id == problem_id,
                TestCase.is_sample.is_(True),
            )
            .order_by(TestCase.position)
        )

        return list(
            self.db.scalars(stmt).all()
        )

    def get_all_test_cases(
        self,
        problem_id: str,
    ) -> list[TestCase]:

        stmt = (
            select(TestCase)
            .where(
                TestCase.problem_id == problem_id
            )
            .order_by(TestCase.position)
        )

        return list(
            self.db.scalars(stmt).all()
        )