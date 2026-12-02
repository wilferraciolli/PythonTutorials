"""
Create an API key for an app that will manage webhook inboxes.

    # Local SQLite (DATABASE_PATH, default ./local.db), run from the project root:
    uv run python scripts/create_api_key.py "my-website"

    # Cloudflare D1: print the SQL, then run it with wrangler:
    uv run python scripts/create_api_key.py "my-website" --sql > key.sql
    npx wrangler d1 execute webhook-inbox-db --remote --file=./key.sql

The plain key is shown once. Only its SHA-256 hash is stored.
"""
import argparse
import asyncio
import os
import sys
from uuid import uuid4

from wiltech_labs_auth import ApiKeyRepository, generate_api_key, hash_api_key
from wiltech_labs_core import SQLiteDatabase
from wiltech_labs_rest import to_db_datetime, utc_now

DEFAULT_SCOPES = "webhooks:read,webhooks:write,webhooks:run"


def _sql_literal(value: str) -> str:
    return "'" + value.replace("'", "''") + "'"


def print_sql(name: str, scopes: list[str]) -> None:
    plain = generate_api_key()
    values = [
        str(uuid4()), name, hash_api_key(plain), plain[:10], ",".join(sorted(set(scopes))), to_db_datetime(utc_now()),
    ]
    print(f"-- API key for {name}: {plain}")
    print("-- Copy the key now: it can't be recovered. Delete this file after running it.")
    print(
        "INSERT INTO api_keys (id, name, key_hash, key_prefix, scopes, created_date) VALUES ("
        + ", ".join(_sql_literal(value) for value in values) + ");"
    )


async def create_local(name: str, scopes: list[str]) -> None:
    path = os.environ.get("DATABASE_PATH", "./local.db")
    model, plain = await ApiKeyRepository(SQLiteDatabase(path)).create(name, scopes)
    print(f"Created key '{model.name}' ({model.id}) in {path} with scopes {', '.join(model.scopes)}")
    print(f"X-Api-Key: {plain}")
    print("Copy it now: it can't be shown again.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("name", help="Who the key is for, e.g. the calling app's name")
    parser.add_argument("--scopes", default=DEFAULT_SCOPES, help=f"Comma-separated (default {DEFAULT_SCOPES})")
    parser.add_argument("--sql", action="store_true", help="Print an INSERT for D1 instead of writing local SQLite")
    args = parser.parse_args()

    scopes = [scope.strip() for scope in args.scopes.split(",") if scope.strip()]
    if args.sql:
        print_sql(args.name, scopes)
    else:
        asyncio.run(create_local(args.name, scopes))


if __name__ == "__main__":
    sys.exit(main())
