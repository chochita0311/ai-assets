# English PR Examples

Use these fictional examples to calibrate structure and tone. Do not copy their facts or validation results into a real PR.

## Contents

- [Backend/API](#backendapi)
- [Frontend/Web](#frontendweb)
- [CI/CD/Jenkins](#cicdjenkins)
- [Infrastructure/IaC](#infrastructureiac)
- [Database/Migration](#databasemigration)
- [Library/Dependency](#librarydependency)
- [Mixed/Security and Operations](#mixedsecurity-and-operations)

## Backend/API

The mapper change handles a missing shipping address and adds a regression test for an order without one. This lookup previously returned `500`. The reported unit and API integration tests passed, and the integration case returned the order details.

```markdown
Title: Fix order lookup when no shipping address is selected

## Summary

The response mapper now returns order details when the selected shipping address is missing. This fixes the `500` response for those orders.

## Changes

- Add null-safe mapping for the selected shipping address
- Add response coverage for orders without shipping data

## Validation

- Unit tests passed
- API integration test returned order details without shipping data

## Impact

- Remove the error response seen by API consumers for orders without shipping data
```

## Frontend/Web

The search results diff adds an empty state with a filter reset action, `:focus-visible` on result cards, and component tests for both behaviors. The tests ran, but their result and invocation were not recorded. A manual Chrome check verified keyboard navigation and filter reset. The PR includes screenshots of the empty state and the focused result card.

```markdown
Title: Improve search empty states and keyboard navigation

## Summary

Added an actionable empty state when a search returns no results. Improved focus styling so keyboard users can identify the active result card.

## Changes

- Show a filter reset action when no results are available
- Apply `:focus-visible` styling to result cards
- Add component coverage for empty states and keyboard navigation

## Validation

- Search results component tests ran with no reported result
- Manual: verified keyboard navigation and filter reset in Chrome

## Impact

- Provide a recovery path for searches with no results
- Improve focus visibility during keyboard navigation

## Screenshots

- Search empty state attached
- Result card keyboard focus state attached
```

## CI/CD/Jenkins

The `Jenkinsfile` limits production deployment to release branches and logs skipped deployments. The deployment script now validates its required arguments. The recorded checks were `shellcheck scripts/deploy.sh` and two Jenkins Replay builds. ShellCheck passed, the PR build skipped deployment and the release build entered the deployment stage. No official deployment or rollback procedure was supplied.

```markdown
Title: Restrict production deployment to release branches

## Summary

Restricted the production deployment stage to release branches. Pull request and regular branch builds now bypass the production deployment script.

## Changes

- Add a release branch condition to the production deployment stage
- Validate required arguments in the deployment shell script
- Log when the deployment stage is skipped by branch policy

## Validation

- `shellcheck scripts/deploy.sh` passed
- Jenkins Replay confirmed the PR build skipped deployment and the release build entered the stage

## Impact

- Limit production deployment triggers to release branches

## Deployment and Rollback

- Recommended deployment: apply through the shared pipeline revision and verify the condition in the next release build
- Recommended rollback: restore the previous pipeline revision if the condition misbehaves
- The supplied evidence contains no official deployment or rollback procedure
```

## Infrastructure/IaC

The Terraform diff redirects the application subnets from a shared NAT gateway to a new dedicated gateway and adds health and error-rate monitoring. The recorded `terraform fmt -check` and `terraform validate` commands passed. The staging plan showed gateway creation and route replacement. Production has not been applied, and no official rollback procedure was supplied.

```markdown
Title: Isolate application subnet traffic through a dedicated NAT gateway

## Summary

The Terraform configuration routes application subnet egress through a dedicated NAT gateway. The new route is expected to reduce the effect of a shared-gateway failure on those subnets.

## Changes

- Add a dedicated NAT gateway and route for application subnets
- Remove references to the shared gateway route
- Add monitoring for gateway health and error rate

## Validation

- `terraform fmt -check` and `terraform validate` passed
- Staging `terraform plan` confirming gateway creation and route replacement
- Production apply not run

## Impact

- Change outbound routing for application subnets
- Possible increase in infrastructure cost from the additional NAT gateway

## Deployment and Rollback

- Recommended deployment: create the gateway, switch routes, and verify outbound connectivity
- Recommended rollback: restore the shared gateway route before removing the new gateway
- Official rollback procedure unverified
```

## Database/Migration

The diff adds nullable `orders.order_channel`, records the creation channel on new orders, and adds a batch backfill for existing orders. The rollout design calls for adding the column, deploying writers, running the backfill, then checking for missing values before considering a constraint. Migration tests passed and the staging backfill reconciled 100,000 rows.

```markdown
Title: Add order channel tracking with a staged backfill

## Summary

Added `order_channel` to record how each order was created. Existing rows can have a null channel until the backfill populates it.

## Changes

- Add nullable `orders.order_channel`
- Record the channel for newly created orders
- Add a batch backfill for existing orders

## Validation

- Migration test passed
- Staging backfill reconciled across 100,000 rows

## Impact

- Additional storage for populated `order_channel` values
- Possible increase in database load during the backfill

## Migration

- Step 1: add the nullable column
- Step 2: deploy application writers
- Step 3: backfill existing data
- Step 4: verify missing values before considering a constraint

## Deployment and Rollback

- Recommended check: reconcile the processed-row count with the orders selected for backfill
- Recommended rollback: stop new column usage before stopping the backfill
```

## Library/Dependency

The PR introduces the `RetryPolicy` configuration object and deprecates the existing overload. A compatibility adapter keeps existing calls available. Consumer examples and API documentation now recommend the new form. The API documentation gives no removal date. The supported JDK matrix passed. No separate result for `./gradlew test` was supplied.

```markdown
Title: Consolidate HTTP client retry configuration

## Summary

Consolidated retry parameters into a `RetryPolicy` configuration object. A compatibility adapter keeps the deprecated overload available to existing callers.

## Changes

- Add the public `RetryPolicy` configuration object
- Deprecate the existing retry overload
- Add a compatibility adapter from legacy parameters
- Update consumer examples and API documentation
- Recommend `RetryPolicy` for new integrations

## Validation

- Not verified from the available evidence: `./gradlew test` result
- Supported JDK compatibility matrix passed

## Impact

- Continued support for existing calls through the compatibility adapter
- No removal date for the deprecated overload in the API documentation
- Change the preferred retry configuration for new consumers
```

## Mixed/Security and Operations

The linked security issue `SAFE-0000` and paired PR `example/service#100` cover a large web application change. The diff replaces LDAP with an SSO interceptor, creates sessions in the callback and routes logout back through SSO. It adds structured file logging with request context in MDC, a Kubernetes volume mount and per-pod paths in the runtime options. The changed JSP templates load the vendored jQuery and jQuery UI files. The diff updates both vulnerable libraries and changes how those templates render output.

The manual SSO check recorded the final application page. No separate callback, fresh-session, runtime logging, UI regression or DAST results were supplied. The release runbook specifies restoring the previous application artifact and manifest.

```markdown
Title: Adopt SSO and strengthen operational logging and browser dependency security

## Summary

Replaced LDAP with SSO and added request context to structured per-pod logs. Upgraded vulnerable browser dependencies and revised output in the JSP templates that load them.

## Changes

### Authentication

- Route unauthenticated requests through the SSO flow
- Create the application session from the callback response
- Re-enter SSO authentication after logout

### Logging and Platform

- Move application logging to structured file output
- Add request context to MDC
- Add a volume mount to the manifest and configure per-pod log paths in the runtime options

### Dependency Security

- Upgrade vulnerable jQuery and jQuery UI versions
- Revise output handling in the JSP templates that load those libraries

## Validation

- Authentication — Manual: reached the final application page after SSO (callback handling and fresh session creation unverified)
- Logging and Platform — Not verified from the available evidence: pod file creation and rotation
- Dependency Security — Not verified from the available evidence: UI regression and DAST rerun

## Impact

- Change the user authentication entry point and session creation flow
- Change the operational log format and pod-specific storage path
- Introduce possible compatibility effects across screens using the shared browser dependencies

## Deployment and Rollback

- Recommended deployment: release the manifest and application artifact together, then verify the SSO callback and pod log creation in order
- Confirmed rollback: restore the previous application artifact and manifest

## Review Guide

1. Authentication — Review the authentication interceptor and callback session handling
2. Logging and Platform — Review logging configuration and request context injection, then the manifest volume and runtime option changes
3. Dependency Security — Review hand-written JSP changes before vendored and minified dependency files

## Related Issues

- SAFE-0000
- Paired PR: `example/service#100`
```
