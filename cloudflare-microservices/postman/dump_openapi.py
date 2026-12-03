"""
Write the current service's OpenAPI spec to ../postman/openapi/<service>.json.
Run from a service folder, with that service's environment:

    uv run python ../postman/dump_openapi.py
"""
import json
import sys
from pathlib import Path

service_dir = Path.cwd()
sys.path.insert(0, str(service_dir / "src"))

from main import app  # noqa: E402  (the service's own FastAPI app)

target = Path(__file__).resolve().parent / "openapi" / f"{service_dir.name}.json"
target.write_text(json.dumps(app.openapi(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(f"{service_dir.name}: {len(app.openapi()['paths'])} paths -> {target.name}")
