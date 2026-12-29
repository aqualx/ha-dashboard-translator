"""Tests validating JSON metadata, translation files, and panel.js i18n keys."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COMP = ROOT / "custom_components" / "dashboard_translator"


def _flatten_keys(obj: dict, prefix: str = "") -> set[str]:
    keys: set[str] = set()
    for k, v in obj.items():
        full = f"{prefix}.{k}" if prefix else k
        if isinstance(v, dict):
            keys |= _flatten_keys(v, full)
        else:
            keys.add(full)
    return keys


def test_metadata_json_valid() -> None:
    manifest = json.loads((COMP / "manifest.json").read_text(encoding="utf-8"))
    hacs = json.loads((ROOT / "hacs.json").read_text(encoding="utf-8"))

    assert manifest["domain"] == "dashboard_translator"
    assert manifest["config_flow"] is True
    assert manifest["version"]
    assert hacs["name"]


def test_strings_and_en_translations_match() -> None:
    strings = json.loads((COMP / "strings.json").read_text(encoding="utf-8"))
    en = json.loads((COMP / "translations" / "en.json").read_text(encoding="utf-8"))
    assert _flatten_keys(strings) == _flatten_keys(en)


def test_panel_i18n_keys_exist_in_en_locale() -> None:
    panel_js = (COMP / "frontend" / "panel.js").read_text(encoding="utf-8")
    en_locale = json.loads((COMP / "frontend" / "locales" / "en.json").read_text(encoding="utf-8"))

    referenced: set[str] = set()
    referenced.update(re.findall(r'data-i18n(?:-(?:placeholder|aria))?="([a-z0-9_]+)"', panel_js))
    referenced.update(re.findall(r'this\._t\(\s*"([a-z0-9_]+)"', panel_js))

    missing = referenced - set(en_locale.keys())
    assert not missing, f"Missing i18n keys in frontend/locales/en.json: {sorted(missing)}"
