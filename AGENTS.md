# AGENTS.md

Stremio addon listing films on Hungarian TV. Catalog and meta only.

## Commands

- Tests (same as CI):
  `PYTHONPATH=src TZ=Europe/Budapest IMDB_LOOKUP_ENABLED=false python -m pytest tests/ -q --ignore=tests/test_stream_support.py --ignore=tests/test_stream_endpoint.py`
- Live selector check (needs network):
  `PYTHONPATH=src TZ=Europe/Budapest python -m pytest tests/test_live_selectors.py --live`
- Image build: `docker build -t stremio-musor-tv:ci .`

## Never without explicit approval

- Streams, embeds, proxied video, accounts, persistence
- Renaming or removing endpoints, response fields or catalog IDs
- New framework, datastore, queue, background worker or browser-based scraper

## Gotchas

- Time logic uses naive `datetime.now()`; it is correct only with `TZ=Europe/Budapest`.
- Imports are flat (`from scraper import ...`): the Dockerfile copies `src/` to the app root.
- musor.tv HTML is unstable. Parser changes need fixture tests, including midnight crossing.
- musor.tv may answer 403 to scripted requests. Do not work around it.
- TMDB is optional. The addon must work without `TMDB_API_KEY`.
- Scraper and TMDB failures return empty or partial results, not 500.
- `main` is protected: branch and open a PR.

## More

- Setup and env vars: `README.md`, `.env.example`
- Design notes: `docs/DEVELOPMENT.md`
