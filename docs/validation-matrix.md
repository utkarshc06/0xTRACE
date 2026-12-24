# 0xTRACE · Validation matrix

Offline tests check software behavior. Live status records historical positive matches against indexed lab data. The four partial rules still need qualifying evidence.

| Rule | Offline | Live | Evidence or remaining gap |
| --- | --- | --- | --- |
| SOC-001 | Passed | Partial | Operator counted zero SSH failures in the check window |
| SOC-002 | Passed | Partial | TCP candidates present, no qualifying pair and port count verified |
| SOC-003 | Passed | Positive | XML PowerShell marker matched. Two native executions across four indexed copies, one incident, score 44 |
| SOC-004 | Passed | Partial | No matching Windows 4625 events reported |
| SOC-005 | Passed | Partial | Proxy page and later web index activity verified. No qualifying login series |
| SOC-006 | Passed | Positive | Two incidents with three distinct native processes each |
| SOC-007 | Passed | Positive | One approved signature match, validation only |

## Other checks

- All 124 offline tests passed, including 113 original development tests, one application identity test, eight hosted isolation tests and two build safeguards. See the [deployment checklist](release-checklist.md) for separate public checks. The hosted seven-page Chrome check uses a simulated HTTPS origin on loopback. The production bundle built and Chrome passed the temporary fixture and isolated demo flows.
- The backup passed integrity and foreign key checks. Two initializations on a disposable copy preserved incidents, evidence, reviews, lab attribution and scans.
- The private collector retained all four earlier incidents and added one SOC-003 incident. Local qwen3:4b passed a separate synthetic selection check. Model selections and analyst workflow were previously checked live. See the [case studies](incident-case-studies.md) and [AI guide](ai-investigation.md). The demo cannot establish model availability.

For future positive validation, obtain operator approval, review only bounded telemetry and record the qualifying group and time window privately. Preserve thresholds and distinguish an empty export from a failed collection.
