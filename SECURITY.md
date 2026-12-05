# Security

## Reporting a vulnerability

Please report security issues privately through GitHub's private vulnerability reporting: open the repository's **Security** tab
and choose **Report a vulnerability**
([direct link](https://github.com/themojtabajaveed/docsdue-mcp/security/advisories/new)). Do not open a public issue for a
security problem.

Useful reports include, for example: a tool that writes to disk, opens a network connection or changes state; a way to make a tool
read a file outside the bundled synthetic data; a forged untrusted-document marker that survives `read_document`; or an output that
leaks the answer-key labels.

## Scope

Only the latest commit on `main` is supported. This is a local, read-only demonstration server over synthetic data; there is no
hosted service. Issues in the vendored DocsDue code (`vendor/docsdue/`) are welcome here too, since it is pinned and never edited
in place.
