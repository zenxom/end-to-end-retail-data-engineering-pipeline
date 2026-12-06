# import os
#import psycopg
#from dotenv import load_dotenv

#load_dotenv()

#conn = psycopg.connect(os.getenv("DATABASE_URL"))
#print("neon connection successful. PostgreSQL version:")

#conn.close()


import os
from contextlib import contextmanager
from pathlib import Path

import psycopg
from dotenv import load_dotenv


env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=env_path)

DATABASE_URL = os.getenv("DATABASE_URL")


@contextmanager
def get_connection():
    """Open a PostgreSQL connection and always close it cleanly."""
    if not DATABASE_URL:
        raise ValueError("DATABASE_URL not found! Check your .env file.")

    conn = psycopg.connect(DATABASE_URL, connect_timeout=10)
    try:
        yield conn
    finally:
        conn.close()


def test_connection():
    """Verify the database connection and return the PostgreSQL version."""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT version();")
            return cur.fetchone()[0]


if __name__ == "__main__":
    try:
        print("Environment variable loaded!")
        print("Neon connected successfully!")
        print(test_connection())
    except Exception as exc:
        print("Connection error:", exc)
