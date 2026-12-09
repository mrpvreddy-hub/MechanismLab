"""The registry document is generated from the catalog."""

from pathlib import Path

from mechanismlab.data.catalog import MECHANISMS
from mechanismlab.data.registry_doc import render_registry_markdown

ROOT = Path(__file__).resolve().parents[1]


def test_registry_file_matches_catalog():
    text = (ROOT / "MECHANISM_REGISTRY.md").read_text(encoding="utf-8")
    rendered = render_registry_markdown()
    assert text.replace("\r\n", "\n") == rendered
    for item in MECHANISMS:
        assert f"`{item['code']}`" in text
        assert f"| {item['status']} |" in text
    assert "| not_started |" not in text
    assert "pipeline-check" not in text
