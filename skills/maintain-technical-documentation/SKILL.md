---
name: maintain-technical-documentation
description: Update or audit canonical technical procedures, diagrams and integration registers after a contract or configuration change, or prepare operational handover documentation for a defined reader. Use for content and evidence review. Exclude site generation, journal-only changes and cross-repository delivery coordination alone.
---

# Maintain technical documentation

Start at the project's documentation index. Identify the reader, task, owner, authoritative contract revision and previous document revision. Trace the affected identifiers to the procedure, diagram and register. Use the document types and access rules already in place.

Before editing, capture the original procedure from the baseline as bytes. Preserve command blocks, conditions and permissions through editorial changes. Put prerequisites before execution and give observable results, stop conditions and a recovery or escalation route supported by the source. When a command itself must change, review its intended change separately against the new interface.

Check claims in context. For each changed assertion record its source field or verification evidence. Compare direction, identifiers, total attempts versus retries, timing and exhaustion behavior wherever applicable. Include claims about success as well as failure. Remove an unsupported inference or assign the open verification to an owner. A configuration read establishes configured behavior; a runtime claim needs corresponding observations.

From the installed skill directory, run the read-only helper on the chosen source files.

~~~sh
python scripts/check_docs.py commands baseline.md revised.md
python scripts/check_docs.py facts contract.json procedure.md --line 'Total attempts: {max_attempts}' --line 'Dead-letter queue: {on_exhaustion}'
~~~

The command check compares ordered standalone shell and unlabeled fenced blocks including delimiters, indentation and line endings. Inspect inline commands, unfenced procedures, quoted Markdown and other languages manually. The facts check expects reviewed, uniquely labelled whole lines, with placeholders for top-level scalar JSON fields. Choose labels from the actual document. For prose, tables and diagrams, independently compare the full sentence, row or edge with its source. Passing selected lines does not establish semantic accuracy for other text.

Verify links from the reader's index and audience access to references. Report changed pages, exact checks and remaining evidence gaps. Use the existing delivery workflow for publication when requested.
