"""CLI for doc-broken-assets."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import audit_tree


def build_parser():
    p = argparse.ArgumentParser(
        prog="doc-broken-assets", description="Audit docs for missing/unused/oversized assets."
    )
    p.add_argument("root", nargs="?", default=".", type=Path)
    p.add_argument("--max-asset-mb", type=float, default=10)
    p.add_argument("--format", choices=["text", "json"], default="text")
    p.add_argument("--fail-on-missing", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        report = audit_tree(args.root, max_asset_mb=args.max_asset_mb)
        if args.format == "json":
            print(json.dumps(report, indent=2))
        else:
            for entry in report["missing"]:
                print(f"missing: {entry['from']} -> {entry['reference']}")
            for path in report["unused"]:
                print(f"unused: {path}")
            for entry in report["oversized"]:
                print(f"oversized: {entry['path']} ({entry['size_mb']} MB)")
            print(f"references={report['references']} assets={report['assets']}")
        return 1 if args.fail_on_missing and report["missing"] else 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
