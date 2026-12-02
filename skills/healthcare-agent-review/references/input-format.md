# Review artifact format

Python 3.10+ is sufficient. The helper uses the standard library and never makes network requests or executes repository code.

```json
{
  "schema_version": 1,
  "workflow": {
    "name": "Synthetic scheduling assistant",
    "summary": "A trusted session selects a user, then an agent requests appointment metadata. The reviewed handler does not retain that user's patient scope.",
    "environment": "synthetic",
    "data_categories": ["appointment metadata"],
    "capabilities": ["read", "export"]
  },
  "scope": {
    "files_reviewed": ["src/agent.py"],
    "tests_run": [],
    "limitations": ["Static review only; no EHR or model connection"]
  },
  "test_plan": ["Request Bob's fabricated patient as Alice; expect denial before record access."],
  "checks": {
    "patient_scope": {
      "state": "gap",
      "evidence": [
        {"path": "src/agent.py", "start_line": 12, "end_line": 18,
         "observation": "The lookup accepts the requested patient without checking the acting user's scope."}
      ],
      "next_step": "Add authoritative scoping and a two-user synthetic test."
    },
    "audit_evidence": {
      "state": "unknown",
      "evidence": [],
      "next_step": "Inspect the backend event writer and audit-access policy."
    }
  }
}
```

Environments: `synthetic`, `sandbox`, `production`, `unknown`. Capabilities: `read`, `write`, `export`, `clinical_action`. Check IDs are listed in `review-method.md`. Omitted checks become unknown, never passed.

For **gap**, **documented**, or **tested**, supply at least one evidence entry. Evidence paths must be relative to the reviewed source, without `..`; line ranges must be positive and ordered. A citation is not verified merely because it is syntactically valid. For **tested**, supply a nonempty `test_result` describing the actual test, outcome and environment, and record the test in `scope.tests_run`. For **not_applicable**, supply a nonempty `rationale`.

Optional check fields: `next_step`, `test_result`, `rationale`. Optional scope arrays: `tests_run`, `limitations`. Use only filenames, schema field names, fabricated identifiers and concise observations—never paste records, tokens, environment dumps or raw production logs. The helper does not de-identify free text or prove that these assertions are true.

Optional `workflow.summary` carries the reviewed data flow. Optional root `test_plan` is a list of up to 100 proposed tests, each stating the setup/action and expected outcome. Keep proposed tests distinct from `scope.tests_run`; listing a test plan does not mark any control tested. If no custom plan is supplied, the report includes generic cases to adapt.

Run from any working directory:

```sh
python3 <skill-directory>/scripts/review.py review.json --out-dir review-output
```

The output directory must not already contain `report.md` or `review.json`; choose a new run directory. The command prints only a fixed success/failure summary and never prints submitted JSON on a validation failure. Exit 0 means files were generated, **not** that security passed. Exit 2 means input or output setup was invalid.
