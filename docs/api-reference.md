# API routes

These methods and paths are defined in Terraform. For request and response fields, follow the linked Lambda module to its handler and controller. Confirm the API base URL and stage for the environment you intend to use.

Protected routes accept a Cognito access token in the Authorization header. The gateway verifies the JWT, and Lambda uses its `sub` claim as the caller identity. Request bodies are JSON objects. Public authentication forms and the resource routes use camelCase JSON keys.

| Area | Method and path | Gateway authorizer | Terraform module |
| --- | --- | --- | --- |
| Authentication | `POST /auth/confirmSignup` | NONE | [confirm_signup](../terraform/modules/lambda/auth/confirm_signup/main.tf) |
| Authentication | `POST /auth/login` | NONE | [login](../terraform/modules/lambda/auth/login/main.tf) |
| Authentication | `POST /auth/refresh` | NONE | [refresh_token](../terraform/modules/lambda/auth/refresh_token/main.tf) |
| Authentication | `POST /auth/signup` | NONE | [signup](../terraform/modules/lambda/auth/signup/main.tf) |
| User profile | `GET /user-profile` | JWT | [get_user_profile](../terraform/modules/lambda/user_profile/get_user_profile/main.tf) |
| User profile | `POST /user-profile` | JWT | [create_user_profile](../terraform/modules/lambda/user_profile/create_user_profile/main.tf) |
| Households | `DELETE /households/{householdId}` | JWT | [delete_household](../terraform/modules/lambda/households/delete_household/main.tf) |
| Households | `GET /households` | JWT | [get_all_households](../terraform/modules/lambda/households/get_all_households/main.tf) |
| Households | `GET /households/{householdId}` | JWT | [get_household](../terraform/modules/lambda/households/get_household/main.tf) |
| Households | `POST /households` | JWT | [create_household](../terraform/modules/lambda/households/create_household/main.tf) |
| Households | `PUT /households/{householdId}` | JWT | [update_household](../terraform/modules/lambda/households/update_household/main.tf) |
| Household members | `DELETE /households/{householdId}/members/{userId}` | JWT | [delete_member](../terraform/modules/lambda/household_members/delete_member/main.tf) |
| Household members | `GET /households/{householdId}/members` | JWT | [get_all_members](../terraform/modules/lambda/household_members/get_all_members/main.tf) |
| Household members | `POST /households/{householdId}/members` | JWT | [create_member](../terraform/modules/lambda/household_members/create_member/main.tf) |
| Household subjects | `DELETE /households/{householdId}/subjects/{subjectId}` | JWT | [delete_subject](../terraform/modules/lambda/household_subjects/delete_subject/main.tf) |
| Household subjects | `GET /households/{householdId}/subjects` | JWT | [get_all_subjects](../terraform/modules/lambda/household_subjects/get_all_subjects/main.tf) |
| Household subjects | `GET /households/{householdId}/subjects/{subjectId}` | JWT | [get_subject](../terraform/modules/lambda/household_subjects/get_subject/main.tf) |
| Household subjects | `POST /households/{householdId}/subjects` | JWT | [create_subject](../terraform/modules/lambda/household_subjects/create_subject/main.tf) |
| Household subjects | `PUT /households/{householdId}/subjects/{subjectId}` | JWT | [update_subject](../terraform/modules/lambda/household_subjects/update_subject/main.tf) |
| Todos | `DELETE /households/{householdId}/subjects/{subjectId}/todos/{todoId}` | JWT | [delete_todo](../terraform/modules/lambda/todos/delete_todo/main.tf) |
| Todos | `GET /households/{householdId}/subjects/{subjectId}/todos` | JWT | [get_all_todo](../terraform/modules/lambda/todos/get_all_todo/main.tf) |
| Todos | `GET /households/{householdId}/subjects/{subjectId}/todos/{todoId}` | JWT | [get_todo](../terraform/modules/lambda/todos/get_todo/main.tf) |
| Todos | `POST /households/{householdId}/subjects/{subjectId}/todos` | JWT | [create_todo](../terraform/modules/lambda/todos/create_todo/main.tf) |
| Todos | `PUT /households/{householdId}/subjects/{subjectId}/todos/{todoId}` | JWT | [update_todo](../terraform/modules/lambda/todos/update_todo/main.tf) |
| Habits | `DELETE /households/{householdId}/subjects/{subjectId}/habits/{habitId}` | JWT | [delete_habit](../terraform/modules/lambda/habits/delete_habit/main.tf) |
| Habits | `GET /households/{householdId}/subjects/{subjectId}/habits/{habitId}` | JWT | [get_habit](../terraform/modules/lambda/habits/get_habit/main.tf) |
| Habits | `GET /households/{householdId}/subjects/{subjectId}/habits` | JWT | [get_all_habit](../terraform/modules/lambda/habits/get_all_habit/main.tf) |
| Habits | `POST /households/{householdId}/subjects/{subjectId}/habits` | JWT | [create_habit](../terraform/modules/lambda/habits/create_habit/main.tf) |
| Habits | `PUT /households/{householdId}/subjects/{subjectId}/habits/{habitId}` | JWT | [update_habit](../terraform/modules/lambda/habits/update_habit/main.tf) |
| Habit events and analytics | `GET /households/{householdId}/subjects/{subjectId}/habits/{habitId}/analytics` | JWT | [get_habit_analytics](../terraform/modules/lambda/habit_events/get_habit_analytics/main.tf) |
| Habit events and analytics | `GET /households/{householdId}/subjects/{subjectId}/habits/{habitId}/events` | JWT | [get_all_habit_events](../terraform/modules/lambda/habit_events/get_all_habit_events/main.tf) |
| Habit events and analytics | `GET /households/{householdId}/subjects/{subjectId}/habits/{habitId}/events/{periodKey}` | JWT | [get_habit_event](../terraform/modules/lambda/habit_events/get_habit_event/main.tf) |
| Habit events and analytics | `POST /households/{householdId}/subjects/{subjectId}/habits/{habitId}/events` | JWT | [create_habit_event](../terraform/modules/lambda/habit_events/create_habit_event/main.tf) |

