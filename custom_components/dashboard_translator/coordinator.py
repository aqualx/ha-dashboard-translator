"""Coordinator bridging Home Assistant's Lovelace manager and TranslatorStore."""

from __future__ import annotations

import asyncio
import logging
from datetime import datetime, timezone
from typing import Any

from homeassistant.components.lovelace.const import DOMAIN as LOVELACE_DOMAIN
from homeassistant.core import CALLBACK_TYPE, Event, HomeAssistant, callback
from homeassistant.helpers import device_registry as dr, entity_registry as er

from .storage import TranslatorStore
from .translator import MANAGED_META_KEY, extract_translatable_items, translate_dashboard

_LOGGER = logging.getLogger(__name__)


def _get_lovelace_dashboards(hass: HomeAssistant) -> dict[str | None, Any]:
    """Return Lovelace dashboards mapping (supports both HA 2025.2+ dataclass and legacy dict)."""
    ll_data = hass.data.get(LOVELACE_DOMAIN)
    if ll_data is None:
        return {}
    if hasattr(ll_data, "dashboards"):
        return ll_data.dashboards
    if isinstance(ll_data, dict):
        return ll_data.get("dashboards") or {}
    return {}


class DashboardTranslatorCoordinator:
    """Coordinates Lovelace dashboard reading, translation, saving, and auto-sync."""

    def __init__(
        self,
        hass: HomeAssistant,
        store: TranslatorStore,
        debounce_seconds: int = 2,
    ) -> None:
        self.hass = hass
        self.store = store
        self.debounce_seconds = debounce_seconds
        self._unsub_event: CALLBACK_TYPE | None = None
        self._debounce_task: asyncio.Task[None] | None = None
        self._sync_lock = asyncio.Lock()

    def start(self) -> None:
        """Subscribe to Home Assistant's lovelace_updated event."""
        self._unsub_event = self.hass.bus.async_listen(
            "lovelace_updated", self._handle_lovelace_updated
        )

    def stop(self) -> None:
        """Unsubscribe from events and cancel pending sync tasks."""
        if self._unsub_event is not None:
            self._unsub_event()
            self._unsub_event = None
        if self._debounce_task is not None and not self._debounce_task.done():
            self._debounce_task.cancel()

    @callback
    def _handle_lovelace_updated(self, event: Event) -> None:
        event_path = event.data.get("url_path") or None
        source_path = self.store.state.get("source_url_path") or None
        dashboards = _get_lovelace_dashboards(self.hass)
        if "lovelace" in dashboards:
            if event_path is None:
                event_path = "lovelace"
            if source_path is None:
                source_path = "lovelace"
        if event_path != source_path:
            return

        if self._debounce_task is not None and not self._debounce_task.done():
            self._debounce_task.cancel()
        self._debounce_task = self.hass.async_create_task(
            self._async_debounced_auto_sync(),
            name="dashboard_translator_auto_sync",
        )

    async def _async_debounced_auto_sync(self) -> None:
        try:
            if self.debounce_seconds > 0:
                await asyncio.sleep(self.debounce_seconds)
            targets = [t for t in self.store.state.get("targets", []) if t.get("auto_sync")]
            if not targets:
                return
            _LOGGER.info("Auto-syncing %d translated dashboard(s)", len(targets))
            for t in targets:
                try:
                    await self.async_sync_target(t["url_path"], trigger="auto")
                except Exception as err:  # noqa: BLE001
                    _LOGGER.error("Auto-sync failed for %s: %s", t["url_path"], err)
        except asyncio.CancelledError:
            pass

    async def async_list_dashboards(self) -> list[dict[str, Any]]:
        """List all registered Lovelace dashboards with managed-by-translator detection."""
        dashboards = _get_lovelace_dashboards(self.hass)
        has_lovelace_slug = "lovelace" in dashboards
        items: list[dict[str, Any]] = []
        for url_path, dash in dashboards.items():
            if url_path is None and has_lovelace_slug:
                continue
            cfg = getattr(dash, "config", None) or {}
            mode = getattr(dash, "mode", None) or cfg.get("mode", "storage")
            is_default = url_path is None or url_path == "lovelace"
            title = "Overview (Default)" if url_path is None else (cfg.get("title") or str(url_path)).strip()

            managed = False
            if not is_default:
                try:
                    loaded = await dash.async_load(False)
                    meta = loaded.get(MANAGED_META_KEY) if isinstance(loaded, dict) else None
                    managed = bool(isinstance(meta, dict) and meta.get("managed"))
                except Exception:  # noqa: BLE001
                    managed = False

            items.append(
                {
                    "url_path": url_path,
                    "title": title,
                    "mode": mode,
                    "icon": cfg.get("icon", "mdi:view-dashboard"),
                    "is_default": is_default,
                    "writable": hasattr(dash, "async_save"),
                    "managed_by_translator": managed,
                }
            )
        items.sort(key=lambda x: (not x["is_default"], x["title"].lower()))
        return items

    async def async_load_dashboard_config(self, url_path: str | None) -> dict[str, Any]:
        dashboards = _get_lovelace_dashboards(self.hass)
        key = url_path or None
        if key is None and "lovelace" in dashboards:
            key = "lovelace"
        dash = dashboards.get(key)
        if dash is None:
            raise KeyError(f"Dashboard '{url_path or 'lovelace'}' not found")
        cfg = await dash.async_load(False)
        if not isinstance(cfg, dict):
            raise ValueError(f"Dashboard '{url_path or 'lovelace'}' has no saved configuration yet")
        return cfg

    async def async_save_dashboard_config(self, url_path: str | None, config: dict[str, Any]) -> None:
        dashboards = _get_lovelace_dashboards(self.hass)
        key = url_path or None
        dash = dashboards.get(key)
        if dash is None:
            raise KeyError(f"Target dashboard '{url_path}' not found in Home Assistant")
        if not hasattr(dash, "async_save"):
            raise ValueError(f"Target dashboard '{url_path}' is not in storage mode (read-only)")
        await dash.async_save(config)

    def get_states_map(self) -> dict[str, dict[str, Any]]:
        result: dict[str, dict[str, Any]] = {}
        for st in self.hass.states.async_all():
            result[st.entity_id] = {
                "entity_id": st.entity_id,
                "friendly_name": (st.attributes.get("friendly_name") or "").strip(),
                "state": st.state,
            }

        ent_reg = er.async_get(self.hass)
        dev_reg = dr.async_get(self.hass)
        for entry in ent_reg.entities.values():
            existing = result.get(entry.entity_id)
            if existing and existing.get("friendly_name"):
                continue

            ent_name = (entry.name or entry.original_name or "").strip()
            dev = dev_reg.async_get(entry.device_id) if entry.device_id else None
            dev_name = ((dev.name_by_user or dev.name or "").strip()) if dev else ""

            if entry.has_entity_name and dev_name:
                reg_name = f"{dev_name} {ent_name}".strip() if ent_name else dev_name
            else:
                reg_name = ent_name or dev_name

            if reg_name:
                if existing:
                    existing["friendly_name"] = reg_name
                else:
                    result[entry.entity_id] = {
                        "entity_id": entry.entity_id,
                        "friendly_name": reg_name,
                        "state": "unknown",
                    }
        return result

    async def async_scan_target(self, url_path: str) -> dict[str, Any]:
        target = self.store.get_target(url_path)
        if target is None:
            raise KeyError(f"Target '{url_path}' is not configured")
        source_cfg = await self.async_load_dashboard_config(
            self.store.state.get("source_url_path")
        )
        return extract_translatable_items(
            source_cfg,
            translations=target.get("translations") or {},
            entity_names=target.get("entity_names") or {},
            states_map=self.get_states_map(),
        )

    async def async_sync_target(
        self,
        url_path: str,
        dry_run: bool = False,
        trigger: str = "manual",
    ) -> dict[str, Any]:
        target = self.store.get_target(url_path)
        if target is None:
            raise KeyError(f"Target '{url_path}' is not configured")

        async with self._sync_lock:
            source_url_path = self.store.state.get("source_url_path")
            try:
                source_cfg = await self.async_load_dashboard_config(source_url_path)
                translated_cfg, report = translate_dashboard(
                    source_cfg,
                    target_url_path=url_path,
                    translations=target.get("translations") or {},
                    entity_names=target.get("entity_names") or {},
                    source_url_path=source_url_path,
                    states_map=self.get_states_map(),
                )
                if not dry_run:
                    await self.async_save_dashboard_config(url_path, translated_cfg)
                    target["last_sync"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
                    target["last_status"] = "ok"
                    target["last_error"] = None
                    target["last_untranslated_count"] = report["total_missing_count"]
                    await self.store.async_save()
                    await self.store.async_add_log(
                        "info",
                        (
                            f"Synced ({trigger}): {report['translated_hits']} strings, "
                            f"{report['entity_hits']} entity names, "
                            f"{report['nav_rewrites']} nav links "
                            f"({report['untranslated_count']} missing strings, "
                            f"{report['untranslated_entities_count']} missing entities)"
                        ),
                        target=url_path,
                    )
                return {
                    "ok": True,
                    "dry_run": dry_run,
                    "report": report,
                    "views_count": len(translated_cfg.get("views") or []),
                }
            except Exception as err:  # noqa: BLE001
                if not dry_run:
                    target["last_status"] = "error"
                    target["last_error"] = str(err)
                    await self.store.async_save()
                    await self.store.async_add_log(
                        "error", f"Sync failed ({trigger}): {err}", target=url_path
                    )
                raise
