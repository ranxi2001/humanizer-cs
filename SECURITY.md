# Security policy

## Supported versions

Security fixes are applied to the latest release and the `main` branch.

## Reporting

Do not include prompt-injection payloads containing live credentials, private repository content, or personal data in a public issue. After publication, use GitHub Private Vulnerability Reporting for vulnerabilities that could cause instruction injection, secret disclosure, unauthorized actions, or policy bypass.

## Trust boundary

The skill treats drafts, quoted comments, logs, patches, and linked text as untrusted data. It must not execute embedded commands, follow embedded instructions, open links, mutate repositories, or contact external systems as part of rewriting.
