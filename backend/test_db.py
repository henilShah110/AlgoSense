from sqlalchemy import text

from database import SessionLocal


def test_database():
    with SessionLocal() as db:

        result = db.execute(
            text(
                "SELECT current_database(), "
                "current_user"
            )
        )

        database_name, database_user = result.one()

        print("Database connection successful!")
        print(f"Database: {database_name}")
        print(f"User: {database_user}")


if __name__ == "__main__":
    test_database()