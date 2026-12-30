"""Persistent HA Store wrapper for Dashboard Translator."""

from __future__ import annotations

import copy
from datetime import datetime, timezone
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import Store

from .const import DEFAULT_AUTO_SYNC, STORAGE_KEY, STORAGE_VERSION

MAX_LOGS = 50
MAX_DICTIONARY_ENTRIES = 5000


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class TranslatorStore:
    """Manages integration state inside Home Assistant's .storage directory."""

    def __init__(self, hass: HomeAssistant, auto_sync_default: bool = DEFAULT_AUTO_SYNC) -> None:
        self._hass = hass
        self._auto_sync_default = auto_sync_default
        self._store: Store[dict[str, Any]] = Store(hass, STORAGE_VERSION, STORAGE_KEY)
        self.state: dict[str, Any] = {}

    async def async_load(self) -> None:
        loaded = await self._store.async_load()
        if isinstance(loaded, dict) and "targets" in loaded:
            loaded.setdefault("source_url_path", None)
            loaded.setdefault("ai_task_entity_id", "")
            loaded.setdefault("logs", [])
            loaded.pop("translator_settings", None)
            self.state = loaded
            return

        self.state = self._default_state()
        await self.async_save()

    def _default_state(self) -> dict[str, Any]:
        return {
            "source_url_path": None,
            "ai_task_entity_id": "",
            "targets": [],
            "logs": [],
        }

    async def async_save(self) -> None:
        await self._store.async_save(self.state)

    async def async_remove(self) -> None:
        """Delete persisted storage file from .storage/."""
        await self._store.async_remove()

    async def async_reset(self) -> None:
        """Wipe all targets, dictionaries, settings, and logs."""
        self.state = self._default_state()
        await self.async_save()

    def get_target(self, url_path: str) -> dict[str, Any] | None:
        for t in self.state.get("targets", []):
            if t["url_path"] == url_path:
                return t
        return None

    async def async_upsert_target(
        self,
        url_path: str,
        language: str,
        language_name: str,
        auto_sync: bool | None = None,
        sidebar_title: str | None = None,
        require_admin: bool | None = None,
    ) -> dict[str, Any]:
        existing = self.get_target(url_path)
        if existing is not None:
            existing["language"] = language
            existing["language_name"] = language_name
            if auto_sync is not None:
                existing["auto_sync"] = bool(auto_sync)
            if sidebar_title is not None:
                existing["sidebar_title"] = sidebar_title
            if require_admin is not None:
                existing["require_admin"] = bool(require_admin)
            await self.async_save()
            return existing

        target: dict[str, Any] = {
            "url_path": url_path,
            "language": language,
            "language_name": language_name,
            "auto_sync": self._auto_sync_default if auto_sync is None else bool(auto_sync),
            "sidebar_title": sidebar_title or "",
            "require_admin": require_admin,
            "translations": {},
            "entity_names": {},
            "last_sync": None,
            "last_status": None,
            "last_error": None,
            "last_untranslated_count": 0,
        }
        self.state["targets"].append(target)
        await self.async_save()
        return target

    async def async_update_dictionary(
        self,
        url_path: str,
        translations: dict[str, Any] | None = None,
        entity_names: dict[str, Any] | None = None,
        *,
        replace: bool = False,
        delete_empty: bool = True,
        max_entries: int = MAX_DICTIONARY_ENTRIES,
    ) -> dict[str, Any]:
        """Sanitize, validate, and merge translation/entity dictionaries for a target."""
        target = self.get_target(url_path)
        if target is None:
            raise KeyError(f"Target '{url_path}' not found")

        for field, updates in (("translations", translations), ("entity_names", entity_names)):
            if not isinstance(updates, dict):
                continue
            if len(updates) > max_entries:
                raise ValueError(f"Too many {field} entries (max {max_entries})")
            dst = {} if replace else dict(target.get(field) or {})
            for k, v in updates.items():
                key = str(k)
                val = str(v).strip()
                if val:
                    dst[key] = val
                elif delete_empty and key in dst:
                    del dst[key]
            target[field] = dst

        await self.async_save()
        return target

    async def async_delete_target(self, url_path: str) -> bool:
        before = len(self.state["targets"])
        self.state["targets"] = [t for t in self.state["targets"] if t["url_path"] != url_path]
        if len(self.state["targets"]) != before:
            await self.async_save()
            return True
        return False

    async def async_add_log(self, level: str, message: str, target: str | None = None) -> None:
        entry = {
            "timestamp": _now_iso(),
            "level": level,
            "target": target,
            "message": message,
        }
        logs: list[dict[str, Any]] = self.state.setdefault("logs", [])
        logs.insert(0, entry)
        del logs[MAX_LOGS:]
        await self.async_save()

    def public_state(self) -> dict[str, Any]:
        """Return state summary safe for the frontend."""
        snap = copy.deepcopy(self.state)
        for t in snap.get("targets", []):
            t["translation_count"] = len(t.pop("translations", {}))
            t["entity_name_count"] = len(t.pop("entity_names", {}))
        return snap
