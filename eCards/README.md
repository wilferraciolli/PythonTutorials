# eCards

Send interactive **3D animated greeting cards** by email, with custom messages
and pictures. The first launch is for Christmas. Custom music, then the user's
own audio, come next.

Anyone can use it: as a guest (no account) or signed in with Clerk, using the
same Clerk instance as `showcase`. Prices are in **pounds or euros**.

This folder is self-contained so it can be moved into its own repository later.

| Folder | What |
|---|---|
| [`FEATURES.md`](FEATURES.md) | Product spec, roadmap, architecture, data model |
| [`e-card-api/`](e-card-api/) | Python FastAPI back end (port 8001) |
| [`e-card-ui/`](e-card-ui/) | Angular 22 + Three.js front end (port 4200) |
| [`marketing/`](marketing/) | Social images, promo videos, PDFs and ad copy for Christmas 2026 and New Year 2027 |

## Quick start

```powershell
cd e-card-api; uv sync; Copy-Item .env.example .env
uv run uvicorn main:app --app-dir src --port 8001 --reload
# second terminal
cd e-card-ui; npm install; npm start
```

Open http://localhost:4200. By default payments are fake and emails are only
logged, so the whole flow works offline. To see an email's card link, look in
"My cards" → "Copy link", or in the API log.
