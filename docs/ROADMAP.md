# Roadmap

The current API and constraints are documented in the [API reference](api-reference.md) and [known issues](BUGS.md). These are options for future work.

| Option | Tradeoff |
| --- | --- |
| Add a sparse index for memberships keyed by user | Would replace the household-discovery scan. Requires backfilling index attributes, deploying and verifying the index, and accepting eventual consistency for discovery. Preserve the primary keys. |
| Add cursor pagination to households, members, and subjects | Would bound responses and read cost. Coordinate new client behavior, especially for screens that fetch all members or subjects. |
| Add conditional version checks for mutable entities | Would detect lost updates. Requires a legacy-record version policy and client handling of conflicts. |
| Design cascading retention and deletion | Needs explicit retention behavior, concurrency rules, and authorization for a data migration. |
| Bound analytics by a time window or maintain aggregates | A time window changes analytics semantics. Aggregates add write and reconciliation paths. |
| Support household-local time zones | Needs a period migration policy for existing UTC event keys and a client contract for zone selection. |
