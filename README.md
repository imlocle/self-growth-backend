# Self-Growth Backend

A Python 3.13 backend for personal growth tracking. The Terraform configuration defines HTTP routes for Cognito authentication, user profiles, households, members, subjects, todos, habits, and habit events and analytics. AWS Lambda handles requests, with DynamoDB for persistence.

## Local development

Use Python 3.13 and Make. The test suite uses local fixtures and AWS mocks.

```sh
python3.13 -m venv .venv
make install
make test
```

Run `make` for the command list or `make test PYTEST_ARGS="-k habit"` for a subset. See [known issues](docs/BUGS.md#test-issues) for the current test baseline.

## Packaging and deployment

`make build ENV=dev` packages Lambda code and the shared dependency layer. The layer build requires Docker, and archives require `zip`. Use `make zip-create-todo ENV=dev` to package a single function. Review the [deployment guide](docs-internal/DEPLOYMENT.md) before any AWS deployment.

## Documentation

- [Documentation index](docs/INDEX.md)
- [Architecture](docs/ARCHITECTURE.md) and [API routes](docs/api-reference.md)
- [Development guide](docs/DEVELOPMENT.md) and [repository guidance](AGENTS.md)
