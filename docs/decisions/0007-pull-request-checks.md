# 0007: GitHub Actions checks without Azure access

**Status:** Accepted

**Date:** 2026-12-22

**Related:** [HUB-001, HUB-012, HUB-013 and HUB-015](../hub-requirements.md#overview), [0002](0002-specs-in-repo-work-in-github-issues.md)

## Context

This repository is public. Contributors should be able to check changes without access to a demo tenant, paid services or deployment credentials.

## Options considered

| Option | Advantages | Disadvantages |
| --- | --- | --- |
| GitHub Actions on pull requests, without Azure access | Repeatable checks visible to reviewers, including for contributions from forks. | Does not prove live service integration. |
| Deploy an environment for every pull request | Exercises real services. | Requires privileged workflows, cost controls and cleanup for unreviewed changes. |

## Decision

Use GitHub Actions for build, lint and tests on pull requests. Keep provisioning and live verification separate from untrusted pull request execution.

## Consequences

- Use hosted runners, read-only repository access, pinned actions and no cloud credentials. Test synthetic scenarios with deterministic service substitutes, not an anonymous mode in the deployed application.
- Check frontend and backend contracts, locale coverage, catalog links and bilingual workshop mappings. Compile and lint Bicep and separately test the resource group naming rule; the default linter does not know the hub's prefix.
- Verify real sign-in, model quality and deployment in an authorised environment before claiming a demo is implemented.
- Checked 22 December 2026: [GitHub Actions secure use](https://docs.github.com/en/actions/reference/security/secure-use) and [Microsoft Learn: Bicep linter](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/linter).
