"""Dashboard extraction, translation, bulk paste parsing, and AI Task integration."""

from __future__ import annotations

import copy
import json
import re
from collections.abc import Callable
from typing import Any

VIEW_TEXT_KEYS = ("title",)
SECTION_TEXT_KEYS = ("title",)
CARD_TEXT_KEYS = ("title", "heading", "name", "label")
BADGE_TEXT_KEYS = ("name", "title", "label")
ENTITY_ROW_TEXT_KEYS = ("name", "label", "title")
TAB_TEXT_KEYS = ("label", "title", "name")
ELEMENT_TEXT_KEYS = ("title", "name", "label")
TRANSLATABLE_KEYS = CARD_TEXT_KEYS
MANAGED_META_KEY = "x_dashboard_translator"

ACTION_KEYS = (
    "tap_action",
    "hold_action",
    "double_tap_action",
    "icon_tap_action",
    "icon_hold_action",
    "icon_double_tap_action",
)


def _is_translatable_text(val: Any) -> bool:
    if not isinstance(val, str):
        return False
    s = val.strip()
    if not s:
        return False
    if s.startswith(("mdi:", "http://", "https://", "/")):
        return False
    if "{{" in s or "{%" in s or "{#" in s:
        return False
    if re.fullmatch(r"[\d\s.,:%°+-]+", s):
        return False
    return True


def _traverse_dashboard(
    config: dict[str, Any],
    *,
    on_text: Callable[[dict[str, Any], tuple[str, ...], str], None],
    on_entity_node: Callable[[dict[str, Any], str], None],
    on_bare_entity: Callable[[str, str], Any],
    on_actions: Callable[[dict[str, Any]], None] | None = None,
    mutate: bool = False,
) -> None:
    """Walk explicit Lovelace UI locations without touching unknown/custom subtrees."""

    def visit_badge(badge: Any, ctx: str) -> Any:
        if isinstance(badge, str):
            return on_bare_entity(badge, ctx) if "." in badge else badge
        if isinstance(badge, dict):
            on_text(badge, BADGE_TEXT_KEYS, ctx)
            on_entity_node(badge, ctx)
            if on_actions is not None:
                on_actions(badge)
        return badge

    def visit_entity_row(row: Any, ctx: str) -> Any:
        if isinstance(row, str):
            return on_bare_entity(row, ctx) if "." in row else row
        if isinstance(row, dict):
            on_text(row, ENTITY_ROW_TEXT_KEYS, ctx)
            on_entity_node(row, ctx)
            if on_actions is not None:
                on_actions(row)
            if isinstance(row.get("card"), dict):
                visit_card(row["card"], ctx)
            if isinstance(row.get("entities"), list):
                visited = [visit_entity_row(sub, ctx) for sub in row["entities"]]
                if mutate:
                    row["entities"] = visited
        return row

    def visit_element(elem: Any, ctx: str) -> None:
        if not isinstance(elem, dict):
            return
        on_text(elem, ELEMENT_TEXT_KEYS, ctx)
        on_entity_node(elem, ctx)
        if on_actions is not None:
            on_actions(elem)
        if isinstance(elem.get("elements"), list):
            for sub in elem["elements"]:
                visit_element(sub, ctx)

    def visit_card(card: Any, ctx: str) -> None:
        if not isinstance(card, dict):
            return

        next_ctx = ctx
        if card.get("type") == "heading" and isinstance(card.get("heading"), str):
            next_ctx = f"{ctx} > {card['heading']}" if ctx else card["heading"]
        elif isinstance(card.get("title"), str) and card.get("type"):
            next_ctx = f"{ctx} > {card['title']}" if ctx else card["title"]

        on_text(card, CARD_TEXT_KEYS, next_ctx)
        on_entity_node(card, next_ctx)
        if on_actions is not None:
            on_actions(card)

        if isinstance(card.get("cards"), list):
            for sub in card["cards"]:
                visit_card(sub, next_ctx)

        if isinstance(card.get("card"), dict):
            visit_card(card["card"], next_ctx)

        if isinstance(card.get("entities"), list):
            visited = [visit_entity_row(row, next_ctx) for row in card["entities"]]
            if mutate:
                card["entities"] = visited

        if isinstance(card.get("tabs"), list):
            for tab in card["tabs"]:
                if not isinstance(tab, dict):
                    continue
                attrs = tab.get("attributes")
                if isinstance(attrs, dict):
                    on_text(attrs, TAB_TEXT_KEYS, next_ctx)
                if isinstance(tab.get("card"), dict):
                    visit_card(tab["card"], next_ctx)

        if isinstance(card.get("elements"), list):
            for elem in card["elements"]:
                visit_element(elem, next_ctx)

    for view in config.get("views") or []:
        if not isinstance(view, dict):
            continue
        ctx = (
            view["title"]
            if isinstance(view.get("title"), str) and view["title"].strip()
            else "Dashboard"
        )
        on_text(view, VIEW_TEXT_KEYS, ctx)

        if isinstance(view.get("badges"), list):
            visited_badges = [visit_badge(b, ctx) for b in view["badges"]]
            if mutate:
                view["badges"] = visited_badges

        if isinstance(view.get("sections"), list):
            for section in view["sections"]:
                if not isinstance(section, dict):
                    continue
                sec_ctx = ctx
                if isinstance(section.get("title"), str) and section["title"].strip():
                    sec_ctx = f"{ctx} > {section['title']}"
                    on_text(section, SECTION_TEXT_KEYS, sec_ctx)
                if isinstance(section.get("cards"), list):
                    for card in section["cards"]:
                        visit_card(card, sec_ctx)

        if isinstance(view.get("cards"), list):
            for card in view["cards"]:
                visit_card(card, ctx)


