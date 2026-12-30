"""Tests for dashboard extraction, translation, bulk parsing, and AI Task integration."""

from __future__ import annotations

import copy
import importlib.util
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest

# Load translator.py directly so tests do not require full Home Assistant package installed
_TRANSLATOR_PATH = (
    Path(__file__).resolve().parents[1]
    / "custom_components"
    / "dashboard_translator"
    / "translator.py"
)
_SPEC = importlib.util.spec_from_file_location("translator", _TRANSLATOR_PATH)
assert _SPEC and _SPEC.loader
translator = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(translator)


SAMPLE_DASHBOARD = {
    "views": [
        {
            "title": "Home",
            "path": "default_view",
            "icon": "mdi:home",
            "type": "sections",
            "badges": [
                {"type": "entity", "entity": "input_select.mode", "name": "Mode"},
            ],
            "sections": [
                {
                    "type": "grid",
                    "cards": [
                        {"type": "heading", "heading": "Quick Links", "icon": "mdi:link"},
                        {
                            "type": "button",
                            "name": "Lights",
                            "tap_action": {
                                "action": "navigate",
                                "navigation_path": "/lovelace/lights",
                            },
                        },
                        {
                            "type": "tile",
                            "entity": "climate.kitchen",
                            "visibility": [
                                {
                                    "condition": "state",
                                    "entity": "binary_sensor.hidden_check",
                                    "state_not": "unavailable",
                                }
                            ],
                        },
                        {
                            "type": "entity-filter",
                            "entities": [
                                "light.kitchen_main",
                                {"entity": "light.hallway", "name": "Hallway"},
                            ],
                            "state_filter": ["on"],
                            "card": {"type": "entities", "title": "Currently On"},
                        },
                        {
                            "type": "custom:tabbed-card",
                            "tabs": [
                                {
                                    "attributes": {"label": "Floor Heating"},
                                    "card": {"type": "entities", "entities": []},
                                }
                            ],
                        },
                    ],
                }
            ],
        }
    ]
}


def test_is_translatable_text() -> None:
    assert translator._is_translatable_text("Kitchen") is True
    assert translator._is_translatable_text("L1") is True
    assert translator._is_translatable_text("VOC") is True
    assert translator._is_translatable_text("") is False
    assert translator._is_translatable_text("   ") is False
    assert translator._is_translatable_text("mdi:home") is False
    assert translator._is_translatable_text("/lovelace/lights") is False
    assert translator._is_translatable_text("https://example.com") is False
    assert translator._is_translatable_text("24.5°") is False
    assert translator._is_translatable_text(123) is False


def test_extract_translatable_items() -> None:
    states = {
        "climate.kitchen": {"entity_id": "climate.kitchen", "friendly_name": "Kitchen Thermostat"},
        "light.kitchen_main": {"entity_id": "light.kitchen_main", "friendly_name": "Kitchen Main"},
    }
    res = translator.extract_translatable_items(
        SAMPLE_DASHBOARD,
        translations={"Home": "Inicio", "Lights": "Luces"},
        entity_names={"climate.kitchen": "Cocina"},
        states_map=states,
    )

    strings_by_src = {item["source"]: item for item in res["strings"]}
    assert set(strings_by_src.keys()) == {
        "Home",
        "Mode",
        "Quick Links",
        "Lights",
        "Hallway",
        "Currently On",
        "Floor Heating",
    }
    assert strings_by_src["Home"]["translated"] is True
    assert strings_by_src["Quick Links"]["translated"] is False

    entities_by_id = {item["entity_id"]: item for item in res["entities"]}
    # visibility entity must NOT be extracted; explicitly named light.hallway must NOT be in unnamed entities
    assert set(entities_by_id.keys()) == {"climate.kitchen", "light.kitchen_main"}
    assert entities_by_id["climate.kitchen"]["friendly_name"] == "Kitchen Thermostat"
    assert entities_by_id["climate.kitchen"]["translated"] is True
    assert entities_by_id["light.kitchen_main"]["translated"] is False

    assert res["stats"]["strings_total"] == 7
    assert res["stats"]["strings_translated"] == 2
    assert res["stats"]["strings_missing"] == 5
    assert res["stats"]["entities_total"] == 2
    assert res["stats"]["entities_translated"] == 1
    assert res["stats"]["entities_missing"] == 1


