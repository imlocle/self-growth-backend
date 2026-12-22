# API routes

These methods and paths are defined in Terraform. For request and response fields, follow the linked Lambda module to its handler and controller. Confirm the API base URL and stage for the environment you intend to use.

The Gateway authorizer column reflects the checked-in route resources. The three legacy read and update habit routes omit an explicit JWT authorizer and use different paths from the scoped create and delete routes. Review this discrepancy when coordinating backend and client changes.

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
| Habits | `GET /habit/{habitId}` | Unset | [get_habit](../terraform/modules/lambda/habits/get_habit/main.tf) |
| Habits | `GET /habits` | Unset | [get_all_habit](../terraform/modules/lambda/habits/get_all_habit/main.tf) |
| Habits | `POST /households/{householdId}/subjects/{subjectId}/habits` | JWT | [create_habit](../terraform/modules/lambda/habits/create_habit/main.tf) |
| Habits | `PUT /habit/{habitId}` | Unset | [update_habit](../terraform/modules/lambda/habits/update_habit/main.tf) |
| Habit events and analytics | `GET /households/{householdId}/subjects/{subjectId}/habits/{habitId}/analytics` | JWT | [get_habit_analytics](../terraform/modules/lambda/habit_events/get_habit_analytics/main.tf) |
| Habit events and analytics | `GET /households/{householdId}/subjects/{subjectId}/habits/{habitId}/events` | JWT | [get_all_habit_events](../terraform/modules/lambda/habit_events/get_all_habit_events/main.tf) |
| Habit events and analytics | `GET /households/{householdId}/subjects/{subjectId}/habits/{habitId}/events/{periodKey}` | JWT | [get_habit_event](../terraform/modules/lambda/habit_events/get_habit_event/main.tf) |
| Habit events and analytics | `POST /households/{householdId}/subjects/{subjectId}/habits/{habitId}/events` | JWT | [create_habit_event](../terraform/modules/lambda/habit_events/create_habit_event/main.tf) |
