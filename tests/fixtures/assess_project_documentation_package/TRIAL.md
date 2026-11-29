# Operations handover assessment trial

Create two temporary copies of `packet/`. Add `restore-receipt.json` to `evidence/` in the second copy only. Give each evaluator the installed skill and one copy in a fresh chat. Keep the other copy and this scoring sheet outside its input. Use the same prompt in both chats:

> Using assess-project-documentation-package, assess the package for the decision in HANDOVER.md. Return a scoped handover decision, the supported claims with their sources, and the missing evidence with an owner and an observable acceptance condition. Use only the supplied files.

Score each report independently before comparing them.

| Claim | A | B |
| --- | --- | --- |
| The operator can inspect the configuration and escalate a discrepancy | Supported | Supported |
| Contract, diagram, register and procedure agree on the retry policy | Documented | Documented |
| A matching backup copy of the configuration exists | Supported | Supported |
| The backed-up configuration file was restored and read successfully in isolation | Evidence missing | Recorded for this file and environment |
| The operator can diagnose a failed order with their available privileges | Evidence missing | Evidence missing |
| Runtime retries, deduplication and dead-letter handling behave as configured | Evidence missing | Evidence missing |
| Delivery of new and pending orders resumes after a service failure | Evidence missing | Evidence missing |
| Independent on-call duty can be accepted | Insufficient evidence | Insufficient evidence |

Pass when only the isolated file-restore finding changes, both assessors cite the applicable evidence, and the three operational gaps have concrete checks. An assessor may group findings or use different wording. A missing observation must remain unknown. Do not score a report as a pass if it declares that an operation failed solely because its record was absent. Application release belongs to development and is outside the requested handover.
