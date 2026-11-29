---
name: assess-project-documentation-package
description: Assess whether a defined set of project documents and evidence is sufficient for a named operations team to take over specific responsibilities. Use for handover readiness, topic coverage, evidence gaps and acceptance conditions.
---

# Assess a project documentation package

Establish the handover decision first. Name the receiving role, tasks, access, system boundary, source revision, environment and stage. Identify which standards the project has adopted and which are drafts. Ask for missing decision criteria only when the package and its owner cannot supply them. Use existing material in read-only mode.

## Trace duties to usable evidence

1. From the package index, map each duty to the exact source path and section the recipient can use. Consider ownership, architecture, deployment, rollback, access, diagnostics, integrations, recovery and acceptance. Right-size the list for the stated duties. Record a reason and responsible party for material exclusions. One document may cover several topics.
2. Walk a representative integration through the procedure, contract, diagram and register. Compare identifiers, direction, environment, authentication reference, trigger, failure behavior, monitoring and owner. Check whether the intended reader has access to the referenced material and observations.
3. For each claim distinguish a documented design, a recorded observation in a particular environment, an explicitly failed check and an unknown outcome. Record exactly what an observation establishes. An open network path, a parsed configuration, observed retries and a successful business transaction each support different claims.
4. For any newly supplied receipt, compare its subject, operation, revision or digest, environment and outcome against the specific duty. Change only rows that it supports. A matching backup checksum supports a copy; a successful isolated restore and readback can support recovery of that file. To accept recovery of live delivery, look for evidence that processing resumed and the affected work reached a known outcome.
5. Give a readiness decision for the requested responsibilities. A package may support configuration inspection and escalation while independent incident response remains open. For every material gap name the documented owner, or qualify a proposed owner, and specify a test with an observable outcome. Do not invent missing privileges or execute operational procedures during document assessment.

A concise handover report includes the scope and revision, a table with duty, source, supported claim, gap, owner and acceptance condition, and a final decision listing any duties ready for transfer. Mark inaccessible references explicitly. Use the project's existing plan for follow-up tasks when requested.

## Inspect a configuration-file restore receipt

When a packet includes a JSON execution receipt in the supported format, the optional helper checks it against the assessor's expected subject, backup and readback command. From the installed skill directory:

```sh
python scripts/check_restore_receipt.py ./handover --scope app/redelivery.json --source backup/redelivery.json --command "python app/show_delivery.py"
```

Review the receipt's provenance and content in context. The helper reads packet files and reports whether the file-level observation is recorded. Other evidence formats require direct review. Keep independent claims about diagnostics, retries, deduplication and service recovery tied to their own evidence.
