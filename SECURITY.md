# Security reporting

Use GitHub's private vulnerability reporting for this repository if it is enabled. Otherwise, use a private channel to contact the maintainer. Include the affected component, relevant version or commit, and expected authorization behavior. Use synthetic data and omit credentials and personal information.

API Gateway verifies Cognito JWTs for protected routes. Lambda trusts the JWT claims provided by the configured gateway integration and derives identity from the `sub` claim. Services enforce household and subject scope, and repositories resolve tenant-scoped DynamoDB keys. Direct function invocation should be restricted to authorized principals. See the [architecture notes](docs/ARCHITECTURE.md).

Use the offline test suite to verify authorization changes. Keep credentials, deployment-specific identifiers, Terraform state, and build archives outside Git. See the [local environment example](.env.example).
