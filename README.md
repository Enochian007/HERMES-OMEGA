# HERMES OMEGA
**v1.0.0-alpha.1 | experimental release candidate**
Local-first advisory multi-agent AI framework with fourteen specialist roles and optional model providers. No third-party Python packages required for the core.
## Quick start
Python 3.11–3.13. Run `python control.py health` from the extracted repository. See [installation](docs/INSTALL.md) and [mock workflow example](docs/USAGE.md).
## Documentation
- [Specialist catalogue](docs/AGENTS.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Integration catalogue](integrations/CATALOG.md)
- [Security](SECURITY.md)
- [Release review](PUBLIC-RELEASE-REVIEW.md)
## Tests
```sh
python -m unittest discover -s tests -v
python -m unittest discover -s . -v
```
Prior validation: 33 tests passed, Linux startup and JavaScript syntax passed. Live inference and Windows not verified.
## Status and licence
Experimental advisory software, not a production security boundary. All external integrations disabled. Original agent definitions reconstructed from conversation. MIT approved by founder; independent rights clearance and publication remain pending.
