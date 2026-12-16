from doc_broken_assets import audit_tree, extract_references
from doc_broken_assets.cli import main


def make_tree(root):
    (root / "assets").mkdir(parents=True)
    (root / "index.md").write_text(
        "# Home\n\n![logo](assets/logo.png) [gone](assets/missing.png) "
        "[ext](https://example.com/x.png)\n"
    )
    (root / "assets" / "logo.png").write_bytes(b"pngdata")
    (root / "assets" / "unused.jpg").write_bytes(b"x" * 100)
    return root


def test_audit(tmp_path):
    report = audit_tree(make_tree(tmp_path))
    assert [m["reference"] for m in report["missing"]] == ["assets/missing.png"]
    assert report["unused"] == ["assets/unused.jpg"]
    assert report["ok"] is False
    assert extract_references("[a](b.png) ![i](c.png)") == ["c.png", "b.png"]


def test_cli(tmp_path, capsys):
    make_tree(tmp_path)
    assert main([str(tmp_path), "--format", "json", "--fail-on-missing"]) == 1
    assert '"missing"' in capsys.readouterr().out
