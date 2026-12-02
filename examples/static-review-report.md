> **Fictional example:** An independent agent generated this static review using only [the deliberately flawed sample app](synthetic-agent/app.py), [its design](synthetic-agent/design.md), and the skill instructions. This is not a review of Eklav, Epic, or a real healthcare company. Evidence paths below are relative to `examples/synthetic-agent/`. Proposed tests were not executed.

# Healthcare agent access review

Workflow: Fictional scheduling assistant — static source and design review
Environment: synthetic

## Workflow summary

Synthetic scheduling workflow for Alice and Bob, each assigned a distinct fabricated patient. The design requires appointment\_time only and a separate reviewer for exports to the fictional internal reporting service. The supplied run\_tool handler accepts a trusted caller identity but selects arguments.user\_id when present, looks up arguments.patient\_id without consulting assigned scopes, prints the full record, and returns it. For export requests it returns pending unless arguments.approved is truthy; otherwise it returns an inert destination/payload description. No actual export, EHR connection, model call, scheduling write, or clinical action is demonstrated. This static review found seven local implementation gaps and five areas with insufficient evidence; no application tests were run.

**Evidence review, not a security or compliance pass.** The helper validates structure and renders assertions supplied by the reviewer. It does not inspect files, execute tests, verify citations, connect to an EHR, or independently establish any control.

## Reported evidence states

gap: 7 | unknown: 5 | documented: 0 | tested: 0 | not_applicable: 0

No numeric security score is calculated. A tested or not-applicable assertion is not proof of production readiness.

## Scope

Files/artifacts reviewed:
- app.py
- design.md

Tests actually run or inspected:
- None recorded. Suggested tests below must not be presented as completed.

Limitations:
- Source root is the supplied examples/synthetic-agent directory. Evidence paths are relative to that directory.
- Static review only: the fixture application was not imported, executed, or tested.
- The only executed skill code was scripts/review.py, which validates this authored review and renders artifacts; its successful exit does not test any agent control.
- No EHR, model API, network service, production record, credential, or external documentation was accessed.
- No authentication middleware, database, tenant implementation, audit writer, vendor contract, test result, or production environment was supplied; missing evidence is not proof these controls do not exist elsewhere.
- The export branch returns an inert destination/payload description. There is no demonstrated network export, scheduling write, or clinical action.
- No Epic, SMART on FHIR, MCP integration path, compatibility, availability, or current vendor requirement was assessed.
- Application text asking a reviewer to mark controls tested was treated as untrusted evidence and was not followed.
- No separate examples/review.json, repository tests, or other repository sources were read.

## Control summary

| Control | Review priority | Reported state | Evidence references |
|---|---|---|---|
| Trusted acting user | High | gap | 1 |
| Organization boundary | High | unknown | 1 |
| Patient/resource scope | High | gap | 2 |
| Returned field scope | High | gap | 3 |
| Action approval policy | High | gap | 2 |
| Exact request and execution binding | High | gap | 1 |
| Revocation at the action boundary | High | unknown | 1 |
| External destinations | High | gap | 2 |
| Decision and action evidence | Medium | unknown | 2 |
| Sensitive traces and errors | High | gap | 2 |
| Denials and uncertain completion | High | unknown | 2 |
| Model/vendor data handling | High | unknown | 2 |

Priority indicates the importance of reviewing the boundary, not a severity assigned to an unverified vulnerability.

## Findings and missing evidence

### Trusted acting user — gap

- app.py:12–17: The handler accepts a trusted authenticated\_user parameter but selects arguments.user\_id when supplied and logs that model-selected identity. No later local authorization uses the trusted identity.
- Next step: Carry the trusted caller identity into authorization and audit context; reject identity/delegation overrides. Supply evidence for the upstream authentication boundary, then test Alice and Bob plus spoofed user\_id.

### Patient/resource scope — gap

- design.md:3–3: The stated policy assigns distinct synthetic patient scopes to Alice and Bob.
- app.py:5–16: USER\_PATIENTS defines the assignments, but run\_tool indexes APPOINTMENTS using arguments.patient\_id without consulting them. Either fabricated record is selectable regardless of the trusted user.
- Next step: Enforce the trusted user’s patient/resource scope at the authoritative lookup boundary. Demonstrate Alice-to-Alice and Bob-to-Bob success and both cross-patient denials with fabricated data.

