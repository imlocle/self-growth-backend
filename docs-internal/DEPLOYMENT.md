# Packaging and deployment

## Build artifacts locally

Use Python 3.13, Docker, Make, and zip. The AWS SAM build image installs the runtime manifest into the `python/` directory of the shared Lambda layer. Lambda function archives contain the Python source at the package root. Development dependencies are installed separately.

```sh
make zip-create-todo ENV=dev
make build ENV=dev
```

Archives go under `terraform/builds/`. Each function module references a function archive and a layer version built from `python.zip`. Use the same environment in the archive filenames, Terraform arguments, and remote backend key.

## Review infrastructure

```sh
bash scripts/validate_terraform.sh
```

The validator runs formatting, initialization with the backend disabled, and provider schema validation against a temporary copy. See the [development guide](../docs/DEVELOPMENT.md#infrastructure-checks) for using a cached provider and module.

The configuration currently specifies Python 3.13 functions, a 30-second timeout, and the Lambda default memory setting. Each function has an execution role with its DynamoDB operations scoped to the environment's table and CloudWatch logging permissions. API Gateway's stage log group has explicit retention. Lambda log groups use AWS defaults unless managed outside this configuration.

## Authorized deployment

Identify the target AWS account, environment, region, and existing state backend before running deployment commands. Enter credentials through an authorized AWS profile. The deployment backend uses S3 object locking via `use_lockfile`, which requires Terraform 1.10 or newer and appropriate S3 permissions. `make generate-backend-config ENV=dev` writes the bucket, region, and environment-specific state key to an ignored file. Preserve the existing bucket and state key when reviewing changes to deployed resources. [HashiCorp S3 backend guide](https://developer.hashicorp.com/terraform/language/backend/s3)

The existing `make deploy ENV=dev` and `make deploy-create-todo ENV=dev` targets can apply the full Terraform configuration with auto-approval. Single-function packaging does not limit the Terraform changes applied. Prefer inspecting a Terraform plan for the intended environment during a separately authorized deployment. Check that route changes are expected and that table, user pool, and state resources remain intact. CI includes local checks and does not run these targets.

See [operations](MAINTENANCE.md) for monitoring and [troubleshooting](TROUBLESHOOTING.md) for diagnosing failures.
