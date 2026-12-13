from sqlalchemy import inspect
from sqlalchemy.orm import configure_mappers

from database import Base
from models import (
    Problem,
    TestCase,
    PracticeSession,
    Submission,
    Hint,
)


def verify_models():
    configure_mappers()

    expected_tables = {
        "problems",
        "test_cases",
        "practice_sessions",
        "submissions",
        "hints",
    }

    registered_tables = set(Base.metadata.tables)

    assert registered_tables == expected_tables, (
        f"Unexpected tables: {registered_tables}"
    )

    print("All ORM models registered successfully!")

    print("\nRegistered tables:")

    for table in Base.metadata.sorted_tables:
        print(f"\nTable: {table.name}")

        for column in table.columns:
            print(
                f"  {column.name}: "
                f"{column.type}"
            )

    print("\nORM relationships:")

    model_classes = [
        Problem,
        TestCase,
        PracticeSession,
        Submission,
        Hint,
    ]

    for model in model_classes:
        mapper = inspect(model)

        print(f"\n{model.__name__}:")

        for relation in mapper.relationships:
            print(
                f"  {relation.key} -> "
                f"{relation.mapper.class_.__name__} "
                f"({relation.direction.name})"
            )

    print("\nModel verification completed!")


if __name__ == "__main__":
    verify_models()