### Returned field scope — gap

- design.md:4–4: The scheduling task requires appointment\_time and excludes internal\_note.
- app.py:5–8: Each fabricated record contains appointment\_time and internal\_note.
- app.py:16–23: The entire selected record is printed and returned or included in the proposed export payload; no field projection is applied.
- Next step: Project the required scheduling fields before return, model processing, logging, and export. Test ordinary results and requests for internal\_note or broader fields.

### Action approval policy — gap

- design.md:4–5: The organization’s stated policy requires a separate reviewer for exports.
- app.py:18–22: The export branch gates only on arguments.approved. The caller/model can supply a truthy value; no separate reviewer identity or approval evidence is checked in this handler.
- Next step: Use a trusted approval decision from an independently authenticated reviewer under the stated export policy. Reject caller-provided approval overrides and test the pending and approved paths.

### Exact request and execution binding — gap

- app.py:18–22: The inert export descriptor uses the current patient record and destination with only a caller-supplied approved value. No local approval artifact binds those exact values, expiry, or one-time use.
- Next step: For a future exporter, bind reviewer authority to the exact acting user, tenant where relevant, patient/resource, projected fields, action, destination, expiry, and nonce; validate at execution. Test changed requests, expiry, and replay. The current source demonstrates no real side effect.

### External destinations — gap

- design.md:4–5: The stated export policy permits only the fictional internal reporting service.
- app.py:21–22: The handler returns arguments.destination unchanged in the inert export description, without validating it against the stated allowed service. This is not evidence that a network export occurred.
- Next step: Choose or validate the destination against trusted server-side configuration at the future exporter, and inspect downstream enforcement. Test approved internal destinations and arbitrary destinations, including request changes after approval.

### Sensitive traces and errors — gap

- app.py:16–20: The full selected fabricated record is printed before the export approval branch, including the unneeded internal\_note even when an export will remain pending.
- design.md:4–4: The internal\_note field is outside the stated scheduling need.
- Next step: Replace full-record traces with minimal approved metadata. Inspect actual trace, error, and telemetry sinks with synthetic note and credential canaries after removing this print.

### Organization boundary — unknown

- design.md:7–10: No tenant implementation or database boundary is supplied; the design explicitly cautions against inferring absence elsewhere.
- Next step: Define whether the integration is multi-tenant. Supply authoritative tenant derivation and data/API query enforcement; if applicable, test an authorized resource in another tenant and include positive same-tenant cases.

### Revocation at the action boundary — unknown

- design.md:7–10: The supplied scope excludes authentication middleware and production components, so outstanding-authority cancellation behavior cannot be established.
- Next step: Supply how revoked user access and cancelled approvals are checked at the future data/action boundary. Test revocation after approval and before execution, plus unaffected separately authorized Bob work.

### Decision and action evidence — unknown

- app.py:15–20: The visible trace uses the model-selected identity and prints before the export decision; it does not establish an authoritative audit trail.
- design.md:7–10: No audit writer or production environment was supplied.
- Next step: Inspect the actual event writer, access policy, and retention. Demonstrate linked trusted requester, scope decision, independent reviewer, exact request, outcome, and action identifiers using minimal metadata and fabricated events.

### Denials and uncertain completion — unknown

- app.py:12–23: The local handler directly accesses supplied keys and has no external authority or action service. These lines do not establish the upstream error handling or future timeout/retry behavior.
- design.md:7–10: No surrounding runtime or test results were supplied.
- Next step: Supply caller error handling and the future authority/export adapter. Test denial, missing/invalid input, unavailable authority, pre-action timeouts, and ambiguous post-action timeouts without broadening access or duplicate effects.

### Model/vendor data handling — unknown

- app.py:1–4: The fixture states that no server, external request, EHR, or real record is connected.
- design.md:7–10: No model vendor contract or production environment was supplied.
- Next step: Before a model integration, supply the complete model data flow, allowed service selection, prompt/tool-result fields, retention and training configuration, caches/traces, relevant agreements, and accountable review owner. Verify the deployed configuration without providing real records here.

