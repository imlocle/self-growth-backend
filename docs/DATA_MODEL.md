# DynamoDB data model

Each environment has one on-demand DynamoDB table with string partition key `pk` and string sort key `sk`. The current Terraform module defines the primary key only. There are no global secondary indexes to use for reverse membership lookup.

| Record | Example partition key | Example sort key |
| --- | --- | --- |
| User profile | `AUTHUSER#user-1` | `META#PROFILE` |
| Household | `HOUSEHOLD#home-1` | `META#HOUSEHOLD` |
| Household member | `HOUSEHOLD#home-1` | `MEMBER#user-1` |
| Subject | `HOUSEHOLD#home-1` | `SUBJECT#subject-1` |
| Todo | `HOUSEHOLD#home-1` | `SUBJECT#subject-1#TODO#todo-1` |
| Habit | `HOUSEHOLD#home-1` | `SUBJECT#subject-1#HABIT#habit-1` |
| Habit event | `HOUSEHOLD#home-1` | `SUBJECT#subject-1#HABIT#habit-1#EVENT#2026-12-24` |

For example, a synthetic completion uses a record of this form.

```json
{
  "pk": "HOUSEHOLD#home-1",
  "sk": "SUBJECT#subject-1#HABIT#habit-1#EVENT#2026-12-24",
  "id": "event-1",
  "entity": "HabitEvent",
  "household_id": "home-1",
  "subject_id": "subject-1",
  "habit_id": "habit-1",
  "period_key": "2026-12-24",
  "status": "done",
  "note": null,
  "date_created": "2026-12-24T16:00:00Z",
  "date_modified": "2026-12-24T16:00:00Z"
}
```

## Access patterns

- **Read profiles and individual household resources.** Use exact keys. Profile, membership, household metadata, and subject reads request strong consistency. Habit, todo, event queries and ordinary item reads use DynamoDB's default eventual consistency.
- **List scoped records.** Query a household partition with a sort-key prefix. The subject list filters out descendant items. Habit lists exclude event items, which share the habit prefix. Todo sort order applies within a returned page.
- **Discover households for a user.** Scan for matching membership records across pages, then read each matching household's metadata. The scan cost follows items evaluated across the table. See the [roadmap](ROADMAP.md) for a possible reverse index.
- **Resume a list.** Habit, todo, and event lists expose DynamoDB's last evaluated key as an opaque `nextToken`. An empty page can carry a token when its evaluated items were filtered out. Household, member, and subject lists exhaust storage pages and return one combined response.
- **Record outcomes.** Daily periods use a UTC calendar date, weekly periods use ISO week-year and week number, and monthly periods use UTC calendar months. A conditional put enforces uniqueness for the scoped habit and period. A duplicate returns HTTP 409. Changing a habit's frequency applies to future event keys. Earlier outcomes remain in history.
- **Aggregate analytics.** Read every matching event page. Streak calculations use calendar boundaries and the current frequency. Completion rate is the share of recorded events marked `done`. Unrecorded periods can break a streak and are excluded from the completion-rate denominator.

Older subject records may lack creator attribution. The API returns `createdByUserId: null` for those records. Subject edits update named fields and preserve historical attributes.

DynamoDB stores model field names in snake_case. Models serialize enum values as strings and store dates and timestamps as text. API serialization maps response keys to camelCase. The current model does not expose arbitrary DynamoDB number attributes.

## Write and retention properties

Household and owner membership creation is atomic. Existing profile and membership keys reject duplicate creates. Mutable entities do not use optimistic versioning. Concurrent full-record updates can overwrite another writer's changes. Household and subject deletion removes the parent record. Authorization checks prevent new reads or writes through the deleted scope, though existing child rows remain and an already-authorized concurrent request can race with deletion. Retention, cascading cleanup, and optimistic locking require an explicit API and operations design.
