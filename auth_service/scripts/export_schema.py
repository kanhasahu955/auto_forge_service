#!/usr/bin/env python3
"""Export GraphQL schema to .graphql file. Run: uv run python scripts/export_schema.py"""

import sys
from pathlib import Path

# Add app to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.graphql_config.schema import schema

OUTPUT = Path(__file__).resolve().parent.parent / "app" / "graphql" / "schema.graphql"


def main():
    sdl = schema.as_str()
    OUTPUT.write_text(sdl, encoding="utf-8")
    print(f"Wrote {OUTPUT}")


if __name__ == "__main__":
    main()
