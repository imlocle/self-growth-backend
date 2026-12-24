# Development

Use Python 3.13, Make, and an isolated virtual environment. Terraform is needed for infrastructure checks, and Docker is needed for the Lambda layer build.

```sh
python3.13 -m venv .venv
make install
make test
make lint
make check
make demo
```

Use `make test PYTEST_ARGS="-k habit"` for a subset. The test script also accepts `./run_tests.sh -c` for coverage and `./run_tests.sh -f tests/test_offline_api.py` for a file. `PYTHON` overrides the default interpreter path `.venv/bin/python`.

The pytest fixtures provide fake credentials and block unmocked AWS SDK requests. Tests use unit mocks, botocore's Stubber for Cognito, and Moto for DynamoDB. The offline demo invokes application handlers with synthetic API Gateway events. See [testing](../docs-internal/TESTING.md).

## Infrastructure checks

```sh
bash scripts/validate_terraform.sh
```

The script checks recursive formatting, copies the configuration to a temporary directory, initializes with `-backend=false`, and runs `terraform validate`. Fresh initialization downloads the public provider and table module. Set `SELF_GROWTH_TF_CACHE=terraform/.terraform` to use an existing provider and module cache without downloads. Only the provider and module cache is used. Local validation does not require AWS credentials.

## Change workflow

For protected routes, trace the Terraform route and authorizer through the handler, controller, service authorization, and repository. Update tests for both allowed and denied operations. Treat persisted keys and fields as existing contracts. Run `make check` to verify lint, formatting, application imports, Terraform route references, and relative documentation links.
