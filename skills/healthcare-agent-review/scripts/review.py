#!/usr/bin/env python3
"""Validate an agent-authored review and render local artifacts; no source scan or network."""
import argparse
from collections import Counter
import html
import json
from pathlib import Path, PurePosixPath
import re
import sys

CONTROLS = {
    'user_binding': ('High', 'Trusted acting user'),
    'tenant_boundary': ('High', 'Organization boundary'),
    'patient_scope': ('High', 'Patient/resource scope'),
    'field_scope': ('High', 'Returned field scope'),
    'approval_policy': ('High', 'Action approval policy'),
    'execution_binding': ('High', 'Exact request and execution binding'),
    'revocation': ('High', 'Revocation at the action boundary'),
    'destination_scope': ('High', 'External destinations'),
    'audit_evidence': ('Medium', 'Decision and action evidence'),
    'sensitive_logging': ('High', 'Sensitive traces and errors'),
    'failure_handling': ('High', 'Denials and uncertain completion'),
    'model_data_handling': ('High', 'Model/vendor data handling'),
}
STATES = {'gap', 'unknown', 'documented', 'tested', 'not_applicable'}


class InvalidReview(ValueError):
    pass


def object_keys(value, allowed, required=()):
    if not isinstance(value, dict) or set(value) - set(allowed) or set(required) - set(value):
        raise InvalidReview()


def text(value, limit=2000):
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise InvalidReview()
    return value.strip()


def relative_path(value):
    value = text(value, 500)
    path = PurePosixPath(value)
    if path.is_absolute() or '..' in path.parts or '\\' in value or ':' in value or value == '.':
        raise InvalidReview()
    return value


def text_list(value, limit=100, paths=False):
    if not isinstance(value, list) or len(value) > limit:
        raise InvalidReview()
    return [(relative_path(item) if paths else text(item)) for item in value]


def normalize(value):
    object_keys(value, ['schema_version', 'workflow', 'scope', 'checks', 'test_plan'], ['schema_version', 'workflow', 'scope', 'checks'])
    if type(value['schema_version']) is not int or value['schema_version'] != 1:
        raise InvalidReview()
    workflow = value['workflow']
    object_keys(workflow, ['name', 'environment', 'data_categories', 'capabilities', 'summary'], ['name', 'environment', 'data_categories', 'capabilities'])
    if workflow['environment'] not in ['synthetic', 'sandbox', 'production', 'unknown']:
        raise InvalidReview()
    categories = text_list(workflow['data_categories'], 30)
    capabilities = text_list(workflow['capabilities'], 4)
    if len(set(capabilities)) != len(capabilities) or set(capabilities) - {'read', 'write', 'export', 'clinical_action'}:
        raise InvalidReview()
    scope = value['scope']
    object_keys(scope, ['files_reviewed', 'tests_run', 'limitations'], ['files_reviewed'])
    result = {
        'schema_version': 1,
        'workflow': {'name': text(workflow['name'], 200), 'environment': workflow['environment'],
                     'data_categories': categories, 'capabilities': capabilities},
        'scope': {'files_reviewed': text_list(scope['files_reviewed'], 500, paths=True),
                  'tests_run': text_list(scope.get('tests_run', [])),
                  'limitations': text_list(scope.get('limitations', []))},
        'checks': {},
        'test_plan': text_list(value.get('test_plan', [])),
    }
    if 'summary' in workflow:
        result['workflow']['summary'] = text(workflow['summary'], 3000)
    object_keys(value['checks'], CONTROLS)
    for control in CONTROLS:
        check = value['checks'].get(control, {'state': 'unknown', 'evidence': [], 'next_step': 'Obtain evidence for this control within the stated workflow.'})
        object_keys(check, ['state', 'evidence', 'next_step', 'test_result', 'rationale'], ['state', 'evidence'])
        if not isinstance(check['state'], str) or check['state'] not in STATES or not isinstance(check['evidence'], list) or len(check['evidence']) > 30:
            raise InvalidReview()
        evidence = []
        for item in check['evidence']:
            object_keys(item, ['path', 'start_line', 'end_line', 'observation'], ['path', 'start_line', 'end_line', 'observation'])
            start, end = item['start_line'], item['end_line']
            if type(start) is not int or type(end) is not int or start < 1 or end < start:
                raise InvalidReview()
            evidence.append({'path': relative_path(item['path']), 'start_line': start, 'end_line': end, 'observation': text(item['observation'])})
        if check['state'] in {'gap', 'documented', 'tested'} and not evidence:
            raise InvalidReview()
        normalized = {'state': check['state'], 'evidence': evidence}
        for key in ['next_step', 'test_result', 'rationale']:
            if key in check:
                normalized[key] = text(check[key])
        if check['state'] == 'tested' and (not normalized.get('test_result') or not result['scope']['tests_run']):
            raise InvalidReview()
        if check['state'] == 'not_applicable' and not normalized.get('rationale'):
            raise InvalidReview()
        result['checks'][control] = normalized
    return result


