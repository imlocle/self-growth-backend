# Known issues and repair record

## Python 3.13 baseline

The original suite collected 111 tests. 95 passed and 16 failed.

| Area | Failures | Root cause and repair |
| --- | --- | --- |
| Controllers | 5 | Tests supplied request data after construction and attempted to clear nonexistent cache attributes. Controllers now parse the body when an operation reads it. The household lookup fixture supplies its path before construction. A habit's invalid counter and a todo's invalid difficulty now have field-specific assertions. |
| Integration | 3 | Two fixtures used obsolete access-service keyword arguments and expected a positional repository call. The validation response test exercised a legacy helper that accepted a string and defaulted to HTTP 500. The Lambda error boundary now uses the typed error response consistently. |
| Models | 4 | Subject fixtures omitted the required creator ID. Profile fixtures passed obsolete email, household, and subject fields. The fixtures now match the model and preserve assertions about identity and contact fields. |
| Utilities | 4 | Required path parameters already raised field-specific `ValidationError`. Tests now assert that contract. Two tests called the legacy response helper with exceptions and lost their status and details. They now exercise the typed response used by handlers. |

The repaired suite passes 138 tests, including all 111 original cases. The expanded suite adds coverage for scoped authorization, malformed input, AWS error mapping, conditional writes, DynamoDB pagination, UTC boundaries, and the synthetic handler workflow. Run `make check` to reproduce verification.

## Open issues

- Household discovery scans the table. Household, member, and subject lists assemble complete result sets in memory.
- Analytics reads a habit's entire event history. Large histories need bounded queries or an aggregation design.
- Retention and concurrent update limitations are documented in the [data model](DATA_MODEL.md).
- API Gateway validation was performed locally. Live Cognito, API Gateway, IAM and monitoring behavior still need authorized deployment verification.
- Each function has its own layer version resource backed by the same archive. Review the cost of a Terraform resource migration before consolidating layers.
- The standalone blog handler has no Terraform route and is outside the available HTTP API.
- The existing local layer archive was 21.0 MiB compressed and 36.8 MiB uncompressed. A rebuild using Linux x86-64 runtime wheels and the new ZIP rules was 15.2 MiB compressed and 20.7 MiB uncompressed. Cold starts, throughput, and cost require measurements in a deployed environment.

Use the [security reporting guidance](../SECURITY.md) for security issues.
