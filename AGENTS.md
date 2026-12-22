# Self-Growth Backend

- Keep Lambda handlers thin. Put request handling in controllers, business rules and access checks in services, and DynamoDB access in repositories or existing AWS adapters.
- Derive user identity from the request context. Check household membership and subject access on the server before operating on scoped data.
- For API changes, trace the Terraform route and authorization configuration through its handler, controller, service, and repository. Coordinate request and response changes with the Self-Growth Client.
- Run `make test` with Python 3.13 and mock AWS calls in tests. Record baseline failures in [known issues](docs/BUGS.md), and update tests for behavior changes.
- Start with [the documentation index](docs/INDEX.md). Obtain explicit authorization before running deployment targets, changing AWS resources or Terraform state, committing, or pushing.
