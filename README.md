# Healthcare Agent Review Skill

A free, open-source skill for reviewing **what a healthcare AI agent can access or do, on whose behalf, and what evidence supports the limits**.

Point it at one agent repository or workflow design. Get an evidence-backed review, missing-evidence questions and a synthetic test plan. It works without an Eklav account, EHR credentials, a paid API, or a runtime integration. The Python helper uses only the standard library.

It is useful before a startup connects an agent to patient data, exposes an MCP tool, or prepares for a technical review with a healthcare customer. It reviews the supplied evidence; it does not certify HIPAA compliance, replace an independent security audit, or enforce permissions at runtime.

[Read an example review](examples/static-review-report.md): a fresh agent found source-supported gaps, kept missing evidence unknown, and wrote 17 proposed tests for the fictional sample. No application, EHR, or model API was run during that review.

## Install in Claude Code

```text
/plugin marketplace add geteklav/healthcare-agent-skills
/plugin install healthcare-agent-review@geteklav
```

Then ask:

> Review this scheduling-agent repository with healthcare-agent-review. Explain patient access boundaries, approval policy, and missing evidence. Use fabricated examples; do not connect an EHR or modify the application.

## Use with Codex or another coding agent

Clone this repository and point the agent at `skills/healthcare-agent-review/SKILL.md`. For Codex, copy that skill directory into your personal skills directory, normally `~/.codex/skills/healthcare-agent-review`, then invoke `$healthcare-agent-review`.

```sh
git clone https://github.com/geteklav/healthcare-agent-skills.git
```

The skill instructions work without Python; Python 3.10+ is needed only for the optional structured-report helper.

## Try the report helper without a model

From the checkout:

```sh
python3 -I skills/healthcare-agent-review/scripts/review.py \
  examples/review.json --out-dir review-output
```

Open `review-output/report.md`. The input is an illustrative static review of a deliberately flawed, entirely fictional scheduling handler in `examples/synthetic-agent/`. It is not an audit of your application.

The helper validates the supplied review and renders Markdown/JSON. **It does not scan source, run tests, verify evidence or call any API.** The reviewing agent or human performs that work. Missing controls become unknown, not passed. Existing output artifacts are preserved; choose a new directory for another run. Exit 0 means generation succeeded, not that security passed.

## What it reviews

| Boundary | Questions |
|---|---|
| User, tenant and patient | Is trusted identity carried to an authoritative data boundary? Can one user's agent access another user's patients? |
| Fields and destinations | Does the workflow retrieve only needed data, and where can it send it? |
| Actions and approval | Which actions need review under the organization's policy? Can the agent bypass that policy or change an approved request? |
| Revocation and completion | What happens after authority changes, a request is replayed, or a response is lost? |
| Evidence and handling | What enters audit records, model context, logs, traces and external vendors? |

Evidence states are `gap`, `unknown`, `documented`, `tested`, and `not_applicable`. There is no numeric security score or automated compliance pass.

## Epic and MCP

Epic already provides an **open.epic documentation MCP server**, which searches specifications and playbooks rather than granting patient-record access. Epic separately announced external MCP resource connections for Agent Factory in 2027. This skill includes an Epic/FHIR review reference and keeps those surfaces distinct. It does not claim Epic certification or an implemented Epic connection. [Official developer site](https://open.epic.com/), [official 2026 announcements](https://www.oec.epic.com/).

Start with an independent review skill. A future connector should be built against the customer's authorized integration and actual supported API, with evidence of the runtime boundaries. A documentation connector or skill cannot supply that authorization.

## Verify and contribute

```sh
python3 -I -m unittest discover -s tests -v
```

Contributions should improve concrete review decisions, synthetic examples or evidence handling. Keep real patient data, credentials and private customer source out of issues and fixtures. See [SECURITY.md](SECURITY.md).

Maintained by [Eklav](https://geteklav.com). This public skill is independent of Eklav's private SDK/backend projects and copies none of their source. MIT licensed. No affiliation with Epic is implied.
