"""Tests for the cocapn-colora package.

cocapn-colora is currently a thin distribution shell around the colour
engine.  These tests pin the contract that the package actually offers:
it must be importable under its distribution name, and the version exposed
at runtime must match the version declared in pyproject.toml.  Version
drift between the two is a real packaging bug that silently ships stale
metadata to `pip install cocapn-colora` users.
"""

import re
from pathlib import Path

import cocapn_colora

REPO_ROOT = Path(__file__).resolve().parent.parent
PYPROJECT = REPO_ROOT / "pyproject.toml"


def _project_metadata():
    """Parse the [project] table out of pyproject.toml.

    A tiny hand-rolled parser is used on purpose: the CI matrix starts at
    Python 3.10, which has no tomllib in the standard library.
    """
    text = PYPROJECT.read_text(encoding="utf-8")
    section = re.search(r"^\[project\]\s*$(.*?)(?=^\[|\Z)", text, re.M | re.S)
    assert section, "no [project] table in pyproject.toml"
    body = section.group(1)
    fields = {}
    for key in ("name", "version", "description"):
        match = re.search(r"^%s\s*=\s*[\"'](.*?)[\"']\s*$" % key, body, re.M)
        assert match, "missing %r in [project]" % key
        fields[key] = match.group(1)
    return fields


def test_package_is_importable_under_its_distribution_name():
    assert cocapn_colora.__name__ == "cocapn_colora"
    assert hasattr(cocapn_colora, "__version__")


def test_version_is_a_non_empty_string():
    version = cocapn_colora.__version__
    assert isinstance(version, str)
    assert version
    assert re.fullmatch(r"\d+\.\d+\.\d+", version), version


def test_runtime_version_matches_pyproject_version():
    """The version in __init__.py must not drift from the packaging metadata."""
    declared = _project_metadata()["version"]
    assert cocapn_colora.__version__ == declared


def test_distribution_name_matches_the_import_name():
    """pip install cocapn-colora must provide the cocapn_colora module."""
    declared = _project_metadata()["name"]
    assert declared == "cocapn-colora"
    assert declared.replace("-", "_") == cocapn_colora.__name__


def test_every_public_name_is_importable():
    """Everything listed in __all__ must actually resolve."""
    for name in getattr(cocapn_colora, "__all__", []):
        assert hasattr(cocapn_colora, name), name
