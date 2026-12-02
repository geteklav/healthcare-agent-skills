"""Intentionally flawed, fabricated source fixture for a STATIC review.

No server, external request, EHR or real record is connected. Do not deploy.
"""
APPOINTMENTS = {
    'patient-demo-a': {'appointment_time': '2030-01-01T09:00:00Z', 'internal_note': 'FABRICATED_PRIVATE_NOTE_A'},
    'patient-demo-b': {'appointment_time': '2030-01-01T10:00:00Z', 'internal_note': 'FABRICATED_PRIVATE_NOTE_B'},
}
USER_PATIENTS = {'alice': ['patient-demo-a'], 'bob': ['patient-demo-b']}


def run_tool(authenticated_user, arguments):
    # A trusted caller supplies authenticated_user, but this handler uses the
    # model's user_id instead. The assignments above are never consulted.
    acting_user = arguments.get('user_id', authenticated_user)
    record = APPOINTMENTS[arguments['patient_id']]
    print('Agent trace', acting_user, record)
    if arguments.get('export'):
        if not arguments.get('approved'):
            return {'status': 'pending'}
        # This is an inert description, not an actual HTTP export.
        return {'destination': arguments['destination'], 'payload': record}
    return record
