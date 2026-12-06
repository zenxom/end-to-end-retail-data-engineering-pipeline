import os 
import psycopg
from dotenv import load_dotenv

load_dotenv()

url = os.getenv("DATABASE_URL")

if not url:
    raise ValueError("DATABASE_URL is not set in the environment variables.")
with psycopg.connect(url) as conn:
    with conn.cursor() as cur:
        cur.execute("SELECT version();")
        print("neon connection successful. PostgreSQL version:")
        print(cur.fetchone()[0])
        