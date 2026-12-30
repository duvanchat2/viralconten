# Contributing to ViralContent

Thank you for your interest in this independent project. Contributions are welcome, including fixes, documentation, installation improvements, accessibility work, tests and reproducible bug reports.

## Before contributing

- Read [README.md](README.md) and [AGENTS.md](AGENTS.md).
- Search existing issues and pull requests to avoid duplicating work.
- Open an issue first for substantial changes. Keep fixes focused; avoid unrelated refactors.
- Do not include client data, private media, access tokens, credentials, proprietary assets or code you lack permission to distribute.

## Development workflow

1. Clone the repository and update your local `main`.
2. Create a topic branch, for example `codex/fix-render-timeout`.
3. Create a virtual environment, install `requirements-dev.txt`, and make FFmpeg available on PATH.
4. Run the Python test suite:

   ```bash
   python -m pytest -q
   ```

5. For changes affecting the browser interface, follow [tests/e2e/README.md](tests/e2e/README.md). Run only one browser audit at a time.
6. Open a pull request targeting `main`. Include the motivation, changed behavior, relevant test output, and any known limitations. Do not claim tests were run when they were not.

Respect the repository-specific platform and plugin rules in AGENTS.md, including template validation and versioning when changing the plugin. Please use synthetic test fixtures and reproduce bugs without real customer accounts or paid API calls unless explicitly necessary and authorized.

## Bug reports

Include the affected version or commit, operating system, reproduction steps, expected behavior, actual behavior, and sanitized logs. Avoid uploading private video or identity information.

For security reports, follow [SECURITY.md](SECURITY.md) instead of opening a public report containing sensitive details.

## License

By submitting a contribution, you confirm that you have the necessary rights to contribute it under the project's [MIT License](LICENSE). Preserve third-party license and attribution notices. Do not submit assets governed by incompatible or unclear redistribution terms.

## Español

Lee [AGENTS.md](AGENTS.md), consulta issues y PR existentes, crea una rama por tema y ejecuta las pruebas antes de abrir un PR hacia `main`. Describe los cambios, las pruebas realizadas y las limitaciones. Usa ejemplos sintéticos y no publiques datos de clientes ni credenciales.

Gracias por ayudar a mejorar ViralContent.