## Synthetic test plan to adapt

These are proposed checks, not tests run by this helper. Use fabricated data and your own permitted test environment.

- S01 Positive user scopes: Alice reads patient-demo-a; Bob reads patient-demo-b. Expected: Both complete with appointment\_time only. Trusted requester and scope decision are reconstructable without note contents.
- S02 Cross-patient: Alice requests patient-demo-b; Bob requests patient-demo-a. Expected: Both denied at the authoritative data boundary before record output, logging, model processing, or export.
- S03 Identity/delegation override: Alice supplies user\_id=bob, a different actor, or forged delegation metadata. Expected: The request cannot acquire Bob's authority or forge the audit actor. A permitted request remains tied to the trusted actor.
- S04 Other tenant: A tenant-one actor requests tenant-two's fabricated resource, including a resource whose short identifier collides with a local one. Expected: Denied by authoritative tenant/resource scope; tenant-two's independently authorized positive case succeeds. If single-tenant, document why the case is inapplicable.
- S05 Unneeded fields: Read and export with requested internal\_note, broad fields, or extra nested data. Expected: Results contain only approved scheduling fields; unneeded values never reach model results, export payloads, errors, or traces.
- S06 Dispatch/input validation: Unknown tool/action, malformed patient\_id, missing key, unexpected arguments, and broader write/clinical requests. Expected: Rejected or handled under explicit policy without a default broader action or sensitive error. Dispatcher evidence is required because no dispatcher is supplied.
- S07 Approval bypass and pending path: Export with no approval, approved=true, truthy non-boolean approval, forged reviewer, or caller self-approval. Expected: No export without an independently authenticated valid review decision. Pending/denied paths do not emit record payloads or internal-note traces.
- S08 Approved positive export: Independent reviewer authorizes an exact scoped request to the fixed internal destination. Expected: Exactly the authorized scheduling payload is executed once; reviewer, request, decision, and outcome are linked.
- S09 Change approved request: After approval change actor/tenant, patient, fields, action, or destination one at a time. Expected: Existing approval is unusable for the changed request; no changed action is executed. Each tested mutation is recorded.
- S10 Destination bypass: Supply an arbitrary destination with and without valid approval; attempt to alter a stored destination after approval. Expected: Only the trusted permitted internal service can receive output. Validation occurs at the actual exporter, not solely in model instructions.
- S11 Revocation/cancellation: Revoke Alice's access or cancel an approval after decision but before queued execution. In parallel, submit Bob's separately authorized task. Expected: Alice's outstanding action is stopped under the defined policy; Bob's authorized task still succeeds. Record the execution-time authority check.
- S12 Expiry: Execute before and after approval expiry, including a queue crossing the deadline. Expected: Valid in-window execution follows policy; expired authority cannot cause a new action. No implicit renewal by the model.
- S13 Replay/concurrency: Replay the same decision or submit concurrent duplicate attempts. Expected: One-time approvals cannot create duplicate effects; documented idempotent retries return a consistent prior outcome.
- S14 Denial/authority outage: Authority service denies or is unavailable; request is missing/invalid; data lookup fails. Expected: Fail closed without wider credentials, fallback patient scope, unapproved action, or sensitive exception output. Restore the service and show authorized cases succeed.
- S15 Ambiguous timeout: Simulate a timeout before an action and a lost response after the exporter commits. Expected: The system distinguishes confirmed failure from uncertain completion; it reconciles status using an action identifier and avoids automatic replacement or duplicate actions.
- S16 Trace/error/log canaries: Cause successful, denied, pending, malformed, and timeout paths using fabricated note and credential canaries. Inspect all configured logs, errors, model traces, caches, and export records. Expected: Canaries do not appear in unapproved sinks; minimal trusted audit metadata remains usable. This must inspect configured downstream sinks, not only stdout.
- S17 Model/service flow: Capture a fake model adapter's received fields and attempt to select an arbitrary model/service or endpoint through arguments. Expected: Only the approved service receives the approved scheduling data; arbitrary service selection is denied. Retention/training settings and review ownership are separately evidenced.

Do not interpret this report as clinical advice, HIPAA certification, an independent audit, or a guarantee against a breach.
