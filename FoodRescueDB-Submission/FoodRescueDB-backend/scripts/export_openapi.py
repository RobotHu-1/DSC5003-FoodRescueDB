"""Export the current FastAPI schema to openapi.json.

Run this from the backend root after installing requirements and configuring
the environment. The live schema is always also available at /openapi.json.
"""

import json
from pathlib import Path

from app.main import app


def main() -> None:
    output = Path(__file__).resolve().parents[1] / "openapi.json"
    output.write_text(
        json.dumps(app.openapi(), indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"Wrote {output}")


if __name__ == "__main__":
    main()