def extract_translatable_items(
    config: dict[str, Any],
    translations: dict[str, str],
    entity_names: dict[str, str],
    states_map: dict[str, dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Scan a Lovelace config and return all translatable strings and unnamed entities."""
    strings_map: dict[str, set[str]] = {}
    entities_map: dict[str, set[str]] = {}
    states_map = states_map or {}

    def on_text(node: dict[str, Any], keys: tuple[str, ...], ctx: str) -> None:
        for key in keys:
            val = node.get(key)
            if _is_translatable_text(val):
                strings_map.setdefault(val, set()).add(ctx or "Dashboard")

    def on_entity_node(node: dict[str, Any], ctx: str) -> None:
        ent = node.get("entity")
        if isinstance(ent, str) and "." in ent and not node.get("name"):
            entities_map.setdefault(ent, set()).add(ctx or "Dashboard")

    def on_bare_entity(eid: str, ctx: str) -> str:
        entities_map.setdefault(eid, set()).add(ctx or "Dashboard")
        return eid

    _traverse_dashboard(
        config,
        on_text=on_text,
        on_entity_node=on_entity_node,
        on_bare_entity=on_bare_entity,
        mutate=False,
    )

    strings_list = [
        {
            "source": src,
            "translation": translations.get(src, ""),
            "translated": bool(translations.get(src, "").strip()),
            "contexts": sorted(contexts)[:4],
        }
        for src, contexts in strings_map.items()
    ]

    entities_list = []
    for eid, contexts in entities_map.items():
        tr = entity_names.get(eid, "")
        st = states_map.get(eid) or {}
        friendly_name = (st.get("friendly_name") or "").strip()
        fallback_tr = translations.get(friendly_name, "").strip() if friendly_name else ""
        entities_list.append(
            {
                "entity_id": eid,
                "friendly_name": friendly_name,
                "translation": tr,
                "fallback_translation": fallback_tr,
                "translated": bool(tr.strip() or fallback_tr),
                "contexts": sorted(contexts)[:4],
            }
        )

    return {
        "strings": strings_list,
        "entities": entities_list,
        "stats": {
            "strings_total": len(strings_list),
            "strings_translated": sum(1 for x in strings_list if x["translated"]),
            "strings_missing": sum(1 for x in strings_list if not x["translated"]),
            "entities_total": len(entities_list),
            "entities_translated": sum(1 for x in entities_list if x["translated"]),
            "entities_missing": sum(1 for x in entities_list if not x["translated"]),
        },
    }


def _rewrite_nav_path(path: str, source_slug: str, target_slug: str) -> str:
    prefix = f"/{source_slug}/"
    if path.startswith(prefix):
        return f"/{target_slug}/" + path[len(prefix) :]
    if path == f"/{source_slug}":
        return f"/{target_slug}"
    return path


def translate_dashboard(
    source_config: dict[str, Any],
    target_url_path: str,
    translations: dict[str, str],
    entity_names: dict[str, str],
    source_url_path: str | None = None,
    states_map: dict[str, dict[str, Any]] | None = None,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Return (translated_config, report) from source_config."""
    source_slug = source_url_path or "lovelace"
    states_map = states_map or {}
    out = copy.deepcopy(source_config)
    translated_hits = 0
    untranslated: set[str] = set()
    untranslated_entities: set[str] = set()
    entity_hits = 0
    nav_rewrites = 0

    def resolve_entity_name(eid: str) -> str:
        direct = entity_names.get(eid, "").strip()
        if direct:
            return direct
        st = states_map.get(eid) or {}
        friendly = (st.get("friendly_name") or "").strip()
        if friendly:
            return translations.get(friendly, "").strip()
        return ""

    def on_actions(node: dict[str, Any]) -> None:
        nonlocal nav_rewrites
        for action_key in ACTION_KEYS:
            action_node = node.get(action_key)
            if isinstance(action_node, dict) and isinstance(action_node.get("navigation_path"), str):
                old_nav = action_node["navigation_path"]
                new_nav = _rewrite_nav_path(old_nav, source_slug, target_url_path)
                if new_nav != old_nav:
                    action_node["navigation_path"] = new_nav
                    nav_rewrites += 1

    def on_text(node: dict[str, Any], keys: tuple[str, ...], _ctx: str) -> None:
        nonlocal translated_hits
        for key in keys:
            val = node.get(key)
            if _is_translatable_text(val):
                tr = translations.get(val, "").strip()
                if tr:
                    node[key] = tr
                    translated_hits += 1
                else:
                    untranslated.add(val)

    def on_entity_node(node: dict[str, Any], _ctx: str) -> None:
        nonlocal entity_hits
        ent = node.get("entity")
        if isinstance(ent, str) and "." in ent and not node.get("name"):
            ename = resolve_entity_name(ent)
            if ename:
                node["name"] = ename
                entity_hits += 1
            else:
                untranslated_entities.add(ent)

    def on_bare_entity(eid: str, _ctx: str) -> Any:
        nonlocal entity_hits
        ename = resolve_entity_name(eid)
        if ename:
            entity_hits += 1
            return {"entity": eid, "name": ename}
        untranslated_entities.add(eid)
        return eid

    _traverse_dashboard(
        out,
        on_text=on_text,
        on_entity_node=on_entity_node,
        on_bare_entity=on_bare_entity,
        on_actions=on_actions,
        mutate=True,
    )

    out[MANAGED_META_KEY] = {
        "managed": True,
        "source": source_slug,
        "target": target_url_path,
    }
    report = {
        "translated_hits": translated_hits,
        "entity_hits": entity_hits,
        "nav_rewrites": nav_rewrites,
        "untranslated_count": len(untranslated),
        "untranslated": sorted(untranslated),
        "untranslated_entities_count": len(untranslated_entities),
        "untranslated_entities": sorted(untranslated_entities),
        "total_missing_count": len(untranslated) + len(untranslated_entities),
    }
    return out, report


def parse_bulk_translations(
    raw_text: str,
    expected_keys: list[str] | None = None,
) -> dict[str, Any]:
    """Parse pasted translations from JSON, LLM markdown fences, Key=Value, TSV, or line-by-line."""
    text = raw_text.strip()
    if not text:
        return {"format": "empty", "pairs": {}, "warnings": ["Input is empty."]}

    warnings: list[str] = []
    fence_match = re.search(r"```(?:json|text|txt)?\s*\n([\s\S]*?)\n```", text, re.IGNORECASE)
    cleaned = fence_match.group(1).strip() if fence_match else text

    if cleaned.startswith("{"):
        try:
            obj = json.loads(cleaned)
            if isinstance(obj, dict):
                pairs = {
                    str(k): str(v).strip()
                    for k, v in obj.items()
                    if isinstance(v, (str, int, float)) and str(v).strip()
                }
                return {"format": "json", "pairs": pairs, "warnings": warnings}
        except json.JSONDecodeError as err:
            warnings.append(f"Looks like JSON but failed to parse: {err}")

    lines = [ln.strip() for ln in cleaned.splitlines() if ln.strip()]
    delim_pairs: dict[str, str] = {}
    delim_hits = 0
    for ln in lines:
        for sep in ("\t", " => ", " -> ", " = "):
            if sep in ln:
                k, v = ln.split(sep, 1)
                delim_pairs[k.strip()] = v.strip()
                delim_hits += 1
                break

    if delim_hits > 0 and delim_hits >= len(lines) * 0.6:
        if delim_hits < len(lines):
            warnings.append(f"Skipped {len(lines) - delim_hits} line(s) without a key/value separator.")
        return {"format": "key_value", "pairs": delim_pairs, "warnings": warnings}

    if expected_keys:
        if len(lines) != len(expected_keys):
            warnings.append(
                f"Line count mismatch: pasted {len(lines)} line(s), expected {len(expected_keys)}. "
                "Matched up to the shorter length."
            )
        pairs = {}
        for k, v in zip(expected_keys, lines):
            v_clean = re.sub(r"^\d+[.)]\s*", "", v).strip()
            if v_clean:
                pairs[k] = v_clean
        return {"format": "line_by_line", "pairs": pairs, "warnings": warnings}

    return {
        "format": "unknown",
        "pairs": {},
        "warnings": [
            "Could not detect JSON or Key=Value format, and no ordered key list was provided."
        ],
    }


async def auto_translate_batch(
    hass: Any,
    items: dict[str, str],
    target_language_name: str,
    ai_task_entity_id: str = "",
) -> dict[str, str]:
    """Translate {key: source_text} via Home Assistant's native ai_task.generate_data service."""
    if not items:
        return {}

    if not hass.services.has_service("ai_task", "generate_data"):
        raise ValueError(
            "Home Assistant AI Task is not available. Configure an AI integration "
            "(e.g. OpenAI, Google Generative AI, Anthropic, or Ollama) in Home Assistant, "
            "or use Copy / Paste Bulk instead."
        )

    instructions = (
        f"Translate the values of this JSON object into concise, natural {target_language_name} "
        "for a Home Assistant smart-home dashboard UI. Keep all JSON keys exact and unchanged, "
        "preserve units/abbreviations where natural, and return ONLY a valid JSON object.\n\n"
        + json.dumps(items, ensure_ascii=False)
    )
    service_data: dict[str, Any] = {
        "task_name": f"Translate Home Assistant dashboard to {target_language_name}",
        "instructions": instructions,
    }
    entity_id = (ai_task_entity_id or "").strip()
    if entity_id:
        service_data["entity_id"] = entity_id

    resp = await hass.services.async_call(
        "ai_task",
        "generate_data",
        service_data,
        blocking=True,
        return_response=True,
    )
    raw = ""
    if isinstance(resp, dict):
        data_val = resp.get("data")
        if isinstance(data_val, dict):
            return {
                k: str(data_val[k]).strip()
                for k in items
                if k in data_val and str(data_val[k]).strip()
            }
        raw = str(data_val or resp.get("text") or "")
    parsed = parse_bulk_translations(raw)
    if not parsed["pairs"]:
        raise RuntimeError("Home Assistant AI Task returned no valid JSON translations.")
    return {k: parsed["pairs"][k] for k in items if k in parsed["pairs"]}
