# ViralContent

**Self-hosted video processing and AI-assisted content workflows.**

ViralContent is an independent, actively developed project for creators and developers who want a local-first workflow for turning video into usable content. It combines a Python video engine, an HTTP API, a command-line interface, configurable editing templates, and optional agent integrations.

[Español](#español) · [Install / Instalar](INSTALAR.md) · [Deployment](DEPLOY.md) · [Changelog](CHANGELOG.md) · [MIT License](LICENSE)

## What it does

- Transcribes video with word-level timestamps using faster-whisper locally; AssemblyAI is an optional external transcription service.
- Validates editing recipes, cuts video, applies subtitles and style templates, and renders MP4 output using FFmpeg.
- Runs rendering jobs asynchronously via a FastAPI service or directly via CLI.
- Includes a content-workflow interface and an optional Claude Code plugin.
- Provides a separate Meta API integration for social publishing; account credentials are configured by the operator.

The core rendering pipeline is deterministic. The default transcription and rendering workflows do not require a paid AI API, although model downloads, hardware, and hosting are still needed.

## Quick start — video engine

Requirements: Docker Engine and Docker Compose, or Python 3.11+ and FFmpeg for local development.

```bash
git clone https://github.com/duvanchat2/viralconten.git
cd viralconten
cp .env.example .env
# Edit .env and set API_KEY to a strong, unique secret.
mkdir -p media
docker compose up --build
curl http://127.0.0.1:8000/health
```

The health endpoint reports whether the service and FFmpeg are available. Do not expose the service to the internet without configuring authentication and TLS. See [DEPLOY.md](DEPLOY.md).

### Local development

```bash
python -m venv .venv
# Activate the virtual environment for your operating system.
pip install -r requirements-dev.txt
python -m pytest -q
uvicorn app.main:app --reload
```

FFmpeg must be available on PATH. Use your own or openly licensed sample media. The first local transcription may download a model.

## API and CLI

The API has these endpoints:

| Method | Route | Purpose |
| --- | --- | --- |
| GET | `/health` | Health check |
| GET | `/templates` | List editing templates |
| GET | `/templates/{name}` | Inspect a template and missing assets |
| POST | `/transcribe` | Return timestamped words or plain-text transcription |
| POST | `/render` | Validate a recipe and queue a render |
| GET | `/jobs/{id}` | Check render status |
| GET | `/jobs/{id}/download` | Download rendered video |

When the API key is configured, send `X-API-Key` with protected requests. The `/health` endpoint is public. Render jobs return a job ID; check their status before downloading. Configure local media and temporary directories through `.env.example`.

Example CLI usage:

```bash
python -m app.cli transcribir --video V.mp4 --salida T.json --texto T.txt
python -m app.cli editar --video V.mp4 --receta R.json --plantilla demo --salida OUT.mp4 --transcripcion T.json
python -m app.cli vista-previa --video OUT.mp4 --salida PREV.mp4
```

Recipes specify segments, pauses and optional rendering parameters. The engine validates them before processing. Templates must supply all required fields; there are no implicit style defaults.

## Project layout

| Directory | Purpose |
| --- | --- |
| `app/` | Video, transcription, API and CLI engine |
| `templates/` | Configurable video styles |
| `plataforma/` | Content workflow interface |
| `plugin/` | Optional agent integration |
| `meta_api/` | Separate Meta publishing integration |
| `instalador/` | Installation helpers |
| `tests/` | Automated tests |
| `demo/` | Demonstration materials |

## Development and contributions

ViralContent welcomes reproducible bug reports and scoped improvements. Open an issue with the expected behavior, actual behavior, platform and steps to reproduce. Use synthetic or authorized media only. For code changes, start from `main`, create a topic branch, follow [AGENTS.md](AGENTS.md), run the relevant tests and open a pull request.

This is an actively developed project. The presence of automated tests is not a guarantee that every deployment or integration works on every platform. Consult [CHANGELOG.md](CHANGELOG.md) for the development history.

## Security and privacy

- Keep credentials in a local environment file or secrets manager. Never commit `.env`, tokens, client files or private media.
- Use a unique API key and TLS when deploying the service.
- Local transcription keeps processing on the configured machine. Optional external transcription and publishing services have their own data-handling terms.
- Report potential security issues privately using GitHub's security advisory feature when enabled. Do not post credentials, private data or exploit details in public issues.
- Before sharing any video, audio, font, model, image or template, make sure you have permission to redistribute it.

## License

ViralContent's original project code and documentation are distributed under the [MIT License](LICENSE). Third-party dependencies and assets retain their own licenses; no rights to third-party trademarks, customer material, or media are implied.

## Español

**ViralContent** es un proyecto independiente de procesamiento de video y automatización de flujos de contenido. Su motor permite transcribir, cortar, subtitular y renderizar video con Python, FastAPI y FFmpeg, usando plantillas configurables y recetas validadas.

- Transcripción local con faster-whisper; servicio externo opcional.
- API y CLI para procesar videos de forma reproducible.
- Interfaz de flujo de contenido, integración opcional con agentes y servicio separado de publicación en Meta.
- Despliegue local o con Docker.

### Empezar

Consulta la sección [Quick start](#quick-start--video-engine), la [guía de instalación](INSTALAR.md) y la [guía de despliegue](DEPLOY.md). Configura una clave de API propia, utiliza únicamente material autorizado y ejecuta las pruebas antes de proponer cambios.

### Contribuciones y mantenimiento

Los reportes de errores y aportes deben incluir pasos reproducibles, sin información de clientes ni credenciales. Trabaja en una rama por tema, sigue [AGENTS.md](AGENTS.md) y ejecuta `python -m pytest -q` antes de abrir un PR. Revisa [CHANGELOG.md](CHANGELOG.md) para conocer los cambios del proyecto.

La licencia MIT se aplica al código original y documentación propia; los componentes de terceros conservan sus licencias.
