# 0xTRACE security and reliability review

This defensive review covers a single-operator lab. See the [release checklist](release-checklist.md) for the scope of the release audit.

## Findings and disposition

| Priority | Finding | Disposition |
| --- | --- | --- |
| Medium | Only investigation routes checked browser origins. The application lacked a streaming body cap. | Enforced loopback peer, exact Host and origin policy, Fetch Metadata checks, size and time limits across the app. No CORS grants. |
| Medium | Unreviewed alert names, validation inputs and upstream errors could reach API clients. | Public alert labels use the catalog. Rejected inputs and health errors use fixed text or status codes. Access logging is off in the launcher. |
| Medium | The masked login temporarily placed plaintext in the process environment. | Prompted credentials go directly to the pinned client. Secrets and reusable Basic authorization remain sensitive in memory. |
| Medium | Report downloads could be staged by mistake. | Added ignore rules for generated report downloads and backups. Check staged content independently. |
| Medium | Model packet safety depended on the caller and repeated JSON keys could be ambiguous. | Rebuild requests from the guide, check numeric bounds, reject ambiguous JSON and validate exact selections locally. No new model capabilities. |
| Medium | SOC-003 depends on Windows field extraction. Timing uncertainty can obscure fresh detections. | XML extraction is covered by tests. Forwarding delay remains open. |
| Low | A cold model exceeded the previous request timeout. | Bounded local deadlines and one in-flight inference. Busy and invalid requests retain deterministic output. |

## Route and storage review

All HTTP routes share the local middleware. Both launch paths bind 127.0.0.1 with proxy headers disabled. Live uses port 8765 and the isolated demo uses 8766. Allowed hosts are localhost and 127.0.0.1 with an optional numeric port. Browser origins must match the HTTP authority. Requests without Origin remain available to local nonbrowser clients. No access tokens or cookies authenticate callers. Interactive OpenAPI pages are disabled.

| Methods and paths | Reviewed behavior |
| --- | --- |
| GET / and /assets | Built files only. Dashboard CSP, frame denial, no sniffing, same-origin resources and no-store responses. |
| GET /health, /ai/status, /rules | Local state, provider labels and reviewed catalog. No backend connection initiated by refresh. |
| GET /dashboard, /incidents, /detections | Fixed time choices or bounded pagination, reviewed public labels and local snapshots. |
| GET /incidents/{id} and suffixes /detail, /risk, /correlations, /timeline | Positive signed 64-bit incident ID, bound SQLite values, bounded evidence and pagination. |
| GET /incidents/{id}/report | Plain text assembled in memory from normalized fields, fixed filename with numeric ID, no user path, raw payload, search ID or command line. Contains sensitive normalized evidence. |
| POST /incidents/{id}/analysis, /summary, /recommendations | Bodyless, validated selection or deterministic fallback. |
| POST /copilot | JSON only, 8192-byte streamed cap and 500-character question limit. Local intents and restricted incident selection. No shell or SPL interpreter. |

One process limits HTTP requests to 600 per minute and investigation requests to 30 per minute. The body read deadline is five seconds. The launcher limits concurrency to 64. A local client can still exhaust these shared limits. Invalid requests may be rejected by the HTTP server before middleware runs. Avoid debug logging.

Database values use SQLite parameter binding. Variable query fragments are internal clauses or a direction selected from ASC and DESC. Search parameters must match complete templates in the client. Keep reviewed SPL in backend/queries.py. The direct export stays at 15 minutes, 300 candidates and at most one scheduled attempt per five minutes. The ingestion query runs sequentially after success. No changes to production SPL in this review.

## AI boundary

Model access defaults to off. Gemini needs explicit provider selection, a model, SOC_ALLOW_EXTERNAL=1 and a key. It receives the same approved guide fields and aggregates as local inference. No free text from operators, logs, addresses, hostnames or event IDs is submitted. Keep external processing off where aggregate export is prohibited. Demo mode disables both providers and Splunk.

Local Ollama uses fixed loopback HTTP. Proxies and redirects are disabled. The daemon must itself be trusted and configured for local execution. The normal Ollama HTTP timeout is 30 seconds with a 33-second outer bound. Gemini retains 10 and 13 seconds. Responses are capped at 65536 bytes and compressed responses rejected. A failed packet is cached for 30 seconds. No automatic retry. The separate synthetic warm-up check has its own longer deadline. The application cannot guarantee daemon memory limits or cancellation of work already accepted.

## Dependency and secret review

Audit each proposed commit with a redacted scan and review all reachable history and tracked assets before distribution. Check dependencies from a clean installation. See the [release checklist](release-checklist.md) for limitations.

## Timing investigation

Subsecond negative delays are consistent with index timestamp precision. Minute-scale delays require paired records to distinguish forwarding, repeated indexing and timestamp parsing. Avoid attributing a cause from aggregate delays.

### Manual checks using existing records only

1. Record near-simultaneous UTC readings and synchronization state on the workstation, Windows source, indexer and relevant Linux sensors. On Windows use the following read-only commands.

~~~powershell
[DateTimeOffset]::UtcNow.ToString("O")
Get-Service W32Time
w32tm.exe /query /status
w32tm.exe /query /source
~~~

2. On Linux run the following. Use the chrony commands only if already installed.

~~~sh
date -u
timedatectl status
chronyc tracking
chronyc sources -v
~~~

3. In the existing Splunk event viewer compare event time against embedded Sysmon UTC for the same record. Persistent whole-hour offsets suggest time zone extraction issues. Compare indexed time with event time on the same row. Never subtract unrelated group maxima. Subsecond negative values can reflect precision. Larger negative offsets warrant clock and extraction review.
4. With clock agreement established, compare the earliest indexed copy and later copies of the same record. A timely first copy followed by late copies suggests replay. A delayed first copy calls for read-only review of existing forwarding queue, connectivity, VM suspend and indexing history. These intervals include more than network transit. Check source clocks before attributing causation.
5. Use the existing Infrastructure timing breakdown for the next authorized observation. Negative offsets are excluded from latency statistics. Missing fields and capped exports limit the conclusions. Do not resync clocks, change configuration or generate activity for these checks.

## Positive detection backlog

Three rules have matched genuine lab telemetry. The [validation matrix](validation-matrix.md) tracks remaining gaps for SOC-001, SOC-002, SOC-004 and SOC-005.

Obtain separate explicit approval for any production SPL change or fresh controlled activity. Keep thresholds, collection bounds and sensor configuration unchanged. Use the project virtual environment for offline regression tests and Chrome smoke tests. Run the frontend build after UI changes.

The analyst workspace includes POST /incidents/{id}/review for local status and notes. It shares the JSON size limit, requires an exact local Origin and X-SOC-Review header, and checks the current revision under a SQLite write transaction. Notes are sensitive local annotations, excluded from provider packets and report text. The collection interface remains read-only.

POST /ai/ollama-status requires the same origin and investigation budget. Only a configured local Ollama provider can issue the fixed, bounded, proxy-free model inventory check. It returns the configured name and check state. Refreshing the dashboard does not probe the daemon.
