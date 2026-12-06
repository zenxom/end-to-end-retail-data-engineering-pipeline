
import os
import psycopg
from dotenv import load_dotenv

load_dotenv()

conn = psycopg.connect(os.getenv("DATABASE_URL"))

cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS project_test (
    id SERIAL PRIMARY KEY,
    message VARCHAR(100)
);
""")

cur.execute("""
INSERT INTO project_test (message)
VALUES ('Walmart Data Engineering Project')
RETURNING id;
""")

print("Inserted ID:", cur.fetchone()[0])

conn.commit()

cur.execute("SELECT * FROM project_test;")
print("Database records:", cur.fetchall())

cur.close()
conn.close()
