# 0xTRACE · Three lab investigations

These sanitized cases summarize five genuine lab incidents from private development. All screenshots in the repository use separate synthetic data. The [operational record](phase-8-5.md) documents the earlier validation.

## SOC-003 · One marker, three observations

An operator printed a harmless literal on monitored Windows. The XML adapter identified an eligible PowerShell process and a matching command-line marker. The incident began at Medium 40. Later collection showed three different indexed fingerprints in the same event second and Medium 48. An analyst flagged the identity gap for investigation.

None of the three stored observations had a native record number. The controlled activity supports detection validation. It cannot prove how many distinct executions the index contains. We retained all three and the existing score. Offline replay tests now cover complete native IDs and a collector restart. The older score remains 48.

### Follow-up with complete identity

Two operator-approved harmless marker executions were followed by four process observations on one endpoint. Two distinct native record numbers and two embedded UTC values separated the executions. Each had two indexed fingerprints. The two executions were correlated in one new incident. One execution alone scored 40, two scored 44 and the indexed comparison was 52. All four observations remained available.

A local disposable replay first saved the two unique records. After a storage restart, adding the indexed copies retained one incident and score 44. Repeating the same input added zero observations. No raw records or identity values are distributed. Event matching validates the rule and provides no evidence of compromise.

## SOC-006 · Discovery and repeated indexing

Two separate discovery incidents each had nine indexed observations representing three native process records. The analyst compared the process identities and the indexed comparison score of 40 with the native score of 28. System and user discovery supported T1082 and T1033. The incident timeline and downloaded report were checked in Chrome.

Only operator-confirmed records qualify for lab attribution. Process names alone cannot establish authorization. The cases also explained why an empty 24-hour queue could coexist with historical evidence visible over seven days.

## SOC-007 · Sensor path validation

A single approved echo between isolated VMs matched Suricata signature 1000001. The operator verified the route and marked the incident Resolved. The single observation supports a functioning test path at that time. It carries score zero and no ATT&CK attribution. It says nothing about detection of a multi-port sequence.
