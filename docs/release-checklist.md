# 0xTRACE · Release review

This private portfolio repository begins with a clean source export. The original engineering history remains private. The synthetic service is public. Publishing either source repository requires separate owner approval.

## Deployment checklist

Target — [0xTRACE on Render](https://zeroxtrace-demo.onrender.com/). These checks describe the release at verification time. Repeat them after an approved application deployment.

- [x] Independent browser walkthrough confirmed all seven dashboard pages, incident investigation, deterministic Copilot replies and report download initiation.
- [x] Public HTTPS checks confirmed the branded page, minimal readiness response, hosted demo mode and five synthetic incidents. Provider and model were unset and external processing was disabled.
- [x] The report endpoint returned a downloadable attachment marked as synthetic. The same-origin Copilot request returned a deterministic answer. A foreign origin and an absent origin each returned HTTP 403 without a successful Copilot response.
- [x] Empty POST requests to the review and Ollama status routes returned HTTP 404. No analyst edits or provider checks were available.
- [x] The landing page returned a same-origin content security policy, frame denial, no-store, nosniff and no-referrer headers.
- [x] Local tests covered invalid hosts, concurrent visitor isolation, temporary storage cleanup and request limits. No public load test was performed.

## Repository verification

- Reviewed allowlisted source, tests, manifests, configuration template and documentation. No operational database, local configuration, certificate, raw log or report is part of the release. Sample network addresses in fixtures are for documentation and local testing.
- Reviewed eight browser captures. The capture harness checks demo mode, and the UI labels synthetic data. Do not replace these with live screenshots.
- Verified loopback binding, same-origin controls, search-only collection, hostname and certificate pin checks and optional model selection. See [security review](security-hardening.md).
- A fresh local clone with a new virtual environment and npm install passed 122 tests, the production build and three Chrome smoke flows including the hosted simulation. Demo startup requires no private credentials.
- The dependency check covered 18 installed Python distributions using OSV. No advisory matches were returned. pip check passed and npm audit reported zero known vulnerabilities. Results describe one installation. Transitive Python dependencies can change.

## Before any source publication

1. Review the exact commit, every reachable revision, author metadata, tracked file inventory and asset metadata. Run Gitleaks with full redaction on staged changes, all history and an exported tracked tree.
2. Verify relative links, rerun the [setup guide](setup-guide.md) and review browser images and model boundaries. Confirm distribution rights.
3. Keep all configuration, private evidence and backups outside the release. Record outstanding issues and require explicit owner approval before changing visibility or posting externally.

Secret patterns can miss credentials, binary content and contextual identifiers. Dependency tools cannot cover unknown defects, system services, VM configuration, browser security or model provenance. No independent penetration test has been performed. Follow [SECURITY.md](../SECURITY.md) for private reporting.
