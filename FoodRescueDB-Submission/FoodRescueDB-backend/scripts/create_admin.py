"""Create an admin user via CLI (deployment-time provisioning).

Admin accounts cannot be registered publicly (POST /users rejects admin), so
the first administrator is created by an operator running this script once.

Usage:
    python -m scripts.create_admin --email admin@school.edu.cn --password 'secret'
"""

import argparse

import psycopg

from app.config import settings
from app.security import hash_password


def main():
    parser = argparse.ArgumentParser(description="Create an admin user")
    parser.add_argument("--email", required=True)
    parser.add_argument("--password", required=True)
    parser.add_argument("--full-name", default="Administrator")
    args = parser.parse_args()

    db_url = settings.database_url.replace("+psycopg", "")

    conn = psycopg.connect(db_url)
    cur = conn.cursor()
    existing = cur.execute(
        "SELECT id FROM users WHERE email = %s", (args.email,)
    ).fetchone()
    if existing:
        print(f"Admin {args.email} already exists (id {existing[0]})")
        conn.close()
        return

    cur.execute(
        "INSERT INTO users (email, full_name, password_hash, role) "
        "VALUES (%s, %s, %s, 'ADMIN'::user_role) RETURNING id",
        (args.email, args.full_name, hash_password(args.password)),
    )
    conn.commit()
    conn.close()
    print(f"Admin created: {args.email}")


if __name__ == "__main__":
    main()