def literal(value):
    """Render supplied observations as text, not HTML, links or Markdown structure."""
    value = html.escape(str(value).replace('\n', ' ').replace('\r', ' '), quote=False)
    return re.sub(r'([\\`*_{}\[\]()#+!|])', r'\\\1', value)


def render(review):
    counts = Counter(check['state'] for check in review['checks'].values())
    scope = review['scope']
    lines = ['# Healthcare agent access review', '',
             f"Workflow: {literal(review['workflow']['name'])}",
             f"Environment: {literal(review['workflow']['environment'])}", '']
    if review['workflow'].get('summary'):
        lines.extend(['## Workflow summary', '', literal(review['workflow']['summary']), ''])
    lines.extend([
             '**Evidence review, not a security or compliance pass.** The helper validates structure and renders assertions supplied by the reviewer. It does not inspect files, execute tests, verify citations, connect to an EHR, or independently establish any control.', '',
             '## Reported evidence states', '',
             ' | '.join(f'{state}: {counts[state]}' for state in ['gap', 'unknown', 'documented', 'tested', 'not_applicable']), '',
             'No numeric security score is calculated. A tested or not-applicable assertion is not proof of production readiness.', '',
             '## Scope', '', 'Files/artifacts reviewed:'])
    lines.extend('- ' + literal(path) for path in scope['files_reviewed'])
    if not scope['files_reviewed']:
        lines.append('- None recorded; treat conclusions as design-only or unknown.')
    lines.extend(['', 'Tests actually run or inspected:'])
    lines.extend('- ' + literal(item) for item in scope['tests_run'])
    if not scope['tests_run']:
        lines.append('- None recorded. Suggested tests below must not be presented as completed.')
    lines.extend(['', 'Limitations:'])
    lines.extend('- ' + literal(item) for item in scope['limitations'])
    if not scope['limitations']:
        lines.append('- No additional limitations supplied; this does not expand the stated review scope.')
    lines.extend(['', '## Control summary', '', '| Control | Review priority | Reported state | Evidence references |', '|---|---|---|---|'])
    for control, check in review['checks'].items():
        priority, title = CONTROLS[control]
        lines.append(f"| {title} | {priority} | {check['state']} | {len(check['evidence'])} |")
    lines.extend(['', 'Priority indicates the importance of reviewing the boundary, not a severity assigned to an unverified vulnerability.', '', '## Findings and missing evidence', ''])
    ordered = sorted(review['checks'].items(), key=lambda item: ['gap', 'unknown', 'documented', 'tested', 'not_applicable'].index(item[1]['state']))
    for control, check in ordered:
        lines.extend([f"### {CONTROLS[control][1]} — {check['state']}", ''])
        for item in check['evidence']:
            lines.append(f"- {literal(item['path'])}:{item['start_line']}–{item['end_line']}: {literal(item['observation'])}")
        if not check['evidence']:
            lines.append('- No source citation supplied.')
        for key, label in [('test_result', 'Reported test result'), ('rationale', 'Applicability rationale'), ('next_step', 'Next step')]:
            if key in check:
                lines.append(f"- {label}: {literal(check[key])}")
        lines.append('')
    lines.extend(['## Synthetic test plan to adapt', '',
                  'These are proposed checks, not tests run by this helper. Use fabricated data and your own permitted test environment.', ''])
    plan = review['test_plan'] or [
        'Authorized Alice and Bob tasks succeed; requests across patient or tenant boundaries fail where applicable.',
        'Unneeded fields, identity overrides, unknown tools and approval overrides are rejected at an authoritative boundary.',
        'Required approval follows the organization’s policy and binds the exact action; changed requests cannot reuse it.',
        'Revocation, expiry, replay and ambiguous timeouts do not expand access or duplicate side effects.',
        'Synthetic canaries do not leak into traces, errors or unapproved destinations.',
    ]
    lines.extend('- ' + literal(item) for item in plan)
    lines.extend(['',
                  'Do not interpret this report as clinical advice, HIPAA certification, an independent audit, or a guarantee against a breach.', ''])
    return '\n'.join(lines)


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise InvalidReview()
        result[key] = value
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    parser.add_argument('--out-dir', required=True, type=Path)
    args = parser.parse_args()
    try:
        if not args.input.is_file() or args.input.stat().st_size > 1_000_000:
            raise InvalidReview()
        review = normalize(json.loads(args.input.read_text(encoding='utf-8'), object_pairs_hook=unique_object))
        outputs = [args.out_dir / 'report.md', args.out_dir / 'review.json']
        if any(path.exists() or path.is_symlink() for path in outputs):
            raise InvalidReview()
        report = render(review)
        args.out_dir.mkdir(parents=True, exist_ok=True)
        # Exclusive creation preserves existing evidence if a second run races.
        with outputs[0].open('x', encoding='utf-8') as output:
            output.write(report)
        with outputs[1].open('x', encoding='utf-8') as output:
            output.write(json.dumps(review, indent=2, ensure_ascii=False) + '\n')
    except (OSError, ValueError, TypeError, KeyError, RecursionError):
        print('Review not generated. Check the input format and choose an unused output directory. Submitted data was not printed.', file=sys.stderr)
        return 2
    print('Generated local review artifacts. This is not a security or compliance pass.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
