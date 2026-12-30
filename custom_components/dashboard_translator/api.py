"""Authenticated Home Assistant HTTP API views for Dashboard Translator."""

from __future__ import annotations

import logging
from typing import Any

from aiohttp import web

from homeassistant.components.http import HomeAssistantView
from homeassistant.core import HomeAssistant

from .const import DOMAIN
from .coordinator import DashboardTranslatorCoordinator
from .translator import auto_translate_batch, parse_bulk_translations

_LOGGER = logging.getLogger(__name__)
MAX_DICTIONARY_ENTRIES = 5000
MAX_AUTO_TRANSLATE_ITEMS = 500


def _require_admin(request: web.Request) -> web.Response | None:
    user = request.get("hass_user")
    if user is None or not user.is_admin:
        return web.json_response({"error": "Administrator access required"}, status=403)
    return None


def _get_coordinator(hass: HomeAssistant) -> DashboardTranslatorCoordinator:
    return hass.data[DOMAIN]["coordinator"]


class StateView(HomeAssistantView):
    url = f"/api/{DOMAIN}/state"
    name = f"api:{DOMAIN}:state"
    requires_auth = True

    async def get(self, request: web.Request) -> web.Response:
        if denied := _require_admin(request):
            return denied
        hass: HomeAssistant = request.app["hass"]
        coord = _get_coordinator(hass)
        ai_tasks = [
            {
                "entity_id": st.entity_id,
                "friendly_name": st.attributes.get("friendly_name", st.entity_id),
            }
            for st in hass.states.async_all("ai_task")
        ]
        return self.json(
            {
                "dashboards": await coord.async_list_dashboards(),
                "ai_task_entities": ai_tasks,
                "state": coord.store.public_state(),
            }
        )


class SettingsView(HomeAssistantView):
    url = f"/api/{DOMAIN}/settings"
    name = f"api:{DOMAIN}:settings"
    requires_auth = True

    async def post(self, request: web.Request) -> web.Response:
        if denied := _require_admin(request):
            return denied
        coord = _get_coordinator(request.app["hass"])
        body = await request.json()
        if "source_url_path" in body:
            try:
                validated_source = coord.validate_source_url_path(body["source_url_path"])
            except ValueError as err:
                return self.json({"error": str(err)}, status_code=400)
            coord.store.state["source_url_path"] = validated_source
        if "ai_task_entity_id" in body:
            coord.store.state["ai_task_entity_id"] = str(body["ai_task_entity_id"] or "").strip()
        await coord.store.async_save()
        return self.json({"ok": True, "state": coord.store.public_state()})

    async def delete(self, request: web.Request) -> web.Response:
        if denied := _require_admin(request):
            return denied
        coord = _get_coordinator(request.app["hass"])
        await coord.store.async_reset()
        return self.json({"ok": True, "state": coord.store.public_state()})


class TargetsCollectionView(HomeAssistantView):
    url = f"/api/{DOMAIN}/targets"
    name = f"api:{DOMAIN}:targets"
    requires_auth = True

    async def post(self, request: web.Request) -> web.Response:
        if denied := _require_admin(request):
            return denied
        coord = _get_coordinator(request.app["hass"])
        body = await request.json()
        url_path = str(body.get("url_path") or "").strip()
        language = str(body.get("language") or "").strip()
        language_name = str(body.get("language_name") or language.upper()).strip()
        auto_sync = body.get("auto_sync")
        sidebar_title = (
            str(body["sidebar_title"]).strip() if body.get("sidebar_title") is not None else None
        )
        require_admin = (
            bool(body["require_admin"]) if body.get("require_admin") is not None else None
        )
        if not url_path or not language:
            return self.json({"error": "url_path and language are required"}, status_code=400)
        try:
            url_path = coord.validate_target_url_path(url_path)
        except ValueError as err:
            return self.json({"error": str(err)}, status_code=400)
        await coord.store.async_upsert_target(
            url_path,
            language,
            language_name,
            auto_sync=auto_sync,
            sidebar_title=sidebar_title,
            require_admin=require_admin,
        )
        await coord.store.async_add_log(
            "info", f"Added target dashboard '{url_path}' ({language_name})", target=url_path
        )
        return self.json({"ok": True, "state": coord.store.public_state()})


