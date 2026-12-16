# Phase 3 dependency review

The [uv lock](../../uv.lock) records versions, source indexes, conditional edges and artifact SHA-256 hashes. Verified with uv tree --locked, uv pip check, installed distribution metadata and the corresponding licence files in the Windows development environment. Rebuilt the wheel and installed the hash-checked runtime export into a separate environment. No third-party package is copied into the project wheel. The application licence remains undecided.

| Path | Exact distribution | Upstream terms observed |
|---|---|---|
| Direct runtime | jsonschema 4.26.0 | MIT |
| Validator dependencies | attrs 26.1.0, jsonschema-specifications 2025.9.1, referencing 0.37.0, rpds-py 2026.9.1 | MIT each |
| Referencing on Python <3.13 and mypy | typing-extensions 4.16.0 | PSF-2.0 |
| Build backend and dev | setuptools 84.2.1 | MIT |
| Formatting and lint | ruff 0.17.7 | MIT |
| Type analysis | mypy 2.4.1 | MIT with Apache-2.0 typeshed notice |
| mypy dependency tree | ast-serialize 0.13.1, librt 0.17.0, mypy-extensions 1.2.0 | MIT each |
| mypy dependency | [pathspec 1.1.1](https://pypi.org/project/pathspec/1.1.1/) | installed LICENSE is MPL-2.0. Keep as development tool. Review [file-level duties](https://www.mozilla.org/en-US/MPL/2.0/FAQ/) before redistribution |
| Bootstrap outside project lock | [uv 0.11.6](https://pypi.org/project/uv/0.11.6/) | MIT OR Apache-2.0 |
| CI only | [checkout d23441a](https://github.com/actions/checkout/blob/d23441a48e516b6c34aea4fa41551a30e30af803/LICENSE), [setup-python ece7cb0](https://github.com/actions/setup-python/blob/ece7cb06caefa5fff74198d8649806c4678c61a1/LICENSE) | MIT at both workflow commit pins |

The runtime tree is jsonschema → attrs, jsonschema-specifications, referencing and rpds-py. Specifications uses referencing which uses attrs, rpds-py and the conditional typing package. mypy brings the listed analysis tools and typing-extensions. No paid API, audio library or decoder is required. Python, SQLite and the optional Phase 2 FFmpeg experiment retain the [previous review](THIRD_PARTY_DEPENDENCIES.md).

Keep copyright, permission and disclaimer files with redistributed components. Check patent and notice obligations before choosing Apache-2.0. MIT is a permissive alternative and GPLv3 a reciprocal option. See [licence decision](LICENSING.md). This verifies the resolved Python package graph, not every vendored native source inside build tools, CI images or third-party wheels. Those need a binary-specific audit before bundling.
