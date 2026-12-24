# Testing

Run from the repository root after `make install`.

```sh
make test
make test PYTEST_ARGS="-k habit"
./run_tests.sh -f tests/test_offline_api.py
./run_tests.sh -c
make demo
```

The coverage command writes a local HTML report to `htmlcov/`. The [repair record](../docs/BUGS.md#python-313-baseline) documents the original failing tests.

| Layer | Coverage approach |
| --- | --- |
| Models and utilities | Test validation, serialization, dates, and request context with explicit inputs |
| Controllers | Use synthetic API Gateway events and mock the downstream service |
| Services | Mock repositories or run a synthetic household against Moto |
| Repositories | Assert key and operation construction, then exercise key expressions and conditional writes in Moto |
| Authentication | Stub Cognito SDK responses using botocore Stubber |
| Full workflow | Call the real Lambda handlers with synthetic authorizer claims and mocked DynamoDB |

Construct controller events before invoking handlers. For writes, cover invalid payloads and duplicate submissions as well as successful responses. For authorization, test a valid member, a caller without membership, and a missing parent where appropriate. Verify rejection before a sensitive repository call when using unit mocks.

The test harness sets fake AWS credentials and blocks unmocked SDK HTTP requests. Tests use an in-memory table without contacting an AWS account.
