# Codebase structure

| Directory | Responsibility |
| --- | --- |
| `src/handlers/` | Lambda entry points and the shared HTTP error boundary |
| `src/controllers/` | API event parsing, input validation, and request orchestration |
| `src/services/` | Business rules, access checks, and analytics |
| `src/repositories/` | DynamoDB keys, queries, and writes |
| `src/aws/` | Boto3 Cognito and DynamoDB adapters |
| `src/models/` | Domain records, serialization, and application exceptions |
| `src/utils/` | Shared request context, response formatting, date, and validation helpers |
| `tests/` | Unit, mocked AWS integration, and offline handler workflow tests |
| `terraform/modules/` | Cognito, DynamoDB, API Gateway, and Lambda definitions |

To trace habit creation, start at the [Terraform route](../terraform/modules/lambda/habits/create_habit/main.tf), then follow the [handler](../src/handlers/habits/create_habit.py), [controller](../src/controllers/habit_controller.py), [service](../src/services/habit_service.py), and [repository](../src/repositories/habit_repository.py). The [architecture](../docs/ARCHITECTURE.md) explains authorization, and the [data model](../docs/DATA_MODEL.md) describes the persisted keys.

For a new resource, define the model and its key pattern, add repository and service operations, and expose the operations through controllers and Lambda handlers. Register the route with the intended authorizer and verify handler imports and access outcomes with `make check`.
