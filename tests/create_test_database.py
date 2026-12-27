# Makes a separate database for the tests: complaint_test_db.
# It uses the user and password from backend/.env, but never touches complaint_db.
# Run it alone with:  python tests/create_test_database.py
# (the tests also run it by themselves, so every test run starts with a clean database)
import os
from pathlib import Path
import bcrypt
import pymysql
from dotenv import load_dotenv

TEST_DB_NAME = "complaint_test_db"
BACKEND_FOLDER = Path(__file__).resolve().parent.parent / "backend"

load_dotenv(BACKEND_FOLDER / ".env")


def connect(database=None):
    return pymysql.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=database,
        charset="utf8mb4",
        autocommit=True,
    )


# schema.sql is written for complaint_db, so we change the name before running it
def read_schema():
    text = (BACKEND_FOLDER / "schema.sql").read_text(encoding="utf-8")
    lines = [line for line in text.splitlines() if not line.strip().startswith("--")]
    text = "\n".join(lines).replace("complaint_db", TEST_DB_NAME)
    return [statement.strip() for statement in text.split(";") if statement.strip()]


# delete the old test database and make a new, empty one with the same tables as the real one
def create_test_database():
    connection = connect()
    with connection.cursor() as cursor:
        cursor.execute(f"DROP DATABASE IF EXISTS {TEST_DB_NAME}")
        for statement in read_schema():
            cursor.execute(statement)
        cursor.execute(
            "INSERT INTO complaint_categories (name, description) VALUES "
            "('Discipline', 'Test category'), ('Scholarship', 'Test category'), "
            "('General', 'Test category'), ('Exam', 'Test category')"
        )
    connection.close()


# add one person to the test database. Used by the tests, so each test has its own account
def add_user(role, name, email, password, reg_no=None, temporary=False, active=True):
    # 4 rounds instead of 12: a weaker hash, but much quicker, and these are not real accounts
    password_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt(4)).decode("utf-8")
    connection = connect(TEST_DB_NAME)
    with connection.cursor() as cursor:
        cursor.execute(
            "INSERT INTO users (role, reg_no, name, email, password_hash, must_change_password, is_active) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s)",
            (role, reg_no, name, email, password_hash, temporary, active),
        )
    connection.close()


# read one person from the test database
def find_user(email):
    connection = connect(TEST_DB_NAME)
    with connection.cursor(pymysql.cursors.DictCursor) as cursor:
        cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
        user = cursor.fetchone()
    connection.close()
    return user


if __name__ == "__main__":
    create_test_database()
    print(f"{TEST_DB_NAME} is ready. complaint_db was not changed.")
