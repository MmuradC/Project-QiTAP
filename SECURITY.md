# Security

QiTAP is intended to run locally. The API does not provide authentication.

## Defaults

- The backend listens on `127.0.0.1:8000` by default. `QITAP_HOST` and
  `QITAP_PORT` can change this, but binding to a shared interface exposes the
  analysis and export endpoints to other machines on the network.
- CORS allows localhost origins only. Do not add untrusted origins.
- The API accepts numerical parameters, but it is not designed as a public
  multi-tenant service.
- Upload no confidential data to a public deployment; the repository does not
  implement user accounts, rate limiting or audit logging.

## Reporting

Report security issues privately through GitHub vulnerability reporting:
<https://github.com/MmuradC/Project-QiTAP/security/advisories/new>.
