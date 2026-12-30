# Security policy

## Reporting a vulnerability

Please report suspected vulnerabilities privately using GitHub's **Report a vulnerability** feature for this repository if available. If private vulnerability reporting is not enabled, open a general issue requesting a private contact channel without including sensitive technical details. Do not disclose credentials, personal data, private media or exploit details in public issues.

Include the affected commit or release, operating system, a minimal reproduction using synthetic data, and the impact. Do not test against systems you do not control or have permission to test.

## Scope

The project includes a self-hosted video processing engine, optional agent integrations, a local content workflow interface and a separate social publishing integration. Third-party services and dependencies have their own security and disclosure policies.

Security reports should identify the affected component. No response-time or support guarantee is implied.

## Safe deployment

- Use a unique, strong API key and HTTPS in production; restrict access to the service and its working directories.
- Keep environment files, private media, access tokens, customer information and generated credential files outside Git.
- Use authorized sample media and synthetic data for tests and bug reports.
- Review the permissions granted to external services and agents; enable only those required for your workflow.
- Apply dependency and application updates after reviewing the changelog and running tests.
- If a secret is exposed, revoke or rotate it immediately; removing it from a current file does not remove it from Git history.

The MIT license does not constitute a security certification, guarantee of fitness, or authorization to access third-party systems.

## Español

Reporta vulnerabilidades de manera privada. Si GitHub no ofrece esa opción, solicita un canal privado sin compartir detalles explotables en un issue público. Incluye la versión o commit afectado, el impacto y una reproducción mínima con datos sintéticos. Nunca compartas credenciales ni información de clientes.
