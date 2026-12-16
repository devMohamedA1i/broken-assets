# doc-broken-assets

Audits Markdown/HTML trees for missing local images/links, unused asset files, and oversized media. Written in Python for document parsing, diffing, and publishing, it runs locally and its test suite is fully testable offline.

## Problem

Docs link rots silently: renamed images 404 and orphaned assets bloat repos. This audit resolves every local reference and inventories what is actually used.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Audit a docs tree:

```bash
doc-broken-assets docs/ --fail-on-missing
```

3. Size budget at 2 MB:

```bash
doc-broken-assets docs/ --max-asset-mb 2 --format json
```

## Architecture

References come from Markdown images/links and HTML src/href; external and anchor-only refs are skipped. Local targets resolve relative to their document (URL-unquoted), assets inventory by suffix with sizes, and oversized files flag against the budget.

## Usage

```python
from doc_broken_assets import audit_tree

report = audit_tree("docs/")
print(report["missing"])
```

CLI flags: positional `root`, `--max-asset-mb`, `--format {text,json}`, and `--fail-on-missing`.

## License

Apache-2.0. See [LICENSE](LICENSE).