class TargetItemView(HomeAssistantView):
    url = f"/api/{DOMAIN}/targets/{{url_path}}"
    name = f"api:{DOMAIN}:target_item"
    requires_auth = True

    async def patch(self, request: web.Request, url_path: str) -> web.Response:
        if denied := _require_admin(request):
            return denied
        coord = _get_coordinator(request.app["hass"])
        target = coord.store.get_target(url_path)
        if target is None:
            return self.json({"error": "Target not found"}, status_code=404)
        body = await request.json()
        if "auto_sync" in body:
            target["auto_sync"] = bool(body["auto_sync"])
        if "language" in body:
            target["language"] = str(body["language"]).strip()
        if "language_name" in body:
            target["language_name"] = str(body["language_name"]).strip()
        await coord.store.async_save()
        return self.json({"ok": True, "state": coord.store.public_state()})

    async def delete(self, request: web.Request, url_path: str) -> web.Response:
        if denied := _require_admin(request):
            return denied
        coord = _get_coordinator(request.app["hass"])
        if not await coord.store.async_delete_target(url_path):
            return self.json({"error": "Target not found"}, status_code=404)
        await coord.store.async_add_log("info", f"Removed target dashboard '{url_path}'")
        return self.json({"ok": True, "state": coord.store.public_state()})


class TargetScanView(HomeAssistantView):
    url = f"/api/{DOMAIN}/targets/{{url_path}}/scan"
    name = f"api:{DOMAIN}:target_scan"
    requires_auth = True

    async def get(self, request: web.Request, url_path: str) -> web.Response:
        if denied := _require_admin(request):
            return denied
        coord = _get_coordinator(request.app["hass"])
        try:
            scanned = await coord.async_scan_target(url_path)
            return self.json({"ok": True, "target": url_path, **scanned})
        except KeyError as err:
            return self.json({"error": str(err)}, status_code=404)
        except Exception as err:  # noqa: BLE001
            return self.json({"error": str(err)}, status_code=500)


class TargetTranslationsView(HomeAssistantView):
    url = f"/api/{DOMAIN}/targets/{{url_path}}/translations"
    name = f"api:{DOMAIN}:target_translations"
    requires_auth = True

    async def post(self, request: web.Request, url_path: str) -> web.Response:
        if denied := _require_admin(request):
            return denied
        coord = _get_coordinator(request.app["hass"])
        target = coord.store.get_target(url_path)
        if target is None:
            return self.json({"error": "Target not found"}, status_code=404)
        body = await request.json()
        replace = bool(body.get("replace", False))

        if isinstance(body.get("translations"), dict):
            if len(body["translations"]) > MAX_DICTIONARY_ENTRIES:
                return self.json(
                    {"error": f"Too many translation entries (max {MAX_DICTIONARY_ENTRIES})"},
                    status_code=400,
                )
            dst = {} if replace else dict(target.get("translations") or {})
            for k, v in body["translations"].items():
                val = str(v).strip()
                if val:
                    dst[str(k)] = val
                elif str(k) in dst:
                    del dst[str(k)]
            target["translations"] = dst

        if isinstance(body.get("entity_names"), dict):
            if len(body["entity_names"]) > MAX_DICTIONARY_ENTRIES:
                return self.json(
                    {"error": f"Too many entity name entries (max {MAX_DICTIONARY_ENTRIES})"},
                    status_code=400,
                )
            dst_e = {} if replace else dict(target.get("entity_names") or {})
            for k, v in body["entity_names"].items():
                val = str(v).strip()
                if val:
                    dst_e[str(k)] = val
                elif str(k) in dst_e:
                    del dst_e[str(k)]
            target["entity_names"] = dst_e

        await coord.store.async_save()
        return self.json({"ok": True})


class TargetBulkParseView(HomeAssistantView):
    url = f"/api/{DOMAIN}/targets/{{url_path}}/bulk-parse"
    name = f"api:{DOMAIN}:target_bulk_parse"
    requires_auth = True

    async def post(self, request: web.Request, url_path: str) -> web.Response:
        if denied := _require_admin(request):
            return denied
        coord = _get_coordinator(request.app["hass"])
        if coord.store.get_target(url_path) is None:
            return self.json({"error": "Target not found"}, status_code=404)
        body = await request.json()
        expected = body.get("expected_keys") if isinstance(body.get("expected_keys"), list) else None
        parsed = parse_bulk_translations(str(body.get("text") or ""), expected_keys=expected)
        return self.json({"ok": True, **parsed})


