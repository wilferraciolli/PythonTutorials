# Translation

Service #10 in [`../SERVICES.md`](../SERVICES.md).

Translates one string, a list of strings, or a **whole i18n JSON file**, and
leaves the placeholders (`{name}`, `%s`, `<b>`…) untouched.

| Method | Path | Auth | Returns |
|---|---|---|---|
| POST | `/api/translations` | `text:translate` | `translation`: one item per string, in order |
| POST | `/api/translations/i18n` | `text:translate` | `i18n`: the same file structure with translated values |
| GET | `/api/health` | public | status, plus `checks.db` |

```http
POST /api/translations
{ "text": ["Hello {name}", "You have {{ count }} new <b>messages</b>"], "source": "auto", "target": "pt",
  "glossary": { "Workers": "Workers" } }
```

```json
{
  "_data": {
    "translation": {
      "source": "en", "target": "pt", "engine": "LLM", "provider": "groq", "model": "llama-3.3-70b-versatile",
      "items": [
        { "text": "Hello {name}", "translated": "Olá {name}", "placeholders_ok": true, "cached": false },
        { "text": "You have {{ count }} new <b>messages</b>", "translated": "Você tem {{ count }} <b>mensagens</b> novas",
          "placeholders_ok": true, "cached": false }
      ]
    }
  },
  "_metadata": {}, "_metaLinks": {}, "_messages": []
}
```

```http
POST /api/translations/i18n
{ "messages": { "app": { "title": "My app", "greeting": "Hello {name}" }, "errors": { "required": "{{ field }} is required" } },
  "target": "pt-BR" }
```

This returns `i18n.messages` with the same keys, nesting and order. Values
that aren't strings, such as numbers, are left as they are. You also get
`strings` (how many were translated), `cached` (how many came from the cache)
and `broken_placeholders` (dotted keys to review). It works with
ngx-translate, i18next and similar JSON files.

## Engines

| `engine` | Backend | Good for | Needs |
|---|---|---|---|
| `LLM` (default) | Groq, then Workers AI chat (`FallbackAI`) | natural phrasing and tone, glossary, `source: auto` | `GROQ_API_KEY` and/or Workers AI |
| `M2M100` | Workers AI `@cf/meta/m2m100-1.2b` | cheap, literal translation of short strings | an explicit `source`; the AI binding or `CF_AI_*` |

## How it works

- **Placeholders** (`placeholders.py`): `{name}`, `{{ x }}`, `%s`,
  `%(name)s`, `%1$s`, `:name` and HTML tags are swapped for numbered markers
  `⟦0⟧`, `⟦1⟧` before translation and swapped back after. A translation that
  loses, duplicates or invents a marker gets `placeholders_ok: false` and a
  `WARNING`, and it isn't cached. The model never sees the placeholder text,
  so it can't translate `{name}`.
- **Batches:** the LLM gets up to 40 strings or 6,000 characters per call as a
  JSON array and must return an array of the same length. The wrong count gets
  one retry, then a `502`.
- **Cache per string:** keyed by engine, languages, glossary and the *masked*
  text. Re-running an i18n file only translates what changed, and
  `Hello {name}` and `Hello {user}` share one entry. Strings in the target
  language already (`source` = `target`) and blank strings skip the model.
- **Prompt injection:** strings are sent as data, and the prompt says never to
  follow instructions inside them.
- **Limits:** 200 strings or 20,000 characters per `/translations` call; an
  i18n file up to 1,000 strings or 100,000 characters.

## Run locally

```powershell
uv sync
Copy-Item .env.example .env       # GROQ_API_KEY (and CF_AI_* for M2M100)
uv run python scripts/create_api_key.py "my-app"
uv run uvicorn main:app --app-dir src --host 127.0.0.1 --port 8001 --reload
```

## Tests

```powershell
uv run pytest
```

A fake chat API "translates" by adding a prefix while keeping the markers, so
the tests can check placeholder protection, batching, the cache and the i18n
round-trip exactly. m2m100 is faked at the Workers AI REST level.

## Cloudflare Workers + D1

```powershell
npx wrangler d1 create translation-db                          # paste the database_id into wrangler.jsonc
npx wrangler d1 execute translation-db --remote --file=./schema.sql
npx wrangler secret put GROQ_API_KEY
uv run python scripts/create_api_key.py "my-app" --sql > key.sql
npx wrangler d1 execute translation-db --remote --file=./key.sql
Remove-Item key.sql
uv run pywrangler deploy                                        # needs uv >= 0.13.4
```

**Not built (from SERVICES.md):** a LibreTranslate engine on the home server.
`Engine` in `engines.py` is the interface it would implement.
