from sqlalchemy import inspect

from database import Base, engine

import models  # noqa: F401


def verify_schema():
    inspector = inspect(engine)

    expected_tables = set(Base.metadata.tables)

    actual_tables = set(
        inspector.get_table_names(schema="public")
    )

    missing_tables = expected_tables - actual_tables

    assert not missing_tables, (
        f"Missing database tables: {missing_tables}"
    )

    print("All application tables exist!")

    print("\nVerifying columns:")

    for table_name in sorted(expected_tables):

        expected_columns = {
            column.name
            for column in
            Base.metadata.tables[table_name].columns
        }

        actual_columns = {
            column["name"]
            for column in inspector.get_columns(
                table_name,
                schema="public",
            )
        }

        assert expected_columns == actual_columns, (
            f"Column mismatch in {table_name}: "
            f"expected={expected_columns}, "
            f"actual={actual_columns}"
        )

        print(
            f"  {table_name}: "
            f"{len(actual_columns)} columns verified"
        )

    print("\nVerifying foreign keys:")

    expected_foreign_keys = {
        (
            "test_cases",
            "problem_id",
            "problems",
            "id",
            "CASCADE",
        ),
        (
            "practice_sessions",
            "problem_id",
            "problems",
            "id",
            "RESTRICT",
        ),
        (
            "submissions",
            "session_id",
            "practice_sessions",
            "id",
            "CASCADE",
        ),
        (
            "hints",
            "session_id",
            "practice_sessions",
            "id",
            "CASCADE",
        ),
    }

    actual_foreign_keys = set()

    for table_name in sorted(expected_tables):

        foreign_keys = inspector.get_foreign_keys(
            table_name,
            schema="public",
        )

        for fk in foreign_keys:

            actual_foreign_keys.add(
                (
                    table_name,
                    fk["constrained_columns"][0],
                    fk["referred_table"],
                    fk["referred_columns"][0],
                    fk.get("options", {}).get(
                        "ondelete",
                        "NO ACTION",
                    ),
                )
            )

    assert actual_foreign_keys == expected_foreign_keys, (
        f"Foreign key mismatch: {actual_foreign_keys}"
    )

    print("All four foreign keys verified!")

    assert "alembic_version" in actual_tables, (
        "Alembic version table is missing"
    )

    print("\nAlembic version table verified.")
    print("\nDatabase schema verification successful!")


if __name__ == "__main__":
    verify_schema()