class TargetAutoTranslateView(HomeAssistantView):
    url = f"/api/{DOMAIN}/targets/{{url_path}}/auto-translate"
    name = f"api:{DOMAIN}:target_auto_translate"
    requires_auth = True

    async def post(self, request: web.Request, url_path: str) -> web.Response:
        if denied := _require_admin(request):
            return denied
        hass: HomeAssistant = request.app["hass"]
        coord = _get_coordinator(hass)
        target = coord.store.get_target(url_path)
        if target is None:
            return self.json({"error": "Target not found"}, status_code=404)
        body = await request.json()
        items = body.get("items") or {}
        if not isinstance(items, dict) or not items:
            return self.json({"error": "No items to translate"}, status_code=400)
        if len(items) > MAX_AUTO_TRANSLATE_ITEMS:
            return self.json(
                {"error": f"Too many items for one AI Task request (max {MAX_AUTO_TRANSLATE_ITEMS})"},
                status_code=400,
            )
        try:
            translated = await auto_translate_batch(
                hass=hass,
                items={str(k): str(v) for k, v in items.items()},
                target_language_name=target.get("language_name") or target.get("language") or "target language",
                ai_task_entity_id=coord.store.state.get("ai_task_entity_id") or "",
            )
            return self.json({"ok": True, "translations": translated})
        except Exception as err:  # noqa: BLE001
            return self.json({"error": str(err)}, status_code=400)


class TargetSyncView(HomeAssistantView):
    url = f"/api/{DOMAIN}/targets/{{url_path}}/sync"
    name = f"api:{DOMAIN}:target_sync"
    requires_auth = True

    async def post(self, request: web.Request, url_path: str) -> web.Response:
        if denied := _require_admin(request):
            return denied
        coord = _get_coordinator(request.app["hass"])
        dry_run = request.query.get("dry_run", "").lower() in ("1", "true", "yes")
        try:
            result = await coord.async_sync_target(url_path, dry_run=dry_run, trigger="manual")
            return self.json(result)
        except KeyError as err:
            return self.json({"error": str(err)}, status_code=404)
        except ValueError as err:
            return self.json({"error": str(err)}, status_code=400)
        except Exception:  # noqa: BLE001
            _LOGGER.exception("Sync failed for target %s", url_path)
            return self.json({"error": "Dashboard sync failed; check Home Assistant logs"}, status_code=500)


class TargetExportImportView(HomeAssistantView):
    url = f"/api/{DOMAIN}/targets/{{url_path}}/dictionary"
    name = f"api:{DOMAIN}:target_dictionary"
    requires_auth = True

    async def get(self, request: web.Request, url_path: str) -> web.Response:
        if denied := _require_admin(request):
            return denied
        coord = _get_coordinator(request.app["hass"])
        target = coord.store.get_target(url_path)
        if target is None:
            return self.json({"error": "Target not found"}, status_code=404)
        return self.json(
            {
                "url_path": url_path,
                "language": target.get("language"),
                "language_name": target.get("language_name"),
                "translations": target.get("translations") or {},
                "entity_names": target.get("entity_names") or {},
            }
        )

    async def post(self, request: web.Request, url_path: str) -> web.Response:
        if denied := _require_admin(request):
            return denied
        coord = _get_coordinator(request.app["hass"])
        target = coord.store.get_target(url_path)
        if target is None:
            return self.json({"error": "Target not found"}, status_code=404)
        body: dict[str, Any] = await request.json()
        if isinstance(body.get("translations"), dict):
            if len(body["translations"]) > MAX_DICTIONARY_ENTRIES:
                return self.json(
                    {"error": f"Too many translation entries (max {MAX_DICTIONARY_ENTRIES})"},
                    status_code=400,
                )
            target.setdefault("translations", {}).update(
                {str(k): str(v).strip() for k, v in body["translations"].items() if str(v).strip()}
            )
        if isinstance(body.get("entity_names"), dict):
            if len(body["entity_names"]) > MAX_DICTIONARY_ENTRIES:
                return self.json(
                    {"error": f"Too many entity name entries (max {MAX_DICTIONARY_ENTRIES})"},
                    status_code=400,
                )
            target.setdefault("entity_names", {}).update(
                {str(k): str(v).strip() for k, v in body["entity_names"].items() if str(v).strip()}
            )
        await coord.store.async_save()
        await coord.store.async_add_log("info", "Imported dictionary JSON", target=url_path)
        return self.json({"ok": True})


def async_register_views(hass: HomeAssistant) -> None:
    """Register all HTTP API views once."""
    for view_cls in (
        StateView,
        SettingsView,
        TargetsCollectionView,
        TargetItemView,
        TargetScanView,
        TargetTranslationsView,
        TargetBulkParseView,
        TargetAutoTranslateView,
        TargetSyncView,
        TargetExportImportView,
    ):
        hass.http.register_view(view_cls())
