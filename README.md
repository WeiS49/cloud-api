# Cloud API — Exchange Rates

Exchange rate API proxy for international students, powered by ECB data via [Frankfurter](https://www.frankfurter.app/).

**Cloud Deployment Learning Roadmap — Project 2** (GitHub Pages → **Render.com PaaS**)

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health check |
| GET | `/api/rate?from=EUR&to=CNY` | Today's exchange rate |
| GET | `/api/convert?from=EUR&to=CNY&amount=800` | Currency conversion |
| GET | `/api/history?from=EUR&to=CNY&days=30` | Historical rates |
| GET | `/api/currencies` | Supported currencies |

## Quick Start

```bash
# Install dependencies
uv sync --group dev

# Run locally
uv run uvicorn app.main:app --reload

# Run tests
uv run pytest -v

# Docker
docker build -t cloud-api .
docker run -p 8000:8000 cloud-api
```

Visit `http://localhost:8000/docs` for interactive API documentation.

## Tech Stack

- **FastAPI** — async web framework with auto-generated OpenAPI docs
- **httpx** — async HTTP client for upstream API calls
- **pydantic-settings** — type-safe environment variable management
- **Docker** — containerized deployment (python:3.11-slim + uv)
- **GitHub Actions** — CI pipeline (test → Docker build → push to GHCR)
- **Render.com** — PaaS deployment with auto-deploy on push

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `PORT` | `8000` | Server port |
| `DEFAULT_BASE` | `EUR` | Default base currency |
| `DEFAULT_TARGET` | `CNY` | Default target currency |
| `FRANKFURTER_URL` | `https://api.frankfurter.app` | Upstream API URL |

## Architecture

```
Client → FastAPI (our API) → Frankfurter API (ECB data)
                ↓
         Render.com (Docker container)
```

The API acts as a proxy layer: normalizes responses, adds defaults for international students (EUR→CNY), and provides a stable interface regardless of upstream changes.

## Deployment

**CI**: GitHub Actions builds Docker image and pushes to GHCR on every push to `main`.

**CD**: Render.com watches the GitHub repo and auto-deploys on push. Free tier has cold starts (~30s after 15min idle).

## Cost

$0/month — all services within free tiers.

## License

MIT
