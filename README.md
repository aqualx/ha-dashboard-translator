<p align="center">
  <img src="assets/icon.svg" alt="Dashboard Translator" width="128" />
</p>

# Dashboard Translator for Home Assistant

Native Home Assistant custom integration to automatically mirror and translate storage-mode Lovelace dashboards into one or more localized dashboards.

## Features

- **Works on all Home Assistant installs**: Supports Home Assistant OS, Container, Supervised, and Core with no add-on or external container required.
- **Real-Time Auto-Sync**: Listens to Home Assistant's `lovelace_updated` event and updates enabled target dashboards automatically whenever the source dashboard is saved (with configurable debounce).
- **Native Sidebar Panel & Integration Link**: Matches your Home Assistant light/dark theme, uses native HA admin authentication, can be hidden from the left sidebar in integration options, and is accessible via **Settings → Devices & Services → Dashboard Translator → 1 service → Visit** (or `/dashboard-translator`).
- **Dynamic Multi-Language Targets**: Loads languages directly from Home Assistant's translation metadata, auto-generates target URL paths and sidebar titles, creates missing storage-mode dashboards in HA automatically on sync, and filters translator-managed dashboards out of the source selector.
- **Manual Dictionary Editor**: Scans the source dashboard for all **UI Strings** (view titles, section headings, card titles, button names, badge names, tab labels) and **Unnamed Entities**, with search and `All / Missing / Translated` filters.
- **Bulk Copy & Paste Workflow**:
  - Copy missing or all items as an **LLM Prompt + JSON**, **JSON only**, or **Plain lines** (for Google Translate / DeepL).
  - Paste back JSON (including Markdown `` ```json `` code blocks), `Key = Value` / TSV, or line-by-line translations — auto-parses on paste with a live preview before applying.
- **Home Assistant AI Task Auto-Translate**: Uses Home Assistant's built-in `ai_task.generate_data` service (works with OpenAI, Google AI, Anthropic, Ollama, etc. already configured in HA — no separate API keys).
- **Automatic Navigation Rewriting**: Rewrites `/lovelace/...` (or your source slug) to `/<target-slug>/...`.
- **Backup, Cleanup & Service Call**: Export/import dictionaries as JSON, clear stored data from Settings, optionally delete stored dictionaries on uninstall, and trigger syncs from automations via `dashboard_translator.sync`.

## Installation (Home Assistant Marketplace / HACS)

1. Add this repository as a custom repository in Home Assistant Marketplace / HACS (Category: **Integration**): `https://github.com/aqualx/ha-dashboard-translator`
2. Install **Dashboard Translator** and restart Home Assistant.
3. Go to **Settings → Devices & Services → Add Integration → Dashboard Translator**.

### Manual Installation

1. Copy `custom_components/dashboard_translator/` into `<config>/custom_components/dashboard_translator/`.
2. Restart Home Assistant.
3. Go to **Settings → Devices & Services → Add Integration → Dashboard Translator**.

## Integration Options

Open **Settings → Devices & Services → Dashboard Translator → Configure** at any time to adjust:

| Option | Default | Description |
| :--- | :--- | :--- |
| **Show in sidebar** | `true` | Displays **Dashboard Translator** in the left sidebar. When disabled, open it anytime via **Settings → Devices & Services → Dashboard Translator → 1 service → Visit**, the link inside **Configure**, or `/dashboard-translator`. |
| **Sidebar title** | `Dashboard Translator` | Custom label shown in the left sidebar and device page. |
| **Enable auto-sync for new targets by default** | `true` | Automatically turns on real-time sync for newly added target dashboards. |
| **Auto-sync debounce (seconds)** | `2` | Delay after saving the source dashboard before syncing target dashboards (coalesces rapid UI edits). |
| **Delete stored dictionaries when removing integration** | `false` | When enabled, removes `/config/.storage/dashboard_translator` if you delete the integration. Your translated Lovelace dashboards in HA are never deleted. |

## Detailed Usage

### 1. Select the Source Dashboard
Open **Dashboard Translator** from the sidebar (or `/dashboard-translator`). In **1. Source Dashboard**, pick the master storage-mode dashboard you edit in the Home Assistant UI (typically **Overview**). Any dashboard already managed by Dashboard Translator is automatically excluded to prevent self-sync loops.

### 2. Add One or More Target Dashboards
Click **+ Add Target** in **2. Target Dashboards**:
1. Pick a **Language** from Home Assistant's full language list.
2. Choose **Create New in HA** (auto-fills a valid hyphenated URL path like `lovelace-es`, sidebar title like `Overview (ES)`, and inherits the source dashboard's **Admin only** access policy) or **Use Existing** to attach an existing storage-mode dashboard.
3. Leave **Auto-sync** checked if you want the target dashboard to update automatically every time you save the source dashboard.

When using **Create New in HA**, the target configuration (URL path, sidebar title, and admin access policy) is saved atomically, and the storage-mode dashboard is created automatically in Home Assistant the first time you click **🚀 Sync Dashboard**.

### 3. Translate Strings & Entity Names
Select a target card to open its translation workspace:
- **UI Strings tab**: Lists every view title, section heading, card title/name, button label, badge name, and tab label found in the source dashboard, along with **Used In** location tags.
- **Entity Names tab**: Lists entities that don't have an explicit `name` in the source dashboard (including bare entity IDs inside `entity-filter` cards), showing each entity's current friendly name and ID so you can localize them per language.
- Use the **All / Missing / Translated** filter and search box to focus on untranslated items.

You can translate using any combination of three workflows:

#### Option A: Inline Manual Editing
Type translations directly in the table. The **Saved ✓** button switches to **💾 Save Changes (N)** — click it (or click **🚀 Sync Dashboard**, which saves automatically first).

#### Option B: Bulk Copy & Paste (LLM / Google Translate / DeepL)
Click **📋 Copy / Paste Bulk**:
1. Choose **All (Strings + Entity Names)**, **UI Strings only**, or **Entity Names only**, select **Missing only** or **All items**, and pick a copy format:
   - **LLM Prompt + JSON** — ready to paste into ChatGPT, Gemini, Claude, etc.
   - **JSON only** — raw key/value JSON.
   - **Plain lines (Google/DeepL)** — one value per line for web translators.
2. Click **📋 Copy**, translate externally, and paste the result into the right-hand box.
3. The panel **auto-parses on paste** (supporting JSON, Markdown `` ```json `` fences, `Key = Value` / TSV, or ordered plain lines) and shows a live preview.
4. Click **Apply to Dictionary** to save immediately.

#### Option C: Home Assistant AI Task Auto-Translate
Click **✨ Auto-Translate Missing** to translate all missing UI strings and entity names using Home Assistant's native `ai_task.generate_data` service (works with any AI integration configured in HA — OpenAI, Google AI, Anthropic, Ollama, etc.):
- By default, it uses Home Assistant's default AI Task entity.
- To choose a specific `ai_task.*` entity, open **⚙ Settings** in the top-right corner.
- Returned translations populate the table for review before you click **💾 Save Changes**.

### 4. Sync, Backups & Automations
- **Manual Sync**: Click **🚀 Sync Dashboard** to translate and save the target dashboard live (no HA restart required). All internal `navigation_path` links (e.g., `/lovelace/lights`) are automatically rewritten to `/<target-slug>/lights`.
- **Automatic Sync**: Whenever you edit and save the source dashboard in the HA UI, all targets with **Auto-sync** enabled update automatically after the configured debounce delay.
- **Sync Log**: Open the **Sync Log** tab to inspect recent sync counts, missing string totals, or errors.
- **Backup / Share Dictionaries**: Use **⬇ Export JSON** and **⬆ Import JSON** to back up or transfer a target's dictionary. Stored data lives in `/config/.storage/dashboard_translator` and is included in standard Home Assistant backups.
- **Automation Service**: Trigger syncs from Home Assistant automations or scripts:

```yaml
action: dashboard_translator.sync
data:
  # Optional — omit to sync all configured targets
  target: lovelace-es
```

## Screenshots

### Overview & Dashboards Pipeline
Source dashboard selector and target dashboard cards with live sync status and Auto-sync toggles.

![Overview & Dashboards Pipeline](docs/screenshots/overview.png)

### Add Target Dashboard
Dynamic Home Assistant language picker with automatic URL path and sidebar title generation.

![Add Target Dashboard](docs/screenshots/add_target.png)

### Dictionary Editor (UI Strings & Entity Names)
Inline translation table with All / Missing / Translated filters, search, and "Used In" context tags.

![Dictionary Editor](docs/screenshots/dictionary.png)

### Bulk Copy & Paste Modal
One-click copy as LLM Prompt + JSON, JSON, or Plain lines, with automatic parsing and preview on paste.

![Bulk Copy & Paste Modal](docs/screenshots/bulk_translate.png)

### Settings & AI Task Selection
Choose a Home Assistant AI Task entity or clear all stored translator data.

![Settings](docs/screenshots/settings.png)

## Contributing UI Translations

To translate the **Dashboard Translator** UI itself into another language (e.g., `pl`, `uk`, `de`), add two JSON files using the English files as templates:

1. `custom_components/dashboard_translator/translations/<lang>.json` (from `translations/en.json`) — HA Setup & Configure dialogs.
2. `custom_components/dashboard_translator/frontend/locales/<lang>.json` (from `frontend/locales/en.json`) — Sidebar panel UI (automatically loaded based on `hass.language`, with automatic fallback to `en`).

## Development & Tests

```bash
pip install -e ".[dev]"
pytest -v
node --check custom_components/dashboard_translator/frontend/panel.js
```
