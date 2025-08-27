# boilfast

[![builds.sr.ht status](https://builds.sr.ht/~jcdenton/boilfast.svg)](https://builds.sr.ht/~jcdenton/boilfast?)
[![License: CC0-1.0](https://img.shields.io/badge/license-CC0%201.0-blue.svg)](https://creativecommons.org/publicdomain/zero/1.0/)

boilfast is a FastAPI boilerplate designed as a pragmatic starting point for building secure, production-grade REST APIs.
It provides a clean project layout, sensible defaults, optional integrations, and a comprehensive test suite.

## Purpose

The goal of boilfast is to save time by offering a ready-to-use foundation that balances developer experience and production concerns.
It avoids over-engineering while covering common needs: security, error handling, idempotency, pagination, rate limiting, metrics, and email.

## Features

- FastAPI with src/ layout
- JWT authentication and scopes
- Security headers, CSP, TrustedHost middleware
- Unified error format
- Idempotent endpoints with Idempotency-Key
- Pagination (fastapi-pagination)
- Optional Redis-based caching and rate limiting
- Email sending via fastapi-mail
- Prometheus metrics exposure
- OpenAPI schema export and linting with Spectral
- Contract testing with Schemathesis
- CI-friendly Makefile, tasks.ps1
- Extensive test coverage

## Quick start

Clone the repository and install dependencies with Poetry:

```
poetry install
poetry run uvicorn boilfast.main:app --reload
# Open http://localhost:8000/docs
```

Run the test suite:

```
make test
```

Run linting, type checks, and security scan:

```
make lint
```

Export the OpenAPI schema and lint it:

```
bash scripts/export_openapi.sh
npx @stoplight/spectral-cli lint openapi/openapi.json -r openapi/spectral-rules.yaml
```

Run contract tests with Schemathesis:

```
bash scripts/run_schemathesis.sh
```

## Philosophy

- Security by default: JWT, scopes, headers, secret checks
- Fail fast on unsafe configuration
- Simple in-memory stores for demo and tests
- Clear separation between routers, models, core utilities
- Consistent errors and idempotent operations
- Developer productivity: linting, type checking, testing, CI scripts included

## Using as a base for your project

1. Replace demo-only parts
   - Remove the /token endpoint and integrate your real authentication provider
   - Replace in-memory stores with a persistent database (e.g. PostgreSQL with SQLAlchemy)
2. Adjust configuration
   - Set a strong JWT_SECRET in production
   - Configure Redis DSN if you want caching or rate limiting
   - Configure SMTP settings if you want email sending
3. Keep and extend the tests
   - Existing tests cover core behaviors (auth, errors, idempotency, headers)
   - Adapt them when switching to a database
   - Add tests for your domain-specific endpoints
4. Update OpenAPI
   - Add contact, license, and proper error schemas
   - Document any custom headers (Idempotency-Key, etc.)

## Extending

- Add new routers under src/boilfast/routers
- Add new Pydantic models under src/boilfast/models
- Use dependencies in src/boilfast/core for shared concerns
- Implement background tasks with FastAPI BackgroundTasks
- Add monitoring or observability integrations as needed

## Production notes

- Always use a strong JWT secret
- Run behind a reverse proxy (e.g. nginx, Traefik) with TLS
- Replace in-memory stores before going live
- Review rate limiting and caching requirements
- Add migrations and persistence for long-lived data
- Adjust Dockerfile for your environment (non-root user, multi-stage builds if needed)

## License

This project is licensed under CC0 1.0 Universal.
