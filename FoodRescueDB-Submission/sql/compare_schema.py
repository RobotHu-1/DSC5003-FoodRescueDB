"""Compare two independently initialized public schemas using the same pg_dump binary."""
import difflib
import subprocess
import sys


def dump(database):
    output = subprocess.check_output([
        "pg_dump", "--schema-only", "--no-privileges", "--no-owner", "--schema=public",
        "--exclude-table=public.alembic_version", "--dbname", database,
    ], text=True, encoding="utf-8")
    # New pg_dump versions generate a random psql restriction token for each dump.
    return [line for line in output.splitlines(keepends=True)
            if not line.startswith(("\\restrict ", "\\unrestrict "))]


if __name__ == "__main__":
    migrated, standalone = sys.argv[1:]
    diff = list(difflib.unified_diff(dump(migrated), dump(standalone),
                                     fromfile="Alembic head", tofile="standalone SQL"))
    if diff:
        sys.stdout.writelines(diff)
        sys.exit(1)
    print("PASS public schema dumps match (excluding migration bookkeeping and access metadata)")