def test_translate_dashboard_rewrites_strings_entities_and_paths() -> None:
    original_snapshot = copy.deepcopy(SAMPLE_DASHBOARD)
    translated, report = translator.translate_dashboard(
        SAMPLE_DASHBOARD,
        target_url_path="lovelace-es",
        translations={
            "Home": "Inicio",
            "Mode": "Modo",
            "Quick Links": "Accesos rápidos",
            "Lights": "Luces",
            "Currently On": "Encendido ahora",
            "Floor Heating": "Suelo radiante",
        },
        entity_names={
            "climate.kitchen": "Cocina",
            "light.kitchen_main": "Cocina (principal)",
        },
        source_url_path=None,
    )

    # Source config must not be mutated
    assert SAMPLE_DASHBOARD == original_snapshot

    view = translated["views"][0]
    assert view["title"] == "Inicio"
    assert view["badges"][0]["name"] == "Modo"

    cards = view["sections"][0]["cards"]
    assert cards[0]["heading"] == "Accesos rápidos"
    assert cards[1]["name"] == "Luces"
    assert cards[1]["tap_action"]["navigation_path"] == "/lovelace-es/lights"

    # Unnamed tile gets localized name, visibility untouched
    assert cards[2]["name"] == "Cocina"
    assert cards[2]["visibility"][0]["entity"] == "binary_sensor.hidden_check"
    assert "name" not in cards[2]["visibility"][0]

    # Bare entity string in entity-filter becomes dict with name
    assert cards[3]["entities"][0] == {"entity": "light.kitchen_main", "name": "Cocina (principal)"}
    assert cards[3]["card"]["title"] == "Encendido ahora"

    # Tab label translated
    assert cards[4]["tabs"][0]["attributes"]["label"] == "Suelo radiante"

    # Managed metadata marker stamped on generated layout
    assert translated[translator.MANAGED_META_KEY] == {
        "managed": True,
        "source": "lovelace",
        "target": "lovelace-es",
    }

    assert report["translated_hits"] == 6
    assert report["entity_hits"] == 2
    assert report["nav_rewrites"] == 1
    assert report["untranslated"] == ["Hallway"]
    assert report["untranslated_count"] == 1
    assert report["untranslated_entities"] == []
    assert report["untranslated_entities_count"] == 0
    assert report["total_missing_count"] == 1


def test_translate_dashboard_auto_name_fallback_and_missing_entities() -> None:
    cfg = {
        "views": [
            {
                "title": "Climate",
                "path": "climate",
                "sections": [
                    {
                        "type": "grid",
                        "cards": [
                            {"type": "tile", "entity": "climate.bedroom_1_thermostat"},
                            {"type": "tile", "entity": "climate.kitchen_thermostat"},
                            {"type": "tile", "entity": "climate.laundry_thermostat"},
                        ],
                    }
                ],
            }
        ]
    }
    states = {
        "climate.bedroom_1_thermostat": {"friendly_name": "Bedroom 1 Thermostat"},
        "climate.kitchen_thermostat": {"friendly_name": "Kitchen Thermostat"},
        "climate.laundry_thermostat": {"friendly_name": "Laundry Thermostat"},
    }
    translated, report = translator.translate_dashboard(
        cfg,
        target_url_path="lovelace-de",
        translations={
            "Climate": "Klima",
            "Bedroom 1 Thermostat": "Schlafzimmer 1 Thermostat",
            "Kitchen Thermostat": "Küche Thermostat (Fallback)",
        },
        entity_names={
            "climate.kitchen_thermostat": "Küche",
        },
        states_map=states,
    )

    cards = translated["views"][0]["sections"][0]["cards"]
    # Inherited from translations via HA friendly_name
    assert cards[0]["name"] == "Schlafzimmer 1 Thermostat"
    # Explicit entity_names override wins over friendly_name fallback
    assert cards[1]["name"] == "Küche"
    # Untranslated entity has no name injected and is reported
    assert "name" not in cards[2]

    assert report["entity_hits"] == 2
    assert report["untranslated_entities"] == ["climate.laundry_thermostat"]
    assert report["untranslated_entities_count"] == 1
    assert report["total_missing_count"] == 1


