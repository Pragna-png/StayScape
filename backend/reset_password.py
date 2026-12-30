from getpass import getpass
from sqlalchemy import text
from app.database import engine
from psycopg2 import sql

try:
    new_password = getpass("Enter your new PostgreSQL password: ")
    confirm_password = getpass("Confirm your new password: ")

    if new_password != confirm_password:
        raise ValueError("Passwords do not match.")

    if not new_password:
        raise ValueError("Password cannot be empty.")

    connection = engine.raw_connection()

    try:
        cursor = connection.cursor()

        query = sql.SQL(
            "ALTER ROLE postgres WITH PASSWORD {}"
        ).format(sql.Literal(new_password))

        cursor.execute(query)
        connection.commit()
        cursor.close()

        print("PostgreSQL password updated successfully!")

    finally:
        connection.close()

except Exception as error:
    print("Error:", error)