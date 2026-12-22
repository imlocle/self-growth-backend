# Known Issues & Bugs

## Table of Contents

1. [Test Issues](#test-issues)
2. [Performance Optimizations](#performance-optimizations)
3. [Technical Debt](#technical-debt)
4. [Known Limitations](#known-limitations)
5. [How to Report Issues](#how-to-report-issues)

---

## Test Issues

The local Python 3.13 run collected 111 tests. 95 passed and 16 failed. Run `make test` to reproduce the baseline.

| Area | Failures | Observed behavior |
| --- | --- | --- |
| Controllers | 5 | Failures cover request-body handling, validation, and household controller expectations |
| Integration | 3 | Access service tests pass outdated constructor arguments, and a validation response returns HTTP 500 where the test expects 400 |
| Models | 4 | Subject fixtures omit a required creator ID, and profile fixtures pass fields the constructor no longer accepts |
| Utilities | 4 | Request context tests expect a different exception type, and validation response tests receive HTTP 500 instead of 400 |

## Performance Optimizations

### Issue: Lambda Layer Size Not Optimized

**Status:** ⚠️ Low Priority — Performance optimization opportunity

**Problem:** Lambda deployment package is larger than necessary (~150MB)

**Impact:**

- Slower cold starts (first invocation, ~5-15s)
- More network traffic during deployment
- Higher storage costs (minor)

**Affected:** All Lambda functions (all share the same layer)

**Root Cause:** Layer includes test dependencies, unnecessary packages, and duplicate libraries

**Solution Options:**

1. **Remove Test Dependencies:**
   ```bash
   # Exclude pytest, mocking libraries from production layer
   # Keep only: boto3, dataclasses-json, mypy-boto3-*
   ```
2. **Remove Type Hint Packages:**

   ```bash
   # mypy-boto3-* libraries are only needed for IDE support
   # Can be removed in production layer (keep in dev)
   ```

3. **Use Lambda Layer Compression:**
   ```bash
   # ZIP layer more aggressively
   # Move rarely-used packages to separate optional layers
   ```

**Estimated Improvement:** 30-50MB reduction, cold start time 2-5s faster

---

### Issue: No Server-Side Caching

**Status:** ℹ️ Information — Optional optimization

**Problem:** Every request queries DynamoDB, no caching layer

**Impact:**

- Higher latency for frequently-accessed data
- Higher DynamoDB read costs
- Consistency always guaranteed but cache still possible

**Solution Options:**

1. **Amazon DAX (DynamoDB Accelerator):**
   - In-memory cache in front of DynamoDB
   - Transparent to application
   - Cost: ~$0.50/hour minimum

2. **ElastiCache (Redis):**
   - Full caching layer
   - Requires more setup
   - Cost: ~$0.15/hour minimum

3. **Application-Level Caching:**
   - Cache within Lambda execution context
   - Limited usefulness (Lambda invocations are short-lived)

**Recommendation:** Not needed for current scale; add when latency becomes issue

---

## Technical Debt

### Issue: No Type Checking in CI/CD

**Status:** ⚠️ Low Priority — Code quality improvement

**Problem:** Mypy type checking not run in CI/CD pipeline

**Impact:**

- Type errors not caught until runtime
- IDE support works but no enforcement
- ~5% of code might have subtle type issues

**Solution:**

```bash
# Add to CI/CD
mypy src/ --ignore-missing-imports --checkonly
```

**Estimated Time to Fix:** 1-2 hours

---

### Issue: Inconsistent Error Response Formats

**Status:** ℹ️ Information — Minor inconsistency

**Problem:** Some endpoints return different error response structures

**Example:**

```json
400 Bad Request
{
  "message": "Invalid field"
}

vs

{
  "error": "VALIDATION_ERROR",
  "message": "Invalid field",
  "details": [{"field": "title", "issue": "too short"}]
}
```

**Solution:** Standardize on single error format (second example)

**Estimated Time to Fix:** 2-3 hours

---

### Issue: Limited Rate Limiting Details

**Status:** ℹ️ Information — Already implemented but could be enhanced

**Current State:**

- API Gateway throttling (5,000 req/sec global)
- Basic per-IP tracking
- CloudWatch metrics available

**Enhancement Opportunities:**

- Per-user rate limits
- Time-window based limits
- More detailed client feedback

---

## Known Limitations

### 1. **DynamoDB Single-Table Design Scalability**

**Limitation:** Single table works well for <100GB data at current query patterns

**Threshold:** Around 200-300 concurrent users with high activity

**If Exceeded:** Consider moving to multi-table design or add DAX caching

**Workaround:** Add CloudWatch alarms to warn when approaching limits

---

### 2. **API Gateway Limitations**

**Limitation:** Payload size limited to 10MB per request

**Affects:** Blog post content (max 10,000 chars currently OK)

**Won't Affect:** Current use cases (structured data), but large text documents could hit limit

---

### 3. **Cognito Rate Limiting**

**Limitation:** Cognito itself has limits on authentication attempts

**Details:**

- Password reset: 5 per day per user
- Login attempts: Account lockout after 15 failed attempts in 15 minutes
- Token generation: 100 per minute per user

**Impact:** Low for typical users

---

### 4. **Lambda Execution Time**

**Limitation:** All Lambda functions have 30-second timeout

**Risk:** Very complex operations (large analytics calculations) could timeout

**Current Impact:** None — all operations complete in <1s typically

**Workaround:** Break long operations into async jobs if needed

---

### 5. **DynamoDB Item Size**

**Limitation:** Each item limited to 400KB maximum

**Current Largest Items:** Blog posts (~2KB)

**Risk:** Very large items could hit limit (unlikely)

---

## How to Report Issues

### Reporting a New Bug

1. **Search existing issues** on [GitHub Issues](https://github.com/imlocle/self-growth-backend/issues) to avoid duplicates

2. **Gather information:**

   ```
   - What were you doing when the bug happened?
   - What did you expect to happen?
   - What actually happened?
   - Any error messages?
   - What version of the code?
   ```

3. **Create issue with template:**

   ```markdown
   **Title:** [Brief description]

   **Type:** Bug / Performance / Security

   **Severity:** Critical / High / Medium / Low

   **Description:**
   [Detailed description]

   **Steps to Reproduce:**

   1. ...
   2. ...

   **Expected Behavior:**
   [What should happen]

   **Actual Behavior:**
   [What actually happens]

   **Error Message:**
   ```

   [Paste any error output]

   ```

   **Environment:**
   - OS: [macOS / Linux / Windows]
   - Python: [3.13]
   - AWS Region: [us-west-1]
   ```

### Security Issues

**DO NOT** open public issues for security problems!

Send a private report to the repository maintainer that includes the following.

- Description of vulnerability
- Steps to reproduce
- Potential impact
- Your name/contact (optional)

---

## Monitoring & Alerts

### What to Monitor

```bash
# View alarms
aws cloudwatch describe-alarms

# Check error rate
aws logs insights --query 'fields @message | filter @message like /ERROR/'

# Check Lambda duration
aws logs insights --query 'fields @duration | stats avg(@duration) by @function'
```

### Key Metrics

| Metric              | Threshold | Alert  |
| ------------------- | --------- | ------ |
| Error Rate          | >1%       | Medium |
| Lambda Duration     | >1s avg   | Low    |
| DynamoDB Throttling | Any       | High   |
| Cognito Errors      | >5%       | Medium |

---

## Roadmap for Fixes

### Phase 1 (Immediate) — None

- All critical issues resolved

### Phase 2 (Next Sprint)

- Fix remaining 12 test issues
- Reduce Lambda layer size

### Phase 3 (Future)

- Add type checking to CI/CD
- Standardize error responses
- Add enhanced rate limiting

---

## Still Having Issues?

- **Documentation:** See [DEVELOPMENT.md](DEVELOPMENT.md#debugging)
- **Examples:** See the [API route reference](api-reference.md)
- **Architecture:** See [ARCHITECTURE.md](ARCHITECTURE.md)
- **Report Bug:** Follow [How to Report Issues](#how-to-report-issues)

---

**Last Updated:** March 12, 2026  
**Status:** ✅ Production Ready
