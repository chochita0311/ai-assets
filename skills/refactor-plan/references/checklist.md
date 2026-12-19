# Refactor Plan Checklist

Use this as the final yes-or-no validation after applying [method.md](method.md).

## Scope And Structure

- Is the work classified as structural, behavioral, or semantic?
- Is behavior-preserving work separated from intentional change?
- Are the baseline, scope, non-goals, and invariants explicit?
- Does every phase have one purpose, bounded targets, validation, and an exit gate?
- Does the plan preserve existing repository conventions and historical rationale?

## Contract And Risk

- Are interface, schema, persistence, side-effect, transaction, concurrency, and generated-artifact risks addressed where relevant?
- Are baseline behavior, current requirements, authorized deltas with their sources, and open proposals distinguishable?
- For a requested ownership change, do all affected peers use the intended owner?
- Are wiring, startup, runtime, and regression checks included when required?
- Are unresolved facts marked provisional?

## Parity And Merge Claims

- For every parity or merge-safety decision, including a hold, are the baseline and candidate frozen separately, with each side's dependency, configuration, environment, and guidance identities or evidence gaps recorded?
- If the request names a moving reference, was it rechecked at close and was any change reconciled before making a current-reference claim?
- Were baseline paths and candidate changes reconciled in both directions, including unmatched additions and removals?
- Were query, write, output, side-effect, and failure semantics audited where relevant, with a reason for each category that has no path in scope?
- Do witnesses distinguish what was inspected, executed and observed, including relevant terminal values, subsequent actions, lifecycle/recovery paths, types, predicates and dependency branches?
- Was independent review need assessed proportionally, with actual discovery/dispute exposure and any required independence gap recorded?
- Were candidates adjudicated with counterevidence and valid fixtures, separating the fact of a difference, its authorization, decision impact, claim status and action?
- After repairs or changed inputs, were affected witnesses renewed using whole-scope and change comparisons, checking both the trigger and a case to preserve?
- Were actual hard limits, their sources, and their action/resource/task scopes distinguished from revisable planning allowances, with justified revisions and integration, verification, and cleanup capacity recorded?
- Were cumulative usage, spent attempts, unresolved objections, commitments, remaining capacity, and stop/resume conditions preserved across changed inputs and sessions without treating a planning checkpoint as a forced task stop or exhaustion as acceptance?
- Did each further pass have material information or decision value, with worker return boundaries kept separate from overall acceptance and any real hard-stop partial result?
- Is overall parity `Unknown` or `Provisional` whenever required audit coverage is incomplete, with any confirmed regression still identified?
- Does the checkpoint answer the requested decision first and distinguish required repairs from remaining local or environment-dependent evidence where applicable? Use the [merge-check template](../templates/merge-check.md) when recording the decision.
- Was the frozen candidate checked for unrelated content, including in mixed files, separately from local edits and test inputs?

## Artifact Roles

- Does the active plan own future work rather than execution history?
- Do logs own completed work, blockers, runtime evidence, and handoffs?
- Is the dedicated merge-check used only when parity or merge safety is the active decision?
- When a workflow applies, are its existing evidence and approval boundaries respected, with evaluator result, coverage, parity and merge decisions distinct?
- If an execution log reports a current verdict, does it carry over the verdict, evidence basis and qualifications from a still-valid checkpoint for the same question, baseline, candidate and scope?
- If material inputs change or a new observation contradicts a matching decision, does the log link that decision, withhold the verdict, and identify the evidence to recheck?

## Final Question

- Could another reviewer judge the planned boundary and every safety claim without relying on conversation-only context?
