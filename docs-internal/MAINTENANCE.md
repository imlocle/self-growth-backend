# Operations

During authorized operations, correlate API Gateway access logs and Lambda error logs using the available request metadata. Filter by environment and route. Keep request bodies, raw JWTs, and user identifiers out of incident summaries.

| Signal | What to check |
| --- | --- |
| API Gateway 4xx | Route, response status, validation changes, JWT audience, and stage throttling |
| API Gateway 5xx | Check Lambda integration responses and application error logs |
| Lambda timeouts or throttling | Compare function duration, concurrency, and DynamoDB latency by operation |
| DynamoDB throttling | Compare evaluated items, access patterns, and concentration in a household partition |
| Cognito errors | Check the app client's enabled auth flows and the mapped application status |

Review state drift, exact IAM permissions, access log retention, and the published layer size in an authorized environment. The checked-in alarms have no notification destinations. Configure them, backup retention, and recovery objectives separately according to the environment's needs. See [deployment](DEPLOYMENT.md).
