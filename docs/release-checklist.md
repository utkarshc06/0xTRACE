# 0xTRACE · Release review

This private portfolio repository begins with a clean source export. The original engineering history remains private. Publication requires separate owner approval.

## Candidate verification

- Reviewed allowlisted source, tests, manifests, configuration template and documentation. No operational database, local configuration, certificate, raw log or report is part of the release. Sample network addresses in fixtures are for documentation and local testing.
- Reviewed eight browser captures. The capture harness checks demo mode, and the UI labels synthetic data. Do not replace these with live screenshots.
- Verified loopback binding, same-origin controls, search-only collection, hostname and certificate pin checks and optional model selection. See [security review](security-hardening.md).
- A fresh local clone with a new virtual environment and npm install passed 122 tests, the production build and three Chrome smoke flows including the hosted simulation. Demo startup requires no private credentials.
- The dependency check covered 18 installed Python distributions using OSV. No advisory matches were returned. pip check passed and npm audit reported zero known vulnerabilities. Results describe one installation. Transitive Python dependencies can change.

## Before distribution

1. Review the exact commit, every reachable revision, author metadata, tracked file inventory and asset metadata. Run Gitleaks with full redaction on staged changes, all history and an exported tracked tree.
2. Verify relative links, rerun the [setup guide](setup-guide.md) and review browser images and model boundaries. Confirm distribution rights.
3. Keep all configuration, private evidence and backups outside the release. Record outstanding issues and require explicit owner approval before changing visibility or posting externally.

Secret patterns can miss credentials, binary content and contextual identifiers. Dependency tools cannot cover unknown defects, system services, VM configuration, browser security or model provenance. No independent penetration test has been performed. Follow [SECURITY.md](../SECURITY.md) for private reporting.
