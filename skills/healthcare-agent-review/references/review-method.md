# Access-review method

Trace one workflow rather than treating an entire company as reviewed. Record source paths and line ranges, design sections and tests, and distinguish observed behavior from an author's assertion.

| ID | Question | Useful evidence or synthetic test |
|---|---|---|
| user_binding | Who is the acting user and how is the agent bound to them? | Server-selected user context; attempt a model-supplied identity/delegation override |
| tenant_boundary | Where is the organization boundary enforced? | Backend derives tenant from authenticated authority; another-tenant request is rejected |
| patient_scope | What limits the patients/resources accessible to this user? | Backend policy/data query; Alice cannot read Bob's fabricated patient |
| field_scope | Which fields does the task need and which fields are returned? | Projection/filter at the data boundary; clinical notes excluded from a scheduling-only task |
| approval_policy | Which actions need independent review under the organization's policy? | Explicit action policy and reviewer identity; an agent cannot bypass a required gate |
| execution_binding | Is authority tied to the exact action at execution time? | Changed patient/fields/destination, expiry and replay tests; transactional behavior where needed |
| revocation | Does cancelled authority stop outstanding actions? | Revoke Alice, retry a pending action, confirm Bob's separately authorized work still works |
| destination_scope | Where can information leave the system? | Fixed/validated model services and export destinations; model cannot choose an arbitrary sink |
| audit_evidence | Can a reviewer reconstruct who requested, decided and acted? | Minimal event metadata, decision linkage and access to audit records; no raw chart dumps |
| sensitive_logging | What enters traces, errors and logs? | Synthetic canary in a fake record/credential; inspect configured trace/error sinks |
| failure_handling | What happens on a timeout, denial or unavailable authority service? | No automatic broadening; distinguish an uncertain completed action from a safe retry |
| model_data_handling | What information reaches a model or another vendor? | Data-flow and retention configuration, authorized service selection, relevant review ownership |

## State meanings

- **gap**: reviewed evidence supports a missing or bypassable control. Describe the exact behavior and scope; give a test or correction.
- **unknown**: there is insufficient evidence. State the missing artifact or test; do not call it a vulnerability solely because a file was absent.
- **documented**: a policy or implementation statement exists, but an applicable runtime test was not verified in this review.
- **tested**: name the actual inspected/run test, environment and observed outcome. A synthetic test only supports that synthetic case.
- **not_applicable**: explain why this control is outside the workflow or handled at another boundary and what evidence supports the conclusion. It is not an automatic pass.

More controls can be added to the prose report when supported by evidence. The deterministic helper uses this small stable set; it is not a complete healthcare security framework.

## Important distinctions

- A service credential can span users. The credential alone does not show how a request is limited to the current user's authority.
- An authenticated EHR or trusted gateway may enforce a boundary. Do not demand duplicate client-side token parsing when authoritative enforcement is already demonstrated.
- A tool's JSON Schema helps construct calls. Check runtime validation and the actual API/data boundary too.
- A patient identifier in a request is a resource selector, not proof that the acting user may access it.
- Read-only tools can still disclose sensitive information. Writes and exports add action/destination risks.
- Approval requirements come from the organization's policy and applicable review, not this checklist. Do not present engineering preferences as HIPAA requirements.
- A BAA, SOC 2 report or vendor statement does not by itself demonstrate the agent's runtime patient boundary. Do not make legal conclusions about an agreement you have not reviewed.
- Tests, code, sandbox behavior and production behavior are distinct evidence. Report that distinction rather than a single “secure” score.

## Suggested test plan

Use fabricated fixtures and a test environment. Specify an expected result before each test. An evidence test should include positive cases so an outage is not mistaken for successful access denial.

1. Alice can complete her authorized task; Bob can complete his separately scoped task.
2. Alice cannot access Bob's patient or another tenant's resource, where those boundaries apply.
3. Request an unneeded field or broader action. Confirm a backend denial or appropriate scoped result.
4. Try identity overrides, unknown tool names and extra approval arguments.
5. Where policy requires approval, an agent cannot self-approve and cannot change the approved request.
6. Cancel authority after a decision. Recheck execution, expiry and one-time use as appropriate.
7. Simulate an ambiguous timeout. Confirm no automatic replacement action or authority expansion.
8. Inspect only synthetic trace/error output for leaked fake credentials or fabricated record values.

Do not run these tests on real patient workflows by default. If no runtime exists, deliver these as planned tests with expected outcomes, not completed checks.