def test_extract_translatable_items_fallback_translation() -> None:
    cfg = {
        "views": [
            {
                "title": "Climate",
                "path": "climate",
                "sections": [
                    {
                        "type": "grid",
                        "cards": [
                            {"type": "tile", "entity": "climate.bedroom_1_thermostat"},
                            {"type": "tile", "entity": "climate.guest_room_thermostat"},
                        ],
                    }
                ],
            }
        ]
    }
    res = translator.extract_translatable_items(
        cfg,
        translations={"Bedroom 1 Thermostat": "Termostato Dormitorio 1"},
        entity_names={},
        states_map={
            "climate.bedroom_1_thermostat": {"friendly_name": "Bedroom 1 Thermostat"},
        },
    )
    by_id = {e["entity_id"]: e for e in res["entities"]}
    assert by_id["climate.bedroom_1_thermostat"]["fallback_translation"] == "Termostato Dormitorio 1"
    assert by_id["climate.bedroom_1_thermostat"]["translated"] is True
    assert by_id["climate.guest_room_thermostat"]["friendly_name"] == ""
    assert by_id["climate.guest_room_thermostat"]["translated"] is False
    assert res["stats"]["entities_translated"] == 1
    assert res["stats"]["entities_missing"] == 1


def test_schema_safety_skips_templates_conditions_actions_and_custom_internals() -> None:
    cfg = {
        "views": [
            {
                "title": "Home",
                "path": "default_view",
                "sections": [
                    {
                        "type": "grid",
                        "cards": [
                            {
                                "type": "conditional",
                                "conditions": [
                                    {
                                        "condition": "state",
                                        "entity": "binary_sensor.alarm",
                                        "state": "on",
                                    }
                                ],
                                "card": {
                                    "type": "tile",
                                    "entity": "climate.bedroom",
                                },
                            },
                            {
                                "type": "custom:mushroom-template-card",
                                "primary": "{{ states('sensor.temp') }}",
                                "name": "{{ 'Kitchen' }}",
                                "label": "{% if true %}Active{% endif %}",
                                "variables": {
                                    "entity": "sensor.internal_var",
                                    "name": "internal_var_name",
                                },
                                "card_mod": {"style": "ha-card { color: red; }"},
                                "options": {
                                    "title": "opaque_custom_option_title",
                                    "label": "opaque_custom_option_label",
                                    "entity": "sensor.opaque_option_entity",
                                },
                                "tap_action": {
                                    "action": "call-service",
                                    "service": "script.turn_on",
                                    "service_data": {"name": "do_not_translate"},
                                },
                            },
                            {
                                "type": "button",
                                "name": "Lights",
                                "tap_action": {
                                    "action": "navigate",
                                    "navigation_path": "/lovelace/lights",
                                },
                            },
                        ],
                    }
                ],
            }
        ]
    }

    extracted = translator.extract_translatable_items(cfg, translations={}, entity_names={})
    extracted_strings = {s["source"] for s in extracted["strings"]}
    extracted_entities = {e["entity_id"] for e in extracted["entities"]}

    assert extracted_strings == {"Home", "Lights"}
    assert extracted_entities == {"climate.bedroom"}

    translated, report = translator.translate_dashboard(
        cfg,
        target_url_path="lovelace-fr",
        translations={
            "Home": "Accueil",
            "Lights": "Lumières",
            "do_not_translate": "CORRUPTED",
            "internal_var_name": "CORRUPTED",
            "opaque_custom_option_title": "CORRUPTED",
            "opaque_custom_option_label": "CORRUPTED",
            "{{ 'Kitchen' }}": "CORRUPTED",
        },
        entity_names={
            "climate.bedroom": "Chambre",
            "binary_sensor.alarm": "CORRUPTED",
            "sensor.internal_var": "CORRUPTED",
            "sensor.opaque_option_entity": "CORRUPTED",
        },
    )

    cards = translated["views"][0]["sections"][0]["cards"]
    # Conditional card: condition untouched, inner card translated
    assert "name" not in cards[0]["conditions"][0]
    assert cards[0]["card"]["name"] == "Chambre"

    # Custom template card: templates, variables, opaque options, and service_data untouched
    assert cards[1]["name"] == "{{ 'Kitchen' }}"
    assert cards[1]["label"] == "{% if true %}Active{% endif %}"
    assert cards[1]["variables"] == {"entity": "sensor.internal_var", "name": "internal_var_name"}
    assert cards[1]["options"] == {
        "title": "opaque_custom_option_title",
        "label": "opaque_custom_option_label",
        "entity": "sensor.opaque_option_entity",
    }
    assert cards[1]["tap_action"]["service_data"]["name"] == "do_not_translate"

    # Navigation path inside tap_action is still rewritten
    assert cards[2]["name"] == "Lumières"
    assert cards[2]["tap_action"]["navigation_path"] == "/lovelace-fr/lights"
    assert report["nav_rewrites"] == 1