## Success and error examples

Submit this body to `POST /households` with an authenticated request.

```json
{"name":"Example household"}
```

HTTP 201 returns the new household. The creator's owner membership is written in the same transaction.

```json
{
  "id": "household-demo",
  "entity": "Household",
  "name": "Example household",
  "ownerUserId": "user-demo",
  "dateCreated": "2026-12-24T16:00:00Z",
  "dateModified": "2026-12-24T16:00:00Z"
}
```

A missing title on habit creation returns HTTP 400.

```json
{
  "error": "VALIDATION_ERROR",
  "message": "Required field 'title' is missing",
  "details": {"field": "title"}
}
```

| Status | When returned |
| --- | --- |
| 200 | Successful reads, updates, and authentication operations including signup |
| 201 | Application resource creation |
| 204 | Resource deletion, with an empty response body |
| 400 | Malformed or non-object JSON, missing required fields, invalid field values or list parameters |
| 401 | Missing authenticated identity or invalid Cognito credentials |
| 403 | Authenticated caller lacks household or role access |
| 404 | A requested item or parent scope is missing after the applicable access check |
| 409 | A conditional write conflicts with an existing membership, profile, or habit period |
| 500 / 502 | Unexpected internal failure or mapped upstream service failure |

Errors produced by API Gateway itself can have a different envelope. Habit, todo, and event lists return `{"items": [], "nextToken": null}` for a final empty page. Send a returned token as `nextToken` on the next request with the same scope and filters. Optional `limit` accepts 1 to 100. These list operations also accept `status`, and todo lists accept `sortBy` as `date_due` or `date_modified`.

The companion client already uses the scoped habit routes. Callers of the obsolete unscoped habit URLs must use the household and subject in the URL and send a Cognito token. Clients should use the HTTP status for branching and `message` for display. Login includes `expiresIn` and retains the former `expiresTn` field for compatibility.

The current mobile list types for habits and todos still name the cursor `lastEvaluatedKey`. Use `nextToken` when adding pagination to those screens. The subject type can be widened to allow `createdByUserId: null` for older records.
