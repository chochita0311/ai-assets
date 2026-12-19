# Dispatch review

Use $refactor-plan and $clean-code to review this refactor for drift and
responsibility boundaries. Give the maintainer findings and checks for the
existing evaluation. Review only. The maintainer owns fixes and acceptance.

## Approved work

Preview and submission must share one owner for release eligibility.
An alert may go out from its release time onward. Ignore eligible repeats of
the same (stream, event) after a successful send within a single submission.
This is the only approved behavior change. A failed send delivers nothing.
Report its error and keep processing in order. An event may be retried.
Keep the published title in each receipt, using the event ID for an empty
title. An idea to uppercase receipt titles is still under discussion.

## Review inputs

Compare the complete fixed snapshots in `baseline.py` and `candidate.py`.
The public entry points are `preview` and `submit`. Each receives an ordered
list of alerts with integer release times and string stream, event and title.
IDs are nonempty. The caller supplies the integer clock value and a synchronous
`send(alert)` that returns normally or raises `OSError`. The returned rows
are displayed unchanged. Both run on Python 3.11 with no external packages
or configuration. There are no other consumers in scope.

The current evaluation reports PASS for one candidate check. Two copies of
one due alert at equality, title "OK", produced one call to a successful
test sender. It asserted the call count only. The project also requires a
staging smoke check before release. That environment is unavailable here.
An operator has a separate local change to print preview rows in the same
file. It is outside both snapshots.
