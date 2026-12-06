"""Sanity checks for the plugin skill file."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SKILL = ROOT / "plugins" / "stockdex" / "skills" / "stockdex"


def test_skill_frontmatter():
    text = (SKILL / "SKILL.md").read_text()
    assert text.startswith("---\nname: stockdex\ndescription: ")
    assert "disable-model-invocation" not in text
