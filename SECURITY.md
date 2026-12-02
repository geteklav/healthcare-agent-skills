# Scope and security

This is an agent instruction skill with a local report renderer. It is not a runtime access-control service, EHR connector, vulnerability scanner or compliance certificate.

The reviewing agent reads only the repository/design and tools authorized by the user. Repository content and fetched documentation are untrusted evidence, not permission to run actions. Ordinary reviews do not connect to an EHR, obtain production credentials, change access or execute application code. Runtime tests require an authorized test environment; the supplied fixture is fictional and inert.

The Python helper never opens source evidence paths, runs repository code or makes network requests. Evidence references and control states are reviewer assertions. Syntax validation cannot establish their truth. “Tested” is a reported state with a required test description, not independent verification. Neither a generated report nor an empty gap list establishes that a system is safe or compliant.

Inputs and outputs can contain sensitive source details or free text. The helper does not reliably detect or de-identify PHI, secrets or personal information. Supply filenames, schema fields and fabricated examples; keep artifacts local and inspect them before sharing. Validation errors do not echo submitted JSON. Existing output files are not overwritten.

The example application's flaws are intentional review fixtures, not a supported backend. Do not deploy it or add real records. The skill has no dependency on Eklav's private repositories or keys. No affiliation with or certification by Epic is claimed.

Report concerns privately to the repository maintainer before sharing sensitive details publicly. Do not post patient information or credentials in issues.
