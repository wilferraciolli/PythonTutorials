"""
Build one Postman collection (v2.1) covering every service, from the OpenAPI
specs in ./openapi (written by dump_openapi.py). Standard library only:

    python build_collection.py

Each service is a folder. Each request gets:
- the URL from that service's own variables ({{qr_service_url}}),
- the X-Api-Key header ({{qr_service_key}}) only where the operation needs one,
- a minimal example body built from the schema (required fields only),
- tests: no 5xx, and the _data/_metadata/_metaLinks/_messages envelope on JSON 2xx API answers.

It also writes local.postman_environment.json with every variable, empty keys,
and URLs pointing at http://127.0.0.1:8001 (the port every service uses locally).
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOCAL_URL = "http://127.0.0.1:8001"

TEST_SCRIPT = [
    "// A 503 that says a provider isn't configured is a missing setting (e.g. no GROQ_API_KEY), not a bug.",
    "const notConfigured = pm.response.code === 503 && /configured/i.test(pm.response.text());",
    "pm.test('no server error', () => pm.expect(pm.response.code < 500 || notConfigured, "
    "'status ' + pm.response.code).to.be.true);",
    "const type = pm.response.headers.get('Content-Type') || '';",
    "const path = pm.request.url.getPath();",
    "if (pm.response.code >= 200 && pm.response.code < 300 && type.includes('application/json')",
    "    && path.startsWith('/api/') && !path.startsWith('/api/health')) {",
    "  pm.test('standard envelope', () => {",
    "    const body = pm.response.json();",
    "    ['_data', '_metadata', '_metaLinks', '_messages'].forEach(k => pm.expect(body).to.have.property(k));",
    "  });",
    "  // Chain requests: remember e.g. _data.link.id as link_id for the next requests in the folder.",
    "  const data = pm.response.json()._data || {};",
    "  Object.keys(data).forEach(name => {",
    "    const value = data[name];",
    "    if (value && !Array.isArray(value) && value.id) {",
    "      const key = name.replace(/[A-Z]/g, c => '_' + c.toLowerCase()) + '_id';",
    "      pm.collectionVariables.set(key, value.id);",
    "    }",
    "  });",
    "}",
]

SAMPLE_STRINGS = {
    "url": "https://example.com", "forward_url": "https://example.com/webhooks", "source_url": "https://example.com",
    "text": "Cloudflare Workers run Python at the edge.", "q": "python", "data": "https://example.com",
    "title": "Hello from Postman", "message": "This came from the shared Postman collection.",
    "name": "Postman example", "target": "pt", "language": "en", "ssid": "HomeWiFi", "first_name": "Ada",
}


# Optional query parameters an example needs to be valid as sent: (service, path) -> {name: value}.
QUERY_OVERRIDES = {
    ("qr-service", "/api/qr-codes/wifi"): {"password": "correct-horse-battery"},
}

# Optional form fields an example needs to be valid as sent (enabled, with this value).
FORM_OVERRIDES = {
    ("cv-parser", "/api/cvs"): {
        "text": "Ada Lovelace\nSenior Data Engineer\nada@example.com | London, UK\n\nExperience\n"
                "Senior Data Engineer, Analytical Engines Ltd, Mar 2021 - Present\n"
                "Data Engineer, Difference Co, 2017 - 2021\n\nSkills: Python, SQL",
    },
}


def var_prefix(service: str) -> str:
    return service.replace("-", "_")


def resolve(schema: dict, spec: dict) -> dict:
    while "$ref" in schema:
        name = schema["$ref"].rsplit("/", 1)[-1]
        schema = spec["components"]["schemas"][name]
    return schema


def sample(schema: dict, spec: dict, name: str = "", depth: int = 0):
    """A small valid-looking example for a schema: required fields only, defaults and examples first."""
    schema = resolve(schema, spec)
    if depth > 6:
        return None
    for key in ("anyOf", "oneOf"):
        if key in schema:
            options = [o for o in schema[key] if resolve(o, spec).get("type") != "null"]
            return sample(options[0], spec, name, depth + 1) if options else None
    if "default" in schema and schema["default"] is not None:
        return schema["default"]
    if schema.get("examples"):
        return schema["examples"][0]
    if "enum" in schema:
        return schema["enum"][0]
    kind = schema.get("type")
    if kind == "object" or "properties" in schema:
        required = schema.get("required", [])
        return {key: sample(value, spec, key, depth + 1)
                for key, value in schema.get("properties", {}).items() if key in required}
    if kind == "array":
        item = sample(schema.get("items", {}), spec, name, depth + 1)
        return [item] if item is not None else []
    if kind == "integer":
        return schema.get("minimum", 1)
    if kind == "number":
        return schema.get("minimum", 1.0)
    if kind == "boolean":
        return False
    if kind == "string":
        if schema.get("format") == "binary":
            return None
        if schema.get("format") == "date-time":
            return "2027-01-01T00:00:00Z"
        return SAMPLE_STRINGS.get(name, "example")
    return None


def to_postman_path(path: str) -> str:
    return re.sub(r"\{([^}]+)\}", lambda m: "{{" + m.group(1) + "}}", path)


def build_request(service: str, path: str, method: str, operation: dict, spec: dict, path_vars: set) -> dict:
    prefix = var_prefix(service)
    headers = []
    if operation.get("security"):
        headers.append({"key": "X-Api-Key", "value": "{{" + prefix + "_key}}"})

    query = []
    for parameter in operation.get("parameters", []):
        where, pname = parameter.get("in"), parameter["name"]
        if where == "path":
            path_vars.add(pname)
        elif where == "query":
            override = QUERY_OVERRIDES.get((service, path), {})
            value = override.get(pname, sample(parameter.get("schema", {}), spec, pname))
            query.append({"key": pname, "value": "" if value is None else str(value).lower()
                          if isinstance(value, bool) else str(value),
                          "disabled": not (parameter.get("required", False) or pname in override)})
        elif where == "header" and pname.lower() != "x-api-key":
            headers.append({"key": pname, "value": "", "disabled": True})

    raw_path = to_postman_path(path)
    url = {"raw": "{{" + prefix + "_url}}" + raw_path, "host": ["{{" + prefix + "_url}}"],
           "path": [segment for segment in raw_path.split("/") if segment]}
    if query:
        url["query"] = query
        enabled = [f"{q['key']}={q['value']}" for q in query if not q["disabled"]]
        if enabled:
            url["raw"] += "?" + "&".join(enabled)

    request = {"method": method.upper(), "header": headers, "url": url,
               "description": operation.get("description") or operation.get("summary") or ""}

    content = (operation.get("requestBody") or {}).get("content", {})
    if "application/json" in content:
        body = sample(content["application/json"]["schema"], spec)
        headers.append({"key": "Content-Type", "value": "application/json"})
        request["body"] = {"mode": "raw", "raw": json.dumps(body, indent=2, ensure_ascii=False)}
    elif "multipart/form-data" in content or "application/x-www-form-urlencoded" in content:
        media = "multipart/form-data" if "multipart/form-data" in content else "application/x-www-form-urlencoded"
        schema = resolve(content[media]["schema"], spec)
        overrides = FORM_OVERRIDES.get((service, path), {})
        fields = []
        for field, field_schema in schema.get("properties", {}).items():
            if field in overrides:
                fields.append({"key": field, "type": "text", "value": overrides[field], "disabled": False})
                continue
            resolved = resolve(field_schema, spec)
            is_file = resolved.get("format") == "binary" or any(
                resolve(o, spec).get("format") == "binary" or resolve(o, spec).get("items", {}).get("format") == "binary"
                for o in resolved.get("anyOf", [])) or resolved.get("items", {}).get("format") == "binary"
            required = field in schema.get("required", [])
            if is_file:
                fields.append({"key": field, "type": "file", "src": "", "disabled": not required})
            else:
                value = sample(field_schema, spec, field)
                fields.append({"key": field, "type": "text", "value": "" if value is None else str(value),
                               "disabled": not required})
        request["body"] = {"mode": "formdata" if media == "multipart/form-data" else "urlencoded",
                           ("formdata" if media == "multipart/form-data" else "urlencoded"): fields}
    return request


def main() -> None:
    folders, variables = [], {}
    for spec_file in sorted((HERE / "openapi").glob("*.json")):
        service = spec_file.stem
        spec = json.loads(spec_file.read_text(encoding="utf-8"))
        prefix = var_prefix(service)
        variables[f"{prefix}_url"] = LOCAL_URL
        variables[f"{prefix}_key"] = ""
        path_vars: set = set()
        items = []
        for path, operations in spec["paths"].items():
            for method, operation in operations.items():
                if method not in ("get", "post", "put", "patch", "delete", "head"):
                    continue
                items.append({
                    "name": f"{method.upper()} {path}",
                    "request": build_request(service, path, method, operation, spec, path_vars),
                    "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": TEST_SCRIPT}}],
                })
        for name in sorted(path_vars):
            variables.setdefault(name, "")
        folders.append({"name": service, "description": spec["info"].get("description", ""), "item": items})

    collection = {
        "info": {
            "name": "Cloudflare microservices",
            "description": "Every service in cloudflare-microservices/. Generated by postman/build_collection.py "
                           "from each app's OpenAPI spec: regenerate rather than edit by hand. Set each "
                           "<service>_url and <service>_key, plus path variables such as link_id, in the "
                           "environment.",
            "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        },
        "item": folders,
        "variable": [{"key": key, "value": value} for key, value in variables.items()],
    }
    environment = {
        "name": "Cloudflare microservices (local)",
        "values": [{"key": key, "value": value, "type": "secret" if key.endswith("_key") else "default",
                    "enabled": True} for key, value in variables.items()],
    }
    (HERE / "cloudflare-microservices.postman_collection.json").write_text(
        json.dumps(collection, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (HERE / "local.postman_environment.json").write_text(
        json.dumps(environment, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    requests = sum(len(folder["item"]) for folder in folders)
    print(f"{len(folders)} services, {requests} requests, {len(variables)} variables")


if __name__ == "__main__":
    main()
