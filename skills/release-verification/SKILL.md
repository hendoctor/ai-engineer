---
name: release-verification
description: Verify a release claim by tracing an approved revision through checks, deployment, served content and a user-facing probe. Use for QA, domain readiness and release reports.
---

# Verify a release claim

Name the intended environment, feature, target revision and required test surfaces. Inspect only evidence that applies to that scope.

## Follow the chain

- Match each required check and surface result to the candidate. Retain failed, missing and untested states separately.
- Map the accepted change to the merged revision, then to a built artifact and deployment receipt. Where identifiers change, require an explicit mapping. Similar timestamps alone are insufficient.
- Verify that the intended hostname serves the expected artifact. Check routing, certificate status and application identity independently when a domain is involved.
- Exercise the approved harmless behavior on each required surface. Record the action, expected observation and actual observation, including gaps.

Return the strongest supported claim, the first missing stage and the smallest safe next check. If the target changed, restart from the first affected stage. Investigate a failed probe before considering another deployment. Do not modify routing, publish or roll back.

**Simulated check** — The deployment receipt names build C while the preview still serves build B. Stop at served content. Check the environment and cache identity before considering any new deployment.
