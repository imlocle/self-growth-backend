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

The script checks recursive formatting, copies the configuration to a temporary directory, runs `terraform init -backend=false -input=false -lockfile=readonly`, and validates the configuration and provider schemas. CI uses Terraform 1.12.2. By default, initialization downloads the locked public provider and pinned table module without using the user's Terraform CLI configuration or shared plugin cache. Validation requires no AWS credentials or remote state.

For an intentional offline run, set `SELF_GROWTH_TF_CACHE=terraform/.terraform` to use an existing cache for the current platform. The script uses only its modules and providers.

When updating the AWS provider, generate and review the lock file for both supported development and CI platforms using HashiCorp's [provider lock command](https://developer.hashicorp.com/terraform/cli/commands/providers/lock). Use an isolated copy with the modules initialized and review the resulting lock file before replacing the checked-in one.

```sh
terraform providers lock -platform=darwin_arm64 -platform=linux_amd64
```

## Change workflow

For protected routes, trace the Terraform route and authorizer through the handler, controller, service authorization, and repository. Update tests for both allowed and denied operations. Treat persisted keys and fields as existing contracts. Run `make check` to verify lint, formatting, application imports, Terraform route references, and relative documentation links.