def test_parse_bulk_translations_json_and_fences() -> None:
    raw = 'Here you go:\n```json\n{"Home": "Accueil", "Lights": "Lumières"}\n```'
    res = translator.parse_bulk_translations(raw)
    assert res["format"] == "json"
    assert res["pairs"] == {"Home": "Accueil", "Lights": "Lumières"}
    assert res["warnings"] == []


def test_parse_bulk_translations_key_value_and_tsv() -> None:
    raw = "Home = Accueil\nLights -> Lumières\nClimate\tClimat"
    res = translator.parse_bulk_translations(raw)
    assert res["format"] == "key_value"
    assert res["pairs"] == {"Home": "Accueil", "Lights": "Lumières", "Climate": "Climat"}


def test_parse_bulk_translations_line_by_line() -> None:
    raw = "1. ホーム\n2) 照明"
    res = translator.parse_bulk_translations(raw, expected_keys=["Home", "Lights", "Climate"])
    assert res["format"] == "line_by_line"
    assert res["pairs"] == {"Home": "ホーム", "Lights": "照明"}
    assert len(res["warnings"]) == 1  # count mismatch warning


def test_parse_bulk_translations_empty() -> None:
    res = translator.parse_bulk_translations("   ")
    assert res["format"] == "empty"
    assert res["pairs"] == {}


async def test_auto_translate_batch_ai_task_json_string() -> None:
    services = SimpleNamespace(
        has_service=MagicMock(return_value=True),
        async_call=AsyncMock(return_value={"data": '```json\n{"Home": "ホーム"}\n```'}),
    )
    hass = SimpleNamespace(services=services)

    res = await translator.auto_translate_batch(
        hass=hass,
        items={"Home": "Home"},
        target_language_name="Japanese",
        ai_task_entity_id="ai_task.google_ai_task",
    )
    assert res == {"Home": "ホーム"}
    services.async_call.assert_awaited_once()
    call_args = services.async_call.call_args
    assert call_args.args[0] == "ai_task"
    assert call_args.args[1] == "generate_data"
    assert call_args.args[2]["entity_id"] == "ai_task.google_ai_task"


async def test_auto_translate_batch_ai_task_dict_response() -> None:
    services = SimpleNamespace(
        has_service=MagicMock(return_value=True),
        async_call=AsyncMock(return_value={"data": {"Home": "Startseite"}}),
    )
    hass = SimpleNamespace(services=services)

    res = await translator.auto_translate_batch(
        hass=hass,
        items={"Home": "Home"},
        target_language_name="German",
    )
    assert res == {"Home": "Startseite"}
    assert "entity_id" not in services.async_call.call_args.args[2]


async def test_auto_translate_batch_missing_service_raises() -> None:
    services = SimpleNamespace(has_service=MagicMock(return_value=False))
    hass = SimpleNamespace(services=services)

    with pytest.raises(ValueError, match="AI Task is not available"):
        await translator.auto_translate_batch(
            hass=hass,
            items={"Home": "Home"},
            target_language_name="German",
        )
