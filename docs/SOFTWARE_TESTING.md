# Software testing report

## Scope and results

The following manual checklist results were reported by the project tester. Some checks confirm earlier results rather than independent new executions.

| Stage                                       | Result                     |
| ------------------------------------------- | -------------------------- |
| 7.1 Repository and code validation          | Passed; count not recorded |
| 7.2 Administrator authentication            | 13/13                      |
| 7.3 Student, RFID and wallet management     | 36/36                      |
| 7.4 Product and inventory management        | 18/18                      |
| 7.5 RFID and virtual dispensing             | 39/39                      |
| 7.6 QR payments and recovery                | 80/80                      |
| 7.7 Error handling and duplicate prevention | 86/86                      |
| 7.8 Persistence and restart recovery        | 92/92                      |
| Dependency security validation              | 11/11                      |
| Post-merge security validation              | 20/20                      |
| 7.9.2 Final functionality                   | 24/24                      |
| 7.9.3 Hardware readiness review             | 16/16                      |
| Counted checklist items                     | 435/435                    |

Phase 7.9.1 repository validation was reported passed; its separate checklist is not included in the total. Phase 7.9.4 documentation sign-off remains pending merge and validation.

## Automated validation

PR [#16](https://github.com/Gitter-25/smartvend/pull/16) resolved six reported dependency vulnerabilities. The tester reported 23/23 automated tests, successful formatting and production build, and zero findings from both npm audit commands. The [main branch CI run](https://github.com/Gitter-25/smartvend/actions/runs/47515463870) passed for merge commit `cccd11e7acdde8d3a636b8bee0f8248c649d6ed9`.

## Final test baseline

| Product       | Price  | Stock |
| ------------- | ------ | ----- |
| Bottled Water | PHP 25 | 17    |
| Biscuits      | PHP 15 | 5     |

Total test wallet balance: PHP 395. No unresolved dispensing jobs were reported.

## Limitations

- RFID purchases used simulated device API requests; physical reader, buttons and firmware remain untested.
- QR payments used PayMongo sandbox only. Natural checkout expiry duration was not established; controlled provider expiration and restart recovery were tested.
- Database backup integrity and table equality were checked; a full restore was not performed.
- Payment during backend downtime, public webhook delivery and live payments were not independently manually verified.
- Exact board pinouts, university ID compatibility, PN532 driver and voltage compatibility, and secure ESP32 network connectivity remain pending.
- UID-based identification is not clone-resistant payment authentication.

No physical items or real money were dispensed or transferred. Hardware readiness means planning and software API readiness, not physical acceptance.
