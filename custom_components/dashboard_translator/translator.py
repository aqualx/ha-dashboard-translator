"""Dashboard extraction, translation, bulk paste parsing, and AI Task integration."""

from __future__ import annotations

import copy
import json
import re
from typing import Any

TRANSLATABLE_KEYS = ("title", "heading", "name", "label")
MANAGED_META_KEY = "x_dashboard_translator"


def _is_translatable_text(val: Any) -> bool:
    if not isinstance(val, str):
        return False
    s = val.strip()
    if not s:
        return False
    if s.startswith(("mdi:", "http://", "https://", "/")):
        return False
    if re.fullmatch(r"[\d\s.,:%°+-]+", s):
        return False
    return True


def _walk_extract(
    node: Any,
    context: str,
    strings_map: dict[str, set[str]],
    entities_map: dict[str, set[str]],
    parent_key: str | None = None,
) -> None:
    if isinstance(node, list):
        for item in node:
            if isinstance(item, str) and parent_key == "entities" and "." in item:
                entities_map.setdefault(item, set()).add(context)
            else:
                _walk_extract(item, context, strings_map, entities_map, parent_key=parent_key)
        return

    if not isinstance(node, dict):
        return

    next_ctx = context
    if "path" in node and "title" in node and isinstance(node.get("title"), str):
        next_ctx = node["title"]
    elif node.get("type") == "heading" and isinstance(node.get("heading"), str):
        next_ctx = f"{context} > {node['heading']}" if context else node["heading"]
    elif isinstance(node.get("title"), str) and node.get("type"):
        next_ctx = f"{context} > {node['title']}" if context else node["title"]

    for key in TRANSLATABLE_KEYS:
        val = node.get(key)
        if _is_translatable_text(val):
            strings_map.setdefault(val, set()).add(next_ctx or "Dashboard")

    ent = node.get("entity")
    if isinstance(ent, str) and "." in ent and not node.get("name"):
        if "condition" not in node:
            entities_map.setdefault(ent, set()).add(next_ctx or "Dashboard")

    for k, v in node.items():
        if k == "visibility":
            continue
        if isinstance(v, (dict, list)):
            _walk_extract(v, next_ctx, strings_map, entities_map, parent_key=k)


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

    for view in config.get("views") or []:
        _walk_extract(view, "", strings_map, entities_map)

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

    def walk(node: Any, parent_key: str | None = None) -> Any:
        nonlocal translated_hits, entity_hits, nav_rewrites

        if isinstance(node, list):
            new_list = []
            for item in node:
                if isinstance(item, str) and parent_key == "entities" and "." in item:
                    ename = resolve_entity_name(item)
                    if ename:
                        entity_hits += 1
                        new_list.append({"entity": item, "name": ename})
                    else:
                        untranslated_entities.add(item)
                        new_list.append(item)
                else:
                    new_list.append(walk(item, parent_key=parent_key))
            return new_list

        if not isinstance(node, dict):
            return node

        if "condition" in node and "entity" in node and "type" not in node:
            return node

        if isinstance(node.get("navigation_path"), str):
            old_nav = node["navigation_path"]
            new_nav = _rewrite_nav_path(old_nav, source_slug, target_url_path)
            if new_nav != old_nav:
                node["navigation_path"] = new_nav
                nav_rewrites += 1

        for key in TRANSLATABLE_KEYS:
            val = node.get(key)
            if _is_translatable_text(val):
                tr = translations.get(val, "").strip()
                if tr:
                    node[key] = tr
                    translated_hits += 1
                else:
                    untranslated.add(val)

        ent = node.get("entity")
        if isinstance(ent, str) and "." in ent and not node.get("name"):
            ename = resolve_entity_name(ent)
            if ename:
                node["name"] = ename
                entity_hits += 1
            else:
                untranslated_entities.add(ent)

        for k, v in list(node.items()):
            if k == "visibility":
                continue
            if isinstance(v, (dict, list)):
                node[k] = walk(v, parent_key=k)

        return node

    out = walk(out)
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
