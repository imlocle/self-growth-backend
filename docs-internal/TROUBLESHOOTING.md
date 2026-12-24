# Troubleshooting

| Symptom | Check |
| --- | --- |
| Python import errors | Use Python 3.13 and `make install`. Check the matching package and handler with `make check`. |
| HTTP 400 | Inspect `details.field`. Check JSON shape, enum values, required fields, and field casing. |
| HTTP 401 | Check token expiry, configured issuer and audience, the access token sent by the client, and the API Gateway JWT claim shape. |
| HTTP 403 | Check current household membership and whether the operation requires an owner or admin. |
| HTTP 404 | Check the parent household and subject, the resource identifier, and the route's environment. |
| HTTP 409 | Check for a profile, membership, or event already stored under that key. A repeated habit submission uses the same UTC period key. |
| HTTP 500 or 502 | Use the Lambda request ID to find the operation and error class. Reproduce against offline fixtures before inspecting an authorized deployment. |
| Terraform fails without a backend | Use the isolated [validation command](../docs/DEVELOPMENT.md#infrastructure-checks). Provider and module downloads are needed on a clean machine, or supply an existing cache. |

See the [API reference](../docs/api-reference.md) for status and response contracts and [operations](MAINTENANCE.md) for deployed monitoring.
