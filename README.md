# Self-Growth Backend

Self-Growth is a backend for tracking recurring habits and everyday tasks for yourself or a household. Shared households organize records by subject, such as a person or pet. Users can manage tasks and habits, record one outcome per habit period, and view completion history and streaks.

The backend uses Python 3.13, AWS Lambda, API Gateway HTTP APIs, Amazon Cognito, and DynamoDB. Terraform defines the AWS infrastructure. The [companion mobile client](https://github.com/imlocle/self-growth-client) uses React Native.

## Architecture

```mermaid
flowchart LR
    Client[Mobile client] --> Gateway[API Gateway HTTP API]
    Cognito[Cognito user pool] -. JWT issuer .-> Gateway
    Gateway --> Handler[Lambda handler]
    Handler --> Controller[Controller]
    Controller --> Service[Service and access checks]
    Service --> Cognito
    Service --> Repository[Repository]
    Repository --> DynamoDB[(DynamoDB)]
```

The four authentication routes use Cognito to register, confirm, sign in, and refresh. On protected routes, API Gateway validates the JWT and passes its claims to Lambda. Controllers take the user identity from the validated `sub` claim. Services check household membership and subject scope before accessing user data. Household metadata changes require the owner, and member management checks the caller's role.

The DynamoDB table uses `pk` and `sk`. Profiles use an authenticated-user partition. Household members, subjects, tasks, habits, and events share a household partition with distinct sort-key prefixes. Household creation writes the owner membership and metadata together. Habit events use a conditional write to prevent a second completion record for the same period. See the [data model](docs/DATA_MODEL.md) and [architecture notes](docs/ARCHITECTURE.md).

## Run locally

Use Python 3.13 and Make. The checks and demo use synthetic data and mocked AWS responses.

```sh
python3.13 -m venv .venv
make install
make check
make demo
```

`make test` runs pytest. `make lint` runs Ruff. The demo creates a profile, household, subject, and habit, then records an event, reads analytics, and shows an HTTP 400 response. Moto simulates DynamoDB, and the demo supplies synthetic API Gateway claims.

## API example

```http
POST /households/household-demo/subjects/subject-demo/habits/habit-demo/events
Authorization: Bearer <Cognito access token>
Content-Type: application/json

{"status":"done","note":"Read for twenty minutes"}
```

An HTTP 201 response includes `id`, `householdId`, `subjectId`, `habitId`, `periodKey`, `status`, `note`, and timestamps. For example, a daily habit recorded on December 24, 2026 UTC has `"periodKey":"2026-12-24"`. Repeating the submission in the same period returns HTTP 409. See the [API reference](docs/api-reference.md) for routes and complete examples.

## Packaging and limitations

`make zip-create-todo ENV=dev` builds one function archive. `make build ENV=dev` builds Lambda archives and installs the shared runtime dependencies in a Python 3.13 AWS SAM build image via Docker. The running application remains Lambda-based. Follow the [deployment guide](docs-internal/DEPLOYMENT.md) for environment and state configuration. CI runs checks with the Terraform backend disabled.

Habit periods use UTC. Household discovery currently scans memberships, analytics reads event history, and deleting a household leaves its child records in storage. Local tests cover handler and persistence behavior with mocks. See [known issues](docs/BUGS.md) and the [documentation index](docs/INDEX.md).
