# Architecture

## Request flow

1. Terraform configures API Gateway HTTP routes and payload format 2.0. The authentication routes are public. Protected routes use the Cognito JWT authorizer configured with the environment's user pool issuer and app client audience.
2. Lambda dispatches to a controller. The shared request context extracts claims, parses JSON when a body is used, and reads route and query parameters. Identity comes from the JWT `sub` claim.
3. Services enforce access and domain rules. Subject-scoped requests check membership in the requested household and verify that the subject exists in that household.
4. Repositories construct DynamoDB keys, issue operations through the AWS adapter, and deserialize through models in the service layer. SDK clients are constructed on first use and reused within a warm execution environment.
5. Handlers serialize successful responses with camelCase keys. The Lambda error boundary handles client errors and returns sanitized server errors. Application error logs use the operation, exception class, and Lambda request ID.

## Household authorization

| Operation | Required access |
| --- | --- |
| Read a household or list its members | Household member |
| Create or change subjects, todos, habits, and habit events | Household member and valid subject scope where applicable |
| Update or delete household metadata | Owner from the household record, with a valid membership |
| Add an admin | Owner |
| Add a member or remove a regular member | Owner or admin |
| Remove an admin | Owner |
| Assign the owner role or remove the owner through the member API | Ownership transfer has no API |

Subject access is shared within a household. `created_by_user_id` records attribution and does not grant an individual subject ACL. The profile is scoped to the caller's own Cognito subject. Membership and parent existence reads are strongly consistent to avoid continuing to authorize requests against deleted records.

## Operations

The AWS stack provisions a DynamoDB table, Cognito user pool and app client, HTTP API, and Python 3.13 functions. The API uses environment-named stages with default throttling of 50 requests per second and a burst limit of 100. The stage has a seven-day API access log group and defines 4xx and 5xx alarms. Lambda uses its execution role for CloudWatch logging. See [deployment](../docs-internal/DEPLOYMENT.md) for infrastructure constraints and [the data model](DATA_MODEL.md) for storage tradeoffs.
