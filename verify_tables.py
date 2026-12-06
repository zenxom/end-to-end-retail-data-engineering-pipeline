
import os
import psycopg
from dotenv import load_dotenv

load_dotenv()

url = os.getenv("DATABASE_URL")

with psycopg.connect(url) as conn:
    with conn.cursor() as cur:

        cur.execute("""
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = 'public'
            AND table_type = 'BASE TABLE'
            ORDER BY table_name;
        """)

        tables = cur.fetchall()

        print("Tables available in Neon PostgreSQL:")

        for table in tables:
            print("-", table[0])

        print("\nTotal tables:", len(tables))
