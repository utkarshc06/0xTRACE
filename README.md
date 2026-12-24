# 0xTRACE — AI-Assisted Security Operations Platform

**Every incident leaves a trace.**

Detect. Correlate. Investigate.

**[Open the public demo](https://zeroxtrace-demo.onrender.com/)** · Read-only synthetic evidence · No sign-in required

Open an incident, follow its timeline and ask Copilot why it received its score. Use sample questions only. The free service may take a moment to wake up.

This is the sanitized portfolio release of CyberRange AI, an independently developed private security engineering project. It starts with a separate Git history. The original lab database, configuration and credentials stay private.

**A local SOC investigation workbench for a multi-VM security lab.** 0xTRACE turns Splunk observations into reviewable incidents. An analyst can trace a score back to individual events, check MITRE ATT&CK mappings and record a decision without handing an AI model control of the lab.

One investigation illustrates the problem. Splunk returned nine observations for three native Sysmon processes. Counting every copy gave a risk score of 40. Counting each verified execution once gave 28, with all nine observations still available for review. [Read the case studies](docs/incident-case-studies.md).

**Seven offline-tested rules · Three positive live validations · Five lab incidents · 124 passing regression tests**

![Synthetic SOC overview with incident activity and severity distribution](docs/screenshots/overview.png)

*Isolated synthetic demo. All portfolio images use temporary data and deterministic assistance.*

## Explore the analyst workflow

| View | What to inspect |
| --- | --- |
| [Incident queue](docs/screenshots/queue.png) | Search, filter by status, severity or risk and select an incident |
| [Investigation and timeline](docs/screenshots/investigation.png) | Compare facts with inferences, download a report and review notes in the local workspace |
| [Risk breakdown](docs/screenshots/risk.png) | Trace deterministic scoring factors |
| [MITRE ATT&CK](docs/screenshots/attack.png) | Compare implemented techniques with observed evidence |
| [SOC Copilot](docs/screenshots/copilot.png) | Ask about evidence, risk and approved next checks |
| [Infrastructure](docs/screenshots/infrastructure.png) | Separate direct connectivity checks from recent source activity |
| [Detection catalog](docs/screenshots/rules.png) | Review thresholds, sources and validation limits |

## Private lab architecture

~~~mermaid
flowchart LR
  A[Windows and Linux VMs] --> S[Splunk]
  B[Suricata and Nginx] --> S
  S -->|Search only| P[Python collector]
  P --> D[Detection engine]
  D --> L[(SQLite)]
  L --> F[FastAPI]
  F --> R[React dashboard]
  F <-->|Restricted choices| O[Optional local Ollama]
~~~

The stack includes Python, FastAPI, Uvicorn, SQLite, React, Tailwind CSS, Vite and Playwright with Chrome. The live lab adds Sysmon, Windows Security, Linux sshd, Suricata EVE and an Nginx proxy for Juice Shop. [Architecture and trust boundaries](docs/architecture.md)

~~~mermaid
flowchart TD
  A[Reviewed bounded export] --> B[Normalize and identify copies]
  B --> C[Apply thresholds and group observations]
  C --> D[Score unique evidence and map techniques]
  D --> E[Review timeline and original indexed observations]
  E --> F[Record analyst status and notes]
  F --> G[Download local incident report]
~~~

Fired alerts can also enter the queue as metadata alone. Direct collection is opt-in and bounded to 300 candidates over 15 minutes, at least five minutes apart. Dashboard refreshes read local state.

## Public demo and private lab

| Capability | Hosted Render demo | Private live SOC lab |
| --- | --- | --- |
| Evidence | Synthetic snapshot regenerated at startup | Authorized Splunk telemetry and persistent incident history |
| Investigation | Read-only timeline, risk factors and synthetic report | Analyst status, notes and local reports |
| Copilot | Deterministic answers, no model calls | Deterministic findings with optional local Ollama prioritization |
| Access | Public HTTPS | Operator workstation on loopback |

The hosted service has no connection to the private lab. The case studies and live validation results describe the lab. The local demo in the quick start uses its own disposable data and allows practice reviews. See the [deployment checklist](docs/release-checklist.md) and [Render guide](docs/render.md).

## Quick start

Clone the private repository with an authorized GitHub account and change to its directory.

~~~powershell
git clone https://github.com/utkarshc06/0xTRACE.git
cd 0xTRACE
~~~


Tested on Windows with Python 3.15.1, Node 24 and npm 12. From the repository root in PowerShell, start the isolated demo without lab credentials.

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
npm.cmd --prefix frontend ci
npm.cmd --prefix frontend run build
.\.venv\Scripts\python.exe -m backend.serve --demo
~~~

Open http://127.0.0.1:8766 and confirm the synthetic banner. Demo storage is temporary. Splunk and model calls are disabled.

For **live mode**, follow the [setup guide](docs/setup-guide.md) to configure the ignored lab.local.toml and independently verified public certificate. Use a search-only account and the masked prompt. Run the same launcher with --direct in place of --demo on port 8765. Omit both flags for fired alerts only. Back up the database before upgrades.

For **optional local AI**, set SOC_PROVIDER to ollama and SOC_MODEL to qwen3:4b before live startup. Keep SOC_ALLOW_EXTERNAL at 0. The [AI guide](docs/ai-investigation.md) covers loopback inference, cache and fallback indicators.

## Detection coverage

| ID | Source and qualifying condition | Historical live result |
| --- | --- | --- |
| SOC-001 | Linux sshd, five failed passwords per source in 15 minutes | Partial |
| SOC-002 | Suricata, 20 distinct TCP ports per source and target in five minutes | Partial |
| SOC-003 | Sysmon, one qualifying PowerShell encoding marker | Positive |
| SOC-004 | Windows Security, five 4625 events per host in five minutes | Partial |
| SOC-005 | Nginx, five POST /rest/user/login responses with 401 per IP in five minutes | Partial |
| SOC-006 | Sysmon, three distinct approved discovery commands per host in five minutes | Positive |
| SOC-007 | Suricata signature 1000001, one match | Positive, validation only |

Technique mappings depend on observed behavior. PowerShell supports T1059.001, system discovery T1082, user discovery T1033, network configuration T1016 and process discovery T1057. Qualifying port and password patterns can support T1046 and T1110.001. The validation signature has no ATT&CK mapping.

[Detection logic](docs/detection-engine.md) · [Validation matrix](docs/validation-matrix.md) · [Operational record](docs/phase-8-5.md)

### Fresh PowerShell validation

Two harmless operator-run processes produced four indexed observations. The collector retained both distinct native identities in one correlated incident. Its risk was 44 versus 52 when counting every copy. Replaying the normalized records in isolated storage after restart created no additional incident. The older PowerShell case still lacks enough identity data for reconciliation.

## Security and privacy

The local dashboard stays on loopback with same-origin controls. The collector checks certificate identity and pinning. Only reviewed searches run. Local code controls citations, scores and ATT&CK. The model cannot execute commands or containment actions. Keep local settings, credentials, databases, reports and backups private. See [security policy](SECURITY.md) and [hardening notes](docs/security-hardening.md).

## Verification and next steps

With Chrome installed and the bundle built, run the offline suite and browser checks.

~~~powershell
.\.venv\Scripts\python.exe -m unittest discover -v
.\.venv\Scripts\python.exe -m tests.browser_smoke
~~~

The release passed 124 tests and three Chrome flows, including a local HTTPS simulation of hosted mode. This single-workstation lab has no independent penetration assessment. Delayed forwarding and export limits can hide events. See [troubleshooting](docs/troubleshooting.md).

## Project roadmap

- **Released** — Seven detection rules, evidence-preserving scoring, private lab investigations and a verified read-only Render demo across all seven pages.
- **Next validation** — Seek qualifying authorized lab evidence for SOC-001, SOC-002, SOC-004 and SOC-005. Keep their status partial until verified.
- **Reliability research** — Compare embedded event time, first arrival and repeated indexing for the same Windows records. Expand replay tests across source formats while preserving ambiguous historical records.

[Portfolio and interview guide](docs/portfolio.md) · [Private release checklist](docs/release-checklist.md)
