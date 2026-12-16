> **Fictional sample document** created for the Renewal Assistant capstone project. It is not a real contract. All companies, people, addresses and figures are invented.

# Monthly Service Report – Availability Summary

**Customer:** Vesterlund Energi AS  
**Order Form:** OF-2025-052 (Premium SLA, availability commitment 99.9%)  
**Reporting period:** July – November 2026  
**Prepared by:** Lumora Analytics GmbH, Site Reliability Engineering  
**Report date:** 05.12.2026  

## Monthly Availability

| Month | Minutes in month | Downtime (minutes) | Monthly Availability | Commitment met? |
|---|---|---|---|---|
| July 2026 | 44,640 | 9 | 99.98% | Yes |
| August 2026 | 44,640 | 31 | 99.93% | Yes |
| September 2026 | 43,200 | 255 | 99.41% | **No** |
| October 2026 | 44,640 | 237 | 99.47% | **No** |
| November 2026 | 43,200 | 52 | 99.88% | **No** |

## Incidents Affecting Availability

| Incident | Date | Duration | Priority | Summary | Root cause |
|---|---|---|---|---|---|
| INC-26-0912 | 12.09.2026 | 3 h 15 min | P1 | Platform unavailable in the EU-North region | Failed database failover during a storage upgrade |
| INC-26-0927 | 27.09.2026 | 1 h 0 min | P1 | Dashboards and API unavailable | Expired TLS certificate on the load balancer |
| INC-26-1019 | 19.10.2026 | 3 h 57 min | P1 | Platform unavailable in the EU-North region | Repeat of the storage failover fault (fix from INC-26-0912 not yet deployed to all nodes) |
| INC-26-1114 | 14.11.2026 | 52 min | P2 | Forecasting module and data imports unavailable | Network misconfiguration after a planned change |

## Remediation Status

- Storage failover fix deployed to all EU-North nodes on 02.11.2026.
- Automated certificate renewal and expiry alerts introduced on 30.09.2026.
- Root-cause analysis for INC-26-1114 in progress.

## Service Credits

| Month | Claim received | Credit tier | Credit amount | Status |
|---|---|---|---|---|
| September 2026 | 14.10.2026 | 10% | EUR 841.67 | Approved, not yet applied |
| October 2026 | 20.11.2026 | 10% | EUR 841.67 | Under review |
| November 2026 | – | 5% | EUR 420.83 | No claim received yet |
