# Self-Growth Backend

- Use Python 3.13. Start with the [documentation index](docs/INDEX.md), then check the actual implementation and Terraform.
- Keep Lambda handlers thin. Put request handling in controllers, business rules and access checks in services, and DynamoDB access in repositories and the AWS adapter.
- Derive user identity from the trusted API Gateway JWT `sub` claim. Check membership, resource scope, and role before data access. Keep tokens, request contents, and personal data out of logs and server error responses.
- Trace API changes from the Terraform route through the Lambda handler, controller, service, and repository. Review the companion client when changing payloads, paths, or statuses. Preserve existing DynamoDB keys and record compatibility.
- Run `make check` and, for changes to the core workflow, `make demo`. Use only synthetic data and mocked AWS in local tests. Validate infrastructure with `bash scripts/validate_terraform.sh`, which disables the backend.
- Keep runtime dependencies in `src/requirements.txt` and development tools in `requirements-dev.txt`. Keep AWS credentials, environment identifiers, state, and generated archives outside Git.
- Obtain explicit authorization before committing, pushing, using cloud credentials, running deployment targets, accessing remote state, or changing AWS resources.
