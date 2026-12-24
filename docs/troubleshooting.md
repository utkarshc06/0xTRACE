# 0xTRACE · Troubleshooting

## Empty queue

Confirm the port and mode. Compare 24 hours with seven or 30 days. Check the collector's last success, source coverage and truncation. The ingestion strip uses a separate 15-minute measurement. Inspect the project-root incidents.sqlite3 read-only before considering migration. Never reset the database to resolve a filter issue.

## Windows latency

Historical Sysmon samples showed minute-scale delays. Windows main candidates can come from several channels. Report a missing timing sample as unavailable. Never infer the forwarding delay of one process from unrelated aggregates.

Operators reported synchronized VM clocks during a prior check. Clock synchronization alone cannot exclude transient offsets, parsing errors or buffering. The underlying cause remains unresolved.

1. On monitored Windows, inspect Get-Service Sysmon64,SplunkForwarder,W32Time and w32tm /query /status. On the indexer VM check timedatectl status. Record offsets, sources, last sync and VM pauses at the same instant.
2. For an already authorized record, compare embedded Sysmon UTC with parsed event time after conversion to UTC. Check timezone and parsing if offsets repeat. Whole-second index timestamps can explain small negative fractions. Investigate larger negative intervals separately.
3. Compare the earliest index time to event time for that same native identity. Record later copies separately. Check existing queue history, forwarding connectivity and indexer load across that interval. A large first delay suggests transport or processing lag. Later copies can enlarge the measured tail.
4. If the export lacks the needed pairing, record the gap. Never combine maxima from unrelated records. Obtain explicit approval for new SPL. Leave clocks, forwarders and sensors unchanged.

## Collection or model unavailable

For TLS failures, independently recheck the configured certificate name, pin and validity. Stop on authentication rejection and verify account access locally. Never paste secrets into logs. A capped export needs a documented coverage caveat. For a deterministic response, check mode, installed model and local provider status. Allow cold startup to complete before retrying manually.

## Demo or build failure

Confirm Node and Python versions in the [setup guide](setup-guide.md). Build before starting the server. Check Chrome installation and loopback access. Stop a previous process gracefully if it owns the demo port.
