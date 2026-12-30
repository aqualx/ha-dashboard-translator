/* Dashboard Translator - Native Home Assistant Custom Sidebar Panel */

const API_BASE = "dashboard_translator";

const STYLES = `
:host {
  display: block;
  min-height: 100vh;
  background: var(--primary-background-color, #f4f6f9);
  color: var(--primary-text-color, #1c2430);
  font-family: var(--paper-font-body1_-_font-family, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif);
  line-height: 1.45;
  box-sizing: border-box;
}
*, *::before, *::after { box-sizing: border-box; }
[hidden] { display: none !important; }

.topbar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 12px 20px;
  background: var(--app-header-background-color, var(--card-background-color, #ffffff));
  color: var(--app-header-text-color, var(--primary-text-color, #1c2430));
  border-bottom: 1px solid var(--divider-color, #d9e0e8);
  position: sticky;
  top: 0;
  z-index: 10;
}
.topbar-left, .topbar-right { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }
.menu-btn {
  display: none;
  background: transparent;
  border: none;
  color: inherit;
  font-size: 1.4rem;
  cursor: pointer;
  padding: 4px 8px;
}
:host([narrow]) .menu-btn { display: inline-flex; }

h1 { margin: 0; font-size: 1.15rem; font-weight: 600; }
h2 { margin: 0; font-size: 1rem; font-weight: 600; }
h3 { margin: 0; font-size: 1.05rem; font-weight: 600; }
.subtitle { margin: 2px 0 0; font-size: 0.82rem; color: var(--secondary-text-color, #6b7280); }

.container {
  max-width: 1320px;
  margin: 18px auto;
  padding: 0 16px 48px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}
.card {
  background: var(--card-background-color, #ffffff);
  border: 1px solid var(--divider-color, #d9e0e8);
  border-radius: var(--ha-card-border-radius, 12px);
  padding: 16px;
}
.source-banner {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 12px 14px;
  margin-bottom: 14px;
  border-radius: 10px;
  background: var(--secondary-background-color, rgba(127, 127, 127, 0.08));
  border: 1px solid var(--divider-color, #d9e0e8);
}
.source-banner-info {
  display: flex;
  flex-direction: column;
  gap: 2px;
}
.source-banner-label {
  font-size: 0.78rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--primary-color, #03a9f4);
}
.source-banner-control {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}
.source-select {
  min-width: 240px;
  font-weight: 600;
}

.section-header, .workspace-header {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 12px;
}
.workspace-actions { display: flex; flex-wrap: wrap; gap: 8px; }

.targets-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
  gap: 12px;
}
.target-card {
  border: 1px solid var(--divider-color, #d9e0e8);
  border-radius: 10px;
  padding: 12px;
  background: var(--secondary-background-color, rgba(127, 127, 127, 0.08));
  cursor: pointer;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.target-card.active {
  border-color: var(--primary-color, #03a9f4);
  box-shadow: 0 0 0 1px var(--primary-color, #03a9f4);
}
.target-card-top, .target-card-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
}
.target-slug { font-weight: 600; font-size: 0.95rem; }
.target-meta { font-size: 0.8rem; color: var(--secondary-text-color, #6b7280); }

.pill {
  display: inline-flex;
  align-items: center;
  padding: 2px 9px;
  border-radius: 999px;
  font-size: 0.74rem;
  font-weight: 600;
  white-space: nowrap;
}
.pill-ok { background: rgba(46, 125, 50, 0.18); color: var(--success-color, #43a047); }
.pill-err { background: rgba(211, 47, 47, 0.18); color: var(--error-color, #ef5350); }
.pill-warn { background: rgba(237, 108, 2, 0.18); color: var(--warning-color, #ed6c02); }
.pill-muted { background: var(--secondary-background-color, rgba(127,127,127,0.14)); color: var(--secondary-text-color, #888); }

.btn {
  border: 1px solid transparent;
  border-radius: 8px;
  padding: 7px 13px;
  font-size: 0.84rem;
  font-weight: 600;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-family: inherit;
}
.btn:disabled { opacity: 0.55; cursor: not-allowed; }
.btn-sm { padding: 5px 10px; font-size: 0.8rem; }
.btn-primary { background: var(--primary-color, #03a9f4); color: var(--text-primary-color, #fff); }
.btn-accent { background: var(--success-color, #2e7d32); color: #fff; }
.btn-saved {
  background: rgba(46, 125, 50, 0.12);
  color: var(--success-color, #43a047);
  border-color: rgba(46, 125, 50, 0.3);
}
.btn-secondary {
  background: var(--secondary-background-color, rgba(127, 127, 127, 0.12));
  color: var(--primary-text-color, inherit);
  border-color: var(--divider-color, #d9e0e8);
}
.btn-ghost { background: transparent; color: var(--secondary-text-color, #6b7280); }
.btn-danger-text {
  background: transparent;
  color: var(--error-color, #e53935);
  border: none;
  padding: 2px 6px;
  font-size: 0.8rem;
  cursor: pointer;
}
.btn-icon {
  background: transparent;
  border: none;
  color: var(--secondary-text-color, #888);
  font-size: 1.1rem;
  cursor: pointer;
  padding: 4px 8px;
}

select, input[type="text"], input[type="url"], input[type="password"], input[type="search"], textarea {
  background: var(--card-background-color, #ffffff);
  color: var(--primary-text-color, #1c2430);
  border: 1px solid var(--divider-color, #d9e0e8);
  border-radius: 6px;
  padding: 7px 10px;
  font: inherit;
  font-size: 0.86rem;
}
select:focus, input:focus, textarea:focus {
  outline: 2px solid var(--primary-color, #03a9f4);
  outline-offset: -1px;
}

.tabs-bar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
  border-bottom: 1px solid var(--divider-color, #d9e0e8);
  padding-bottom: 8px;
  margin-bottom: 12px;
}
.tabs-spacer { flex: 1; }
.tab {
  background: transparent;
  border: none;
  padding: 7px 12px;
  border-radius: 6px;
  color: var(--secondary-text-color, #6b7280);
  font-weight: 600;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-family: inherit;
}
.tab.active {
  background: var(--secondary-background-color, rgba(127, 127, 127, 0.14));
  color: var(--primary-color, #03a9f4);
}
.count-badge {
  background: var(--divider-color, rgba(127, 127, 127, 0.25));
  color: var(--primary-text-color, inherit);
  font-size: 0.72rem;
  padding: 1px 7px;
  border-radius: 999px;
}

.filter-bar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  margin-bottom: 12px;
}
.segmented {
  display: inline-flex;
  background: var(--secondary-background-color, rgba(127, 127, 127, 0.12));
  border: 1px solid var(--divider-color, #d9e0e8);
  border-radius: 7px;
  padding: 2px;
}
.seg {
  border: none;
  background: transparent;
  color: var(--secondary-text-color, #6b7280);
  padding: 5px 12px;
  border-radius: 5px;
  font-size: 0.82rem;
  font-weight: 600;
  cursor: pointer;
  font-family: inherit;
}
.seg.active { background: var(--card-background-color, #fff); color: var(--primary-text-color, inherit); }
.search-input { min-width: 240px; flex: 1; max-width: 420px; }

.table-wrap {
  overflow-x: auto;
  border: 1px solid var(--divider-color, #d9e0e8);
  border-radius: 8px;
}
.dict-table { width: 100%; border-collapse: collapse; font-size: 0.87rem; }
.dict-table th, .dict-table td {
  padding: 8px 10px;
  border-bottom: 1px solid var(--divider-color, #d9e0e8);
  text-align: left;
  vertical-align: middle;
}
.dict-table th {
  background: var(--secondary-background-color, rgba(127, 127, 127, 0.1));
  font-weight: 600;
  font-size: 0.78rem;
  color: var(--secondary-text-color, #6b7280);
  text-transform: uppercase;
}
.dict-table tr:last-child td { border-bottom: none; }
.dict-table tr.missing td:first-child { border-left: 3px solid var(--warning-color, #ed6c02); }
.dict-input { width: 100%; }
.entity-sub {
  display: block;
  font-size: 0.75rem;
  color: var(--secondary-text-color, #6b7280);
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
}
.context-tags { display: flex; flex-wrap: wrap; gap: 4px; }
.ctx-tag {
  font-size: 0.72rem;
  background: var(--secondary-background-color, rgba(127, 127, 127, 0.14));
  color: var(--secondary-text-color, #6b7280);
  padding: 2px 6px;
  border-radius: 4px;
}

.logs-list { list-style: none; padding: 0; margin: 0; display: flex; flex-direction: column; gap: 6px; }
.log-item {
  display: flex;
  gap: 10px;
  font-size: 0.84rem;
  padding: 8px 10px;
  border-radius: 6px;
  background: var(--secondary-background-color, rgba(127, 127, 127, 0.1));
}
.log-time { color: var(--secondary-text-color, #6b7280); font-family: ui-monospace, monospace; white-space: nowrap; }
.log-error { border-left: 3px solid var(--error-color, #e53935); }

dialog.modal {
  border: none;
  padding: 0;
  background: transparent;
  max-width: 540px;
  width: calc(100% - 24px);
  color: var(--primary-text-color, inherit);
}
dialog.modal.modal-lg { max-width: 980px; }
dialog.modal::backdrop { background: rgba(0, 0, 0, 0.55); }
.modal-box {
  background: var(--card-background-color, #ffffff);
  border: 1px solid var(--divider-color, #d9e0e8);
  border-radius: 12px;
  padding: 18px;
  display: flex;
  flex-direction: column;
  gap: 14px;
}
.modal-header { display: flex; justify-content: space-between; align-items: center; }
.modal-footer {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
  padding-top: 8px;
  border-top: 1px solid var(--divider-color, #d9e0e8);
}
.form-stack { display: flex; flex-direction: column; gap: 10px; }
.field { display: flex; flex-direction: column; gap: 4px; font-size: 0.84rem; }
.checkbox-field { display: flex; align-items: center; gap: 8px; font-size: 0.85rem; cursor: pointer; }

.bulk-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
@media (max-width: 780px) { .bulk-grid { grid-template-columns: 1fr; } }
.bulk-pane { display: flex; flex-direction: column; gap: 8px; }
.pane-toolbar { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 6px; }
.pane-controls { display: flex; flex-wrap: wrap; gap: 6px; }
.code-area { width: 100%; font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 0.8rem; resize: vertical; }
.hint { margin: 0; font-size: 0.78rem; color: var(--secondary-text-color, #6b7280); }
.hint-inline { color: var(--success-color, #43a047); font-weight: 500; }
.preview-box {
  border: 1px solid var(--divider-color, #d9e0e8);
  border-radius: 6px;
  padding: 8px 10px;
  background: var(--secondary-background-color, rgba(127, 127, 127, 0.1));
  font-size: 0.82rem;
  max-height: 170px;
  overflow-y: auto;
}

.toast {
  position: fixed;
  bottom: 20px;
  right: 20px;
  background: #1c2430;
  color: #fff;
  padding: 10px 16px;
  border-radius: 8px;
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.35);
  font-size: 0.86rem;
  z-index: 1000;
}
.toast.error { background: var(--error-color, #d32f2f); }
`;

const TEMPLATE = `
<style>${STYLES}</style>
<header class="topbar">
  <div class="topbar-left">
    <button id="btnMenu" class="menu-btn" type="button" data-i18n-aria="open_menu" aria-label="Open menu">☰</button>
    <div>
      <h1 data-i18n="app_title">Dashboard Translator</h1>
      <p class="subtitle" data-i18n="app_subtitle">Mirror &amp; localize storage-mode Lovelace dashboards</p>
    </div>
  </div>
  <div class="topbar-right">
    <button id="btnSettings" class="btn btn-secondary" type="button" data-i18n="settings_btn">⚙ Settings</button>
  </div>
</header>

<main class="container">
  <section class="card" aria-label="Dashboards Pipeline">
    <div class="source-banner">
      <div class="source-banner-info">
        <span class="source-banner-label" data-i18n="source_step_label">1. Source Dashboard</span>
        <span class="subtitle" data-i18n="source_step_desc">Choose the master dashboard you edit in HA — its layout is translated into the target dashboards below.</span>
      </div>
      <div class="source-banner-control">
        <select id="sourceSelect" class="source-select" data-i18n-aria="source_select_aria" aria-label="Source dashboard"></select>
      </div>
    </div>

    <div class="section-header">
      <div>
        <h2 data-i18n="targets_step_title">2. Target Dashboards</h2>
        <p class="subtitle" data-i18n="targets_step_desc">Missing dashboards in Home Assistant are created automatically when you click Sync Dashboard.</p>
      </div>
      <button id="btnAddTarget" class="btn btn-primary btn-sm" type="button" data-i18n="add_target_btn">+ Add Target</button>
    </div>
    <div id="targetsList" class="targets-grid"></div>
  </section>

  <section id="workspaceSection" class="card" hidden>
    <div class="workspace-header">
      <div>
        <h2 id="activeTargetTitle"></h2>
        <p id="activeTargetMeta" class="subtitle"></p>
      </div>
      <div class="workspace-actions">
        <button id="btnScan" class="btn btn-secondary" type="button" data-i18n="scan_source">↻ Scan Source</button>
        <button id="btnBulk" class="btn btn-secondary" type="button" data-i18n="bulk_copy_paste">📋 Copy / Paste Bulk</button>
        <button id="btnAutoTranslate" class="btn btn-secondary" type="button" data-i18n="auto_translate_missing">✨ Auto-Translate Missing</button>
        <button id="btnSave" class="btn btn-saved" type="button" disabled data-i18n="saved">Saved ✓</button>
        <button id="btnSync" class="btn btn-accent" type="button" data-i18n="sync_dashboard">🚀 Sync Dashboard</button>
      </div>
    </div>

    <div class="tabs-bar" role="tablist">
      <button class="tab active" data-tab="strings" role="tab" aria-selected="true" type="button">
        <span data-i18n="tab_strings">UI Strings</span> <span id="badgeStrings" class="count-badge">0</span>
      </button>
      <button class="tab" data-tab="entities" role="tab" aria-selected="false" type="button">
        <span data-i18n="tab_entities">Entity Names</span> <span id="badgeEntities" class="count-badge">0</span>
      </button>
      <button class="tab" data-tab="logs" role="tab" aria-selected="false" type="button">
        <span data-i18n="tab_logs">Sync Log</span> <span id="badgeLogs" class="count-badge">0</span>
      </button>
      <div class="tabs-spacer"></div>
      <button id="btnExport" class="btn btn-ghost btn-sm" type="button" data-i18n="export_json">⬇ Export JSON</button>
      <label class="btn btn-ghost btn-sm">
        <span data-i18n="import_json">⬆ Import JSON</span>
        <input id="fileImport" type="file" accept="application/json" hidden />
      </label>
    </div>

    <div id="dictControls" class="filter-bar">
      <div class="segmented" role="group" aria-label="Filter items">
        <button class="seg active" data-filter="all" type="button" data-i18n="filter_all">All</button>
        <button class="seg" data-filter="missing" type="button" data-i18n="filter_missing">Missing</button>
        <button class="seg" data-filter="translated" type="button" data-i18n="filter_translated">Translated</button>
      </div>
      <input id="searchInput" class="search-input" type="search" data-i18n-placeholder="search_placeholder" placeholder="Search source, entity ID, or translation…" />
    </div>

    <div id="dictTableWrap" class="table-wrap">
      <table class="dict-table">
        <thead>
          <tr>
            <th id="colSourceHeader" style="width: 38%" data-i18n="col_source_text">Source Text</th>
            <th style="width: 40%" data-i18n="col_translation">Translation</th>
            <th style="width: 22%" data-i18n="col_used_in">Used In</th>
          </tr>
        </thead>
        <tbody id="dictTbody"></tbody>
      </table>
    </div>

    <div id="logsWrap" hidden>
      <ul id="logsList" class="logs-list"></ul>
    </div>
  </section>
</main>

<dialog id="bulkDialog" class="modal modal-lg">
  <form method="dialog" class="modal-box">
    <div class="modal-header">
      <h3 data-i18n="bulk_title">Bulk Copy &amp; Paste Translations</h3>
      <button class="btn-icon" value="close" data-i18n-aria="close" aria-label="Close" type="submit">✕</button>
    </div>
    <div class="bulk-grid">
      <div class="bulk-pane">
        <div class="pane-toolbar">
          <strong data-i18n="bulk_copy_heading">1. Copy values to Translator / LLM</strong>
          <div class="pane-controls">
            <select id="bulkTarget" aria-label="Target dictionary">
              <option value="both" data-i18n="bulk_target_both">All (Strings + Entity Names)</option>
              <option value="strings" data-i18n="bulk_target_strings">UI Strings only</option>
              <option value="entities" data-i18n="bulk_target_entities">Entity Names only</option>
            </select>
            <select id="bulkScope" aria-label="Items to copy">
              <option value="missing" data-i18n="bulk_scope_missing">Missing only</option>
              <option value="all" data-i18n="bulk_scope_all">All items</option>
            </select>
            <select id="bulkFormat" aria-label="Copy format">
              <option value="llm_prompt" data-i18n="bulk_format_llm">LLM Prompt + JSON</option>
              <option value="json" data-i18n="bulk_format_json">JSON only</option>
              <option value="lines" data-i18n="bulk_format_lines">Plain lines (Google/DeepL)</option>
            </select>
            <button id="btnBulkCopy" class="btn btn-primary btn-sm" type="button" data-i18n="bulk_copy_btn">📋 Copy</button>
          </div>
        </div>
        <textarea id="bulkExportText" class="code-area" readonly rows="12"></textarea>
        <p id="bulkExportHint" class="hint"></p>
      </div>
      <div class="bulk-pane">
        <div class="pane-toolbar">
          <strong data-i18n="bulk_paste_heading">2. Paste translated result back</strong>
          <button id="btnBulkPreview" class="btn btn-secondary btn-sm" type="button" data-i18n="bulk_reparse_btn">Re-parse</button>
        </div>
        <textarea id="bulkImportText" class="code-area" rows="12" data-i18n-placeholder="bulk_paste_placeholder" placeholder="Paste translated JSON (even with markdown fences), Key = Value, TSV, or plain lines in the same order — parses automatically..."></textarea>
        <div id="bulkPreviewBox" class="preview-box" hidden></div>
      </div>
    </div>
    <div class="modal-footer">
      <button class="btn btn-secondary" value="close" type="submit" data-i18n="cancel">Cancel</button>
      <button id="btnBulkApply" class="btn btn-primary" type="button" disabled data-i18n="bulk_apply_btn">Apply to Dictionary</button>
    </div>
  </form>
</dialog>

<dialog id="addTargetDialog" class="modal">
  <form id="addTargetForm" class="modal-box">
    <div class="modal-header">
      <h3 data-i18n="add_target_title">Add Target Dashboard</h3>
      <button class="btn-icon" id="btnCloseAddTarget" data-i18n-aria="close" aria-label="Close" type="button">✕</button>
    </div>
    <div class="form-stack">
      <div class="segmented" role="group" aria-label="Target creation mode">
        <button class="seg active" id="modeCreateNew" type="button" data-i18n="mode_create_new">Create New in HA</button>
        <button class="seg" id="modeUseExisting" type="button" data-i18n="mode_use_existing">Use Existing</button>
      </div>

      <label class="field">
        <span data-i18n="field_language">Language</span>
        <select id="targetLangSelect" required></select>
      </label>

      <div id="existingTargetFields" class="form-stack" hidden>
        <label class="field">
          <span data-i18n="field_existing_dashboard">Existing Storage Dashboard</span>
          <select id="targetDashboardSelect"></select>
        </label>
      </div>

      <div id="newTargetFields" class="form-stack">
        <label class="field">
          <span data-i18n="field_new_slug">New Dashboard URL Path (must include a hyphen)</span>
          <input id="newTargetSlug" type="text" placeholder="lovelace-es" />
        </label>
        <label class="field">
          <span data-i18n="field_sidebar_title">Sidebar Title</span>
          <input id="newTargetTitle" type="text" placeholder="Overview (ES)" />
        </label>
        <label class="checkbox-field">
          <input id="newTargetRequireAdmin" type="checkbox" checked />
          <span data-i18n="field_require_admin">Admin only (inherits source dashboard access policy)</span>
        </label>
      </div>

      <label class="checkbox-field">
        <input id="targetAutoSync" type="checkbox" checked />
        <span data-i18n="field_auto_sync">Auto-sync whenever source dashboard is saved</span>
      </label>
    </div>
    <div class="modal-footer">
      <button class="btn btn-secondary" id="btnCancelAddTarget" type="button" data-i18n="cancel">Cancel</button>
      <button class="btn btn-primary" type="submit" data-i18n="add_target_submit">Add Target</button>
    </div>
  </form>
</dialog>

<dialog id="settingsDialog" class="modal">
  <form id="settingsForm" class="modal-box">
    <div class="modal-header">
      <h3 data-i18n="settings_title">Translator Settings</h3>
      <button class="btn-icon" id="btnCloseSettings" data-i18n-aria="close" aria-label="Close" type="button">✕</button>
    </div>
    <div class="form-stack">
      <label class="field">
        <span data-i18n="field_ai_task_entity">Home Assistant AI Task Entity</span>
        <select id="setAiTaskEntity"></select>
      </label>
      <p class="hint" data-i18n="ai_task_hint">Used by Auto-Translate Missing via Home Assistant's built-in ai_task.generate_data service (works with OpenAI, Google AI, Anthropic, Ollama, etc. configured in HA).</p>
    </div>
    <div class="modal-footer" style="justify-content: space-between;">
      <button class="btn-danger-text" id="btnClearAllData" type="button" data-i18n="clear_all_data">🗑 Clear All Stored Data</button>
      <div style="display: flex; gap: 8px;">
        <button class="btn btn-secondary" id="btnCancelSettings" type="button" data-i18n="cancel">Cancel</button>
        <button class="btn btn-primary" type="submit" data-i18n="save_settings">Save Settings</button>
      </div>
    </div>
  </form>
</dialog>

<div id="toast" class="toast" role="status" aria-live="polite" hidden></div>
`;

function escapeHtml(str) {
  return String(str ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

async function fetchLocaleJson(code) {
  try {
    const url = new URL(`./locales/${encodeURIComponent(code)}.json`, import.meta.url);
    const res = await fetch(url);
    if (!res.ok) return null;
    return await res.json();
  } catch {
    return null;
  }
}

class DashboardTranslatorPanel extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._hass = null;
    this._initialized = false;
    this._loadedLang = null;
    this._i18n = {};
    this._toastTimer = null;
    this._bulkParseTimer = null;
    this._addTargetMode = "new";
    this._state = {
      dashboards: [],
      aiTaskEntities: [],
      serverState: null,
      activeTarget: null,
      activeTab: "strings",
      filter: "all",
      search: "",
      scan: null,
      dirtyStrings: {},
      dirtyEntities: {},
      bulkExpectedKeys: [],
      bulkParsedPairs: null,
    };
  }

  set hass(hass) {
    this._hass = hass;
    const lang = (hass?.language || "en").toLowerCase();
    if (!this._initialized) {
      this._initialized = true;
      this.shadowRoot.innerHTML = TEMPLATE;
      this._bindEvents();
      this._loadLocale(lang).then(() => this._loadState());
    } else if (lang !== this._loadedLang) {
      this._loadLocale(lang).then(() => this._rerenderAll());
    }
  }

  set narrow(val) {
    this.toggleAttribute("narrow", Boolean(val));
  }

  $(id) {
    return this.shadowRoot.getElementById(id);
  }

  async _loadLocale(lang) {
    this._loadedLang = lang;
    const base = (await fetchLocaleJson("en")) || {};
    let overlay = null;
    if (lang && lang !== "en") {
      overlay = await fetchLocaleJson(lang);
      if (!overlay && lang.includes("-")) {
        overlay = await fetchLocaleJson(lang.split("-")[0]);
      }
    }
    this._i18n = { ...base, ...(overlay || {}) };
    this._applyI18n();
  }

  _t(key, vars = {}) {
    let text = this._i18n[key] ?? key;
    for (const [k, v] of Object.entries(vars)) {
      text = text.replaceAll(`{${k}}`, String(v ?? ""));
    }
    return text;
  }

  _applyI18n() {
    this.shadowRoot.querySelectorAll("[data-i18n]").forEach((el) => {
      const k = el.getAttribute("data-i18n");
      if (this._i18n[k]) el.textContent = this._i18n[k];
    });
    this.shadowRoot.querySelectorAll("[data-i18n-placeholder]").forEach((el) => {
      const k = el.getAttribute("data-i18n-placeholder");
      if (this._i18n[k]) el.setAttribute("placeholder", this._i18n[k]);
    });
    this.shadowRoot.querySelectorAll("[data-i18n-aria]").forEach((el) => {
      const k = el.getAttribute("data-i18n-aria");
      if (this._i18n[k]) el.setAttribute("aria-label", this._i18n[k]);
    });
    this._updateSaveBtn();
  }

  _rerenderAll() {
    if (!this._state.serverState) return;
    this._renderHeader();
    this._renderTargets();
    if (this._state.activeTarget) {
      this._renderActiveTargetHeader();
      this._renderTable();
      this._renderLogs();
    }
  }

  _toast(msg, isError = false) {
    const el = this.$("toast");
    el.textContent = msg;
    el.className = isError ? "toast error" : "toast";
    el.hidden = false;
    clearTimeout(this._toastTimer);
    this._toastTimer = setTimeout(() => {
      el.hidden = true;
    }, 4000);
  }

  async _api(method, subpath, body) {
    const url = `${API_BASE}${subpath}`;
    try {
      return await this._hass.callApi(method, url, body);
    } catch (err) {
      const msg = err?.body?.error || err?.message || `API error (${err?.status_code || "unknown"})`;
      throw new Error(msg);
    }
  }

  _dashboardExistsInHA(urlPath) {
    return this._state.dashboards.some((d) => d.url_path === urlPath);
  }

  _sourceRequireAdmin() {
    const sourceSlug = this._state.serverState?.source_url_path || "";
    const sourceDash = this._state.dashboards.find((d) =>
      sourceSlug ? d.url_path === sourceSlug : Boolean(d.is_default)
    );
    if (!sourceDash) return true;
    return Boolean(sourceDash.require_admin);
  }

  async _ensureDashboardInHA(urlPath, title, requireAdmin) {
    if (this._dashboardExistsInHA(urlPath)) return false;
    const safeSlug = urlPath.includes("-") ? urlPath : `dashboard-${urlPath}`;
    const adminOnly = typeof requireAdmin === "boolean" ? requireAdmin : this._sourceRequireAdmin();
    await this._hass.callWS({
      type: "lovelace/dashboards/create",
      url_path: safeSlug,
      title: title || urlPath,
      icon: "mdi:view-dashboard",
      show_in_sidebar: true,
      require_admin: adminOnly,
      mode: "storage",
    });
    return true;
  }

  _hasUnsaved() {
    return (
      Object.keys(this._state.dirtyStrings).length > 0 ||
      Object.keys(this._state.dirtyEntities).length > 0
    );
  }

  _updateSaveBtn() {
    const btn = this.$("btnSave");
    if (!btn) return;
    const count =
      Object.keys(this._state.dirtyStrings).length +
      Object.keys(this._state.dirtyEntities).length;
    if (count > 0) {
      btn.disabled = false;
      btn.className = "btn btn-primary";
      btn.textContent = this._t("save_changes", { count });
    } else {
      btn.disabled = true;
      btn.className = "btn btn-saved";
      btn.textContent = this._t("saved");
    }
  }

  async _loadState() {
    try {
      const data = await this._api("GET", "/state");
      this._state.dashboards = data.dashboards || [];
      this._state.aiTaskEntities = data.ai_task_entities || [];
      this._state.serverState = data.state;

      this._renderHeader();
      this._renderTargets();

      const targets = this._state.serverState.targets || [];
      if (!this._state.activeTarget && targets.length > 0) {
        this._state.activeTarget = targets[0].url_path;
      } else if (
        this._state.activeTarget &&
        !targets.some((t) => t.url_path === this._state.activeTarget)
      ) {
        this._state.activeTarget = targets[0]?.url_path || null;
      }

      if (this._state.activeTarget) {
        this.$("workspaceSection").hidden = false;
        this._renderActiveTargetHeader();
        this._renderLogs();
        if (!this._state.scan) {
          await this._scanActiveTarget();
        }
      } else {
        this.$("workspaceSection").hidden = true;
      }
    } catch (err) {
      this._toast(err.message, true);
    }
  }

  _renderHeader() {
    const sel = this.$("sourceSelect");
    const currentSource = this._state.serverState?.source_url_path || "";
    const targetSlugs = new Set((this._state.serverState?.targets || []).map((t) => t.url_path));
    sel.innerHTML = "";
    const allDashboards =
      this._state.dashboards.length > 0
        ? this._state.dashboards
        : [{ url_path: null, title: this._t("overview_default") }];
    const list = allDashboards.filter((d) => {
      const val = d.url_path || "";
      if (d.managed_by_translator || targetSlugs.has(d.url_path)) {
        return val === currentSource && val !== "";
      }
      return true;
    });
    for (const d of list) {
      const opt = document.createElement("option");
      opt.value = d.url_path || "";
      opt.textContent = d.url_path ? `${d.title} (${d.url_path})` : d.title;
      if (opt.value === currentSource) opt.selected = true;
      sel.appendChild(opt);
    }
  }

  _renderTargets() {
    const container = this.$("targetsList");
    const targets = this._state.serverState?.targets || [];
    if (targets.length === 0) {
      container.innerHTML = `<p class="subtitle">${escapeHtml(this._t("no_targets"))}</p>`;
      return;
    }

    container.innerHTML = targets
      .map((t) => {
        const isActive = t.url_path === this._state.activeTarget;
        const exists = this._dashboardExistsInHA(t.url_path);
        const statusPill = !exists
          ? `<span class="pill pill-warn">${escapeHtml(this._t("status_will_create"))}</span>`
          : t.last_status === "ok"
          ? `<span class="pill pill-ok">${escapeHtml(this._t("status_synced"))}</span>`
          : t.last_status === "error"
          ? `<span class="pill pill-err">${escapeHtml(this._t("status_error"))}</span>`
          : `<span class="pill pill-muted">${escapeHtml(this._t("status_not_synced"))}</span>`;
        const meta =
          this._t("target_meta_counts", {
            language_name: t.language_name,
            language: t.language,
            strings: t.translation_count,
            entities: t.entity_name_count,
          }) +
          (t.last_untranslated_count > 0
            ? this._t("target_meta_missing", { count: t.last_untranslated_count })
            : "");
        return `
          <div class="target-card ${isActive ? "active" : ""}" data-target="${escapeHtml(t.url_path)}">
            <div class="target-card-top">
              <span class="target-slug">${escapeHtml(t.url_path)}</span>
              ${statusPill}
            </div>
            <div class="target-meta">${escapeHtml(meta)}</div>
            <div class="target-card-footer">
              <label class="checkbox-field" data-stop="1">
                <input type="checkbox" class="chk-autosync" data-target="${escapeHtml(t.url_path)}" ${t.auto_sync ? "checked" : ""} />
                <span>${escapeHtml(this._t("auto_sync"))}</span>
              </label>
              <button class="btn-danger-text btn-del-target" data-target="${escapeHtml(t.url_path)}" type="button">${escapeHtml(this._t("remove"))}</button>
            </div>
          </div>
        `;
      })
      .join("");

    container.querySelectorAll("[data-stop]").forEach((el) => {
      el.addEventListener("click", (e) => e.stopPropagation());
    });

    container.querySelectorAll(".target-card").forEach((card) => {
      card.addEventListener("click", async () => {
        const slug = card.dataset.target;
        if (slug === this._state.activeTarget) return;
        if (this._hasUnsaved() && !confirm(this._t("confirm_discard_edits"))) return;
        this._state.activeTarget = slug;
        this._state.scan = null;
        this._state.dirtyStrings = {};
        this._state.dirtyEntities = {};
        this._updateSaveBtn();
        this._renderTargets();
        this._renderActiveTargetHeader();
        this._renderLogs();
        await this._scanActiveTarget();
      });
    });

    container.querySelectorAll(".chk-autosync").forEach((chk) => {
      chk.addEventListener("change", async () => {
        const slug = chk.dataset.target;
        try {
          const res = await this._api("PATCH", `/targets/${encodeURIComponent(slug)}`, {
            auto_sync: chk.checked,
          });
          this._state.serverState = res.state;
          this._toast(
            this._t(chk.checked ? "toast_autosync_on" : "toast_autosync_off", { slug })
          );
        } catch (err) {
          chk.checked = !chk.checked;
          this._toast(err.message, true);
        }
      });
    });

    container.querySelectorAll(".btn-del-target").forEach((btn) => {
      btn.addEventListener("click", async (e) => {
        e.stopPropagation();
        const slug = btn.dataset.target;
        if (!confirm(this._t("confirm_remove_target", { slug }))) return;
        try {
          await this._api("DELETE", `/targets/${encodeURIComponent(slug)}`);
          this._state.scan = null;
          await this._loadState();
          this._toast(this._t("toast_removed", { slug }));
        } catch (err) {
          this._toast(err.message, true);
        }
      });
    });
  }

  _renderActiveTargetHeader() {
    const t = (this._state.serverState?.targets || []).find(
      (x) => x.url_path === this._state.activeTarget
    );
    if (!t) return;
    this.$("activeTargetTitle").textContent = `${t.url_path} — ${t.language_name} (${t.language})`;
    const exists = this._dashboardExistsInHA(t.url_path);
    const existsNote = exists ? "" : this._t("meta_not_in_ha");
    const lastSync = t.last_sync
      ? this._t("meta_last_sync", { time: t.last_sync })
      : this._t("meta_never_synced");
    const errNote = t.last_error ? this._t("meta_last_error", { error: t.last_error }) : "";
    this.$("activeTargetMeta").textContent = existsNote + lastSync + errNote;
  }

  async _scanActiveTarget() {
    if (!this._state.activeTarget) return;
    this.$("btnScan").disabled = true;
    this.$("btnScan").textContent = this._t("scanning");
    try {
      const data = await this._api(
        "GET",
        `/targets/${encodeURIComponent(this._state.activeTarget)}/scan`
      );
      this._state.scan = data;
      this._state.dirtyStrings = {};
      this._state.dirtyEntities = {};
      this._updateSaveBtn();
      this._renderBadges();
      this._renderTable();
    } catch (err) {
      this._toast(this._t("toast_scan_failed", { error: err.message }), true);
    } finally {
      this.$("btnScan").disabled = false;
      this.$("btnScan").textContent = this._t("scan_source");
    }
  }

  _renderBadges() {
    const stats = this._state.scan?.stats;
    if (stats) {
      this.$("badgeStrings").textContent = `${stats.strings_translated}/${stats.strings_total}`;
      this.$("badgeEntities").textContent = `${stats.entities_translated}/${stats.entities_total}`;
    }
    this.$("badgeLogs").textContent = String((this._state.serverState?.logs || []).length);
  }

  _getCurrentItems() {
    if (!this._state.scan) return [];
    const isStrings = this._state.activeTab === "strings";
    const list = isStrings ? this._state.scan.strings : this._state.scan.entities;
    const dirty = isStrings ? this._state.dirtyStrings : this._state.dirtyEntities;
    const q = this._state.search.trim().toLowerCase();

    return list
      .map((item) => {
        const key = isStrings ? item.source : item.entity_id;
        const currentVal = key in dirty ? dirty[key] : item.translation || "";
        const fallbackVal = isStrings ? "" : item.fallback_translation || "";
        return {
          ...item,
          _key: key,
          _val: currentVal,
          _fallback: fallbackVal,
          _translated: Boolean(currentVal.trim() || fallbackVal.trim()),
        };
      })
      .filter((item) => {
        if (this._state.filter === "missing" && item._translated) return false;
        if (this._state.filter === "translated" && !item._translated) return false;
        if (!q) return true;
        return (
          item._key.toLowerCase().includes(q) ||
          item._val.toLowerCase().includes(q) ||
          item._fallback.toLowerCase().includes(q) ||
          (item.friendly_name || "").toLowerCase().includes(q)
        );
      });
  }

  _renderTable() {
    const isLogs = this._state.activeTab === "logs";
    this.$("dictControls").hidden = isLogs;
    this.$("dictTableWrap").hidden = isLogs;
    this.$("logsWrap").hidden = !isLogs;
    if (isLogs) {
      this._renderLogs();
      return;
    }

    const isStrings = this._state.activeTab === "strings";
    this.$("colSourceHeader").textContent = this._t(isStrings ? "col_source_text" : "col_entity");
    const rows = this._getCurrentItems();
    const tbody = this.$("dictTbody");
    if (!this._state.scan) {
      tbody.innerHTML = `<tr><td colspan="3" class="subtitle">${escapeHtml(this._t("table_prompt_scan"))}</td></tr>`;
      return;
    }
    if (rows.length === 0) {
      tbody.innerHTML = `<tr><td colspan="3" class="subtitle">${escapeHtml(this._t("table_empty"))}</td></tr>`;
      return;
    }

    const defaultPlaceholder = this._t("enter_translation");
    tbody.innerHTML = rows
      .map((item) => {
        const srcCell = isStrings
          ? `<strong>${escapeHtml(item.source)}</strong>`
          : `<strong>${escapeHtml(item.friendly_name || item.entity_id)}</strong><span class="entity-sub">${escapeHtml(item.entity_id)}</span>`;
        const ctxHtml = (item.contexts || [])
          .map((c) => `<span class="ctx-tag">${escapeHtml(c)}</span>`)
          .join("");
        const rowPlaceholder =
          !isStrings && item._fallback
            ? this._t("inherited_translation", { value: item._fallback })
            : defaultPlaceholder;
        return `
          <tr class="${item._translated ? "" : "missing"}">
            <td>${srcCell}</td>
            <td>
              <input type="text" class="dict-input" data-key="${escapeHtml(item._key)}" data-fallback="${escapeHtml(item._fallback)}" value="${escapeHtml(item._val)}" placeholder="${escapeHtml(rowPlaceholder)}" />
            </td>
            <td><div class="context-tags">${ctxHtml}</div></td>
          </tr>
        `;
      })
      .join("");

    tbody.querySelectorAll(".dict-input").forEach((inp) => {
      inp.addEventListener("input", () => {
        const key = inp.dataset.key;
        if (isStrings) {
          this._state.dirtyStrings[key] = inp.value;
        } else {
          this._state.dirtyEntities[key] = inp.value;
        }
        const hasFallback = Boolean((inp.dataset.fallback || "").trim());
        inp.closest("tr").classList.toggle("missing", !inp.value.trim() && !hasFallback);
        this._updateSaveBtn();
      });
    });
  }

  _renderLogs() {
    const logs = this._state.serverState?.logs || [];
    this.$("badgeLogs").textContent = String(logs.length);
    const ul = this.$("logsList");
    if (logs.length === 0) {
      ul.innerHTML = `<li class="subtitle">${escapeHtml(this._t("logs_empty"))}</li>`;
      return;
    }
    ul.innerHTML = logs
      .map(
        (l) => `
        <li class="log-item ${l.level === "error" ? "log-error" : ""}">
          <span class="log-time">${escapeHtml(l.timestamp)}</span>
          <span>${l.target ? `<strong>[${escapeHtml(l.target)}]</strong> ` : ""}${escapeHtml(l.message)}</span>
        </li>`
      )
      .join("");
  }

  async _saveDictionary() {
    if (!this._state.activeTarget || !this._hasUnsaved()) return true;
    this.$("btnSave").disabled = true;
    try {
      await this._api(
        "POST",
        `/targets/${encodeURIComponent(this._state.activeTarget)}/translations`,
        {
          translations: this._state.dirtyStrings,
          entity_names: this._state.dirtyEntities,
        }
      );
      this._toast(this._t("toast_saved"));
      await this._scanActiveTarget();
      await this._loadState();
      return true;
    } catch (err) {
      this._toast(this._t("toast_save_failed", { error: err.message }), true);
      this._updateSaveBtn();
      return false;
    }
  }

  async _syncDashboard() {
    if (!this._state.activeTarget) return;
    const slug = this._state.activeTarget;
    const target = (this._state.serverState?.targets || []).find((t) => t.url_path === slug);

    if (this._hasUnsaved()) {
      const saved = await this._saveDictionary();
      if (!saved) return;
    }
    this.$("btnSync").disabled = true;
    this.$("btnSync").textContent = this._t("syncing");
    try {
      let created = false;
      if (!this._dashboardExistsInHA(slug)) {
        this.$("btnSync").textContent = this._t("creating_dashboard");
        const defaultTitle =
          target?.sidebar_title ||
          (target ? `Overview (${(target.language || "").toUpperCase()})` : slug);
        const requireAdmin =
          typeof target?.require_admin === "boolean"
            ? target.require_admin
            : this._sourceRequireAdmin();
        created = await this._ensureDashboardInHA(slug, defaultTitle, requireAdmin);
      }

      const res = await this._api("POST", `/targets/${encodeURIComponent(slug)}/sync`);
      const r = res.report;
      const missingCount = r.total_missing_count ?? r.untranslated_count;
      this._toast(
        this._t(created ? "toast_created_synced" : "toast_synced", {
          slug,
          strings: r.translated_hits,
          entities: r.entity_hits,
          missing: missingCount,
        })
      );
      await this._loadState();
    } catch (err) {
      this._toast(this._t("toast_sync_failed", { error: err.message }), true);
    } finally {
      this.$("btnSync").disabled = false;
      this.$("btnSync").textContent = this._t("sync_dashboard");
    }
  }

  _buildBulkExport() {
    if (!this._state.scan) return;
    const bulkTarget = this.$("bulkTarget").value;
    const scope = this.$("bulkScope").value;
    const fmt = this.$("bulkFormat").value;
    const target = (this._state.serverState?.targets || []).find(
      (t) => t.url_path === this._state.activeTarget
    );
    const langName = target?.language_name || "target language";

    const includeStrings = bulkTarget === "both" || bulkTarget === "strings";
    const includeEntities = bulkTarget === "both" || bulkTarget === "entities";

    const filteredStrings = includeStrings
      ? (this._state.scan.strings || []).filter((item) => {
          const val =
            item.source in this._state.dirtyStrings
              ? this._state.dirtyStrings[item.source]
              : item.translation || "";
          return scope === "all" ? true : !val.trim();
        })
      : [];

    const filteredEntities = includeEntities
      ? (this._state.scan.entities || []).filter((item) => {
          const val =
            item.entity_id in this._state.dirtyEntities
              ? this._state.dirtyEntities[item.entity_id]
              : item.translation || "";
          const hasFallback = Boolean((item.fallback_translation || "").trim());
          return scope === "all" ? true : !val.trim() && !hasFallback;
        })
      : [];

    this._state.bulkExpectedKeys = [
      ...filteredStrings.map((item) => item.source),
      ...filteredEntities.map((item) => item.entity_id),
    ];

    const obj = {};
    for (const item of filteredStrings) {
      obj[item.source] = item.source;
    }
    for (const item of filteredEntities) {
      obj[item.entity_id] = item.friendly_name || item.entity_id;
    }

    let output = "";
    if (fmt === "json") {
      output = JSON.stringify(obj, null, 2);
    } else if (fmt === "llm_prompt") {
      output =
        `Translate the JSON values below into concise, natural ${langName} for a Home Assistant smart-home dashboard.\n` +
        `Keep all JSON keys exact and unchanged. Return ONLY a valid JSON object.\n\n` +
        "```json\n" +
        JSON.stringify(obj, null, 2) +
        "\n```";
    } else {
      output = Object.values(obj).join("\n");
    }

    this.$("bulkExportText").value = output;
    if (bulkTarget === "both") {
      this.$("bulkExportHint").textContent = this._t("bulk_ready_both", {
        strings: filteredStrings.length,
        entities: filteredEntities.length,
      });
    } else {
      this.$("bulkExportHint").textContent = this._t(
        bulkTarget === "strings" ? "bulk_ready_strings" : "bulk_ready_entities",
        { count: bulkTarget === "strings" ? filteredStrings.length : filteredEntities.length }
      );
    }
  }

  _openBulkDialog() {
    if (!this._state.scan) {
      this._toast(this._t("toast_scan_first"), true);
      return;
    }
    this.$("bulkTarget").value = "both";
    this.$("bulkImportText").value = "";
    this.$("bulkPreviewBox").hidden = true;
    this.$("btnBulkApply").disabled = true;
    this._state.bulkParsedPairs = null;
    this._buildBulkExport();
    this.$("bulkDialog").showModal();
  }

  _scheduleBulkParse() {
    clearTimeout(this._bulkParseTimer);
    const text = this.$("bulkImportText").value;
    if (!text.trim()) {
      this.$("bulkPreviewBox").hidden = true;
      this.$("btnBulkApply").disabled = true;
      this._state.bulkParsedPairs = null;
      return;
    }
    this._bulkParseTimer = setTimeout(() => {
      this._previewBulkPaste(true);
    }, 200);
  }

  async _previewBulkPaste(silentEmpty = false) {
    const text = this.$("bulkImportText").value;
    if (!text.trim()) {
      if (!silentEmpty) this._toast(this._t("toast_paste_first"), true);
      return;
    }
    try {
      const res = await this._api(
        "POST",
        `/targets/${encodeURIComponent(this._state.activeTarget)}/bulk-parse`,
        { text, expected_keys: this._state.bulkExpectedKeys }
      );
      this._state.bulkParsedPairs = res.pairs || {};
      const keys = Object.keys(this._state.bulkParsedPairs);
      const box = this.$("bulkPreviewBox");
      box.hidden = false;
      const warningsHtml = (res.warnings || [])
        .map((w) => `<div style="color: var(--warning-color, #ed6c02)">⚠ ${escapeHtml(w)}</div>`)
        .join("");
      const sampleHtml = keys
        .slice(0, 8)
        .map(
          (k) =>
            `<div><code>${escapeHtml(k)}</code> → <strong>${escapeHtml(this._state.bulkParsedPairs[k])}</strong></div>`
        )
        .join("");
      const more =
        keys.length > 8
          ? `<div class="hint">${escapeHtml(this._t("bulk_and_more", { count: keys.length - 8 }))}</div>`
          : "";
      box.innerHTML =
        `<div>${escapeHtml(this._t("bulk_detected", { format: res.format, count: keys.length }))}</div>` +
        warningsHtml +
        sampleHtml +
        more;
      this.$("btnBulkApply").disabled = keys.length === 0;
    } catch (err) {
      if (!silentEmpty) this._toast(err.message, true);
    }
  }

  async _applyBulkPaste() {
    if (!this._state.bulkParsedPairs || !this._state.activeTarget) return;
    const bulkTarget = this.$("bulkTarget").value;
    let payload = {};
    if (bulkTarget === "strings") {
      payload = { translations: this._state.bulkParsedPairs };
    } else if (bulkTarget === "entities") {
      payload = { entity_names: this._state.bulkParsedPairs };
    } else {
      const knownEntities = new Set(
        (this._state.scan?.entities || []).map((e) => e.entity_id)
      );
      const translations = {};
      const entityNames = {};
      for (const [k, v] of Object.entries(this._state.bulkParsedPairs)) {
        if (knownEntities.has(k)) {
          entityNames[k] = v;
        } else {
          translations[k] = v;
        }
      }
      if (Object.keys(translations).length > 0) payload.translations = translations;
      if (Object.keys(entityNames).length > 0) payload.entity_names = entityNames;
    }
    try {
      await this._api(
        "POST",
        `/targets/${encodeURIComponent(this._state.activeTarget)}/translations`,
        payload
      );
      this.$("bulkDialog").close();
      this._toast(
        this._t("toast_bulk_applied", { count: Object.keys(this._state.bulkParsedPairs).length })
      );
      await this._scanActiveTarget();
      await this._loadState();
    } catch (err) {
      this._toast(err.message, true);
    }
  }

  async _runAutoTranslate() {
    if (!this._state.scan || !this._state.activeTarget) return;

    const missingStrings = {};
    for (const item of this._state.scan.strings || []) {
      const val =
        item.source in this._state.dirtyStrings
          ? this._state.dirtyStrings[item.source]
          : item.translation || "";
      if (!val.trim()) {
        missingStrings[item.source] = item.source;
      }
    }

    const missingEntities = {};
    for (const item of this._state.scan.entities || []) {
      const val =
        item.entity_id in this._state.dirtyEntities
          ? this._state.dirtyEntities[item.entity_id]
          : item.translation || "";
      const hasFallback = Boolean((item.fallback_translation || "").trim());
      if (!val.trim() && !hasFallback) {
        missingEntities[item.entity_id] = item.friendly_name || item.entity_id;
      }
    }

    const strCount = Object.keys(missingStrings).length;
    const entCount = Object.keys(missingEntities).length;
    const count = strCount + entCount;
    if (count === 0) {
      this._toast(this._t("toast_no_missing_any"));
      return;
    }
    const confirmMsg =
      strCount > 0 && entCount > 0
        ? this._t("confirm_auto_translate_both", { strings: strCount, entities: entCount })
        : this._t("confirm_auto_translate", { count });
    if (!confirm(confirmMsg)) return;

    this.$("btnAutoTranslate").disabled = true;
    this.$("btnAutoTranslate").textContent = this._t("translating_count", { count });
    try {
      const res = await this._api(
        "POST",
        `/targets/${encodeURIComponent(this._state.activeTarget)}/auto-translate`,
        { items: { ...missingStrings, ...missingEntities } }
      );
      const translated = res.translations || {};
      for (const [k, v] of Object.entries(translated)) {
        if (k in missingEntities) {
          this._state.dirtyEntities[k] = v;
        } else if (k in missingStrings) {
          this._state.dirtyStrings[k] = v;
        }
      }
      this._renderTable();
      this._updateSaveBtn();
      this._toast(
        this._t("toast_auto_translated", { count: Object.keys(translated).length })
      );
    } catch (err) {
      this._toast(err.message, true);
    } finally {
      this.$("btnAutoTranslate").disabled = false;
      this.$("btnAutoTranslate").textContent = this._t("auto_translate_missing");
    }
  }

  _openSettingsDialog() {
    const aiSel = this.$("setAiTaskEntity");
    aiSel.innerHTML = "";
    const defOpt = document.createElement("option");
    defOpt.value = "";
    defOpt.textContent = this._t("ai_task_default");
    aiSel.appendChild(defOpt);
    for (const ent of this._state.aiTaskEntities || []) {
      const opt = document.createElement("option");
      opt.value = ent.entity_id;
      opt.textContent = `${ent.friendly_name} (${ent.entity_id})`;
      aiSel.appendChild(opt);
    }
    aiSel.value = this._state.serverState?.ai_task_entity_id || "";
    this.$("settingsDialog").showModal();
  }

  _setAddTargetMode(mode) {
    this._addTargetMode = mode;
    this.$("modeCreateNew").classList.toggle("active", mode === "new");
    this.$("modeUseExisting").classList.toggle("active", mode === "existing");
    this.$("newTargetFields").hidden = mode !== "new";
    this.$("existingTargetFields").hidden = mode !== "existing";
  }

  _getAvailableLanguages() {
    const meta = this._hass?.translationMetadata?.translations || {};
    let displayNames = null;
    try {
      displayNames = new Intl.DisplayNames(["en"], { type: "language" });
    } catch {
      displayNames = null;
    }
    const langs = Object.entries(meta).map(([code, info]) => {
      const nativeName = info?.nativeName || code;
      let englishName = nativeName;
      if (displayNames) {
        try {
          englishName = displayNames.of(code) || nativeName;
        } catch {
          englishName = nativeName;
        }
      }
      return { code, nativeName, englishName };
    });
    langs.sort((a, b) => a.englishName.localeCompare(b.englishName));
    return langs;
  }

  _autofillNewTargetFields() {
    const langSel = this.$("targetLangSelect");
    const code = langSel.value;
    if (!code) return;
    const sourceSlug = this._state.serverState?.source_url_path || "lovelace";
    const safeCode = code.toLowerCase().replace(/[^a-z0-9-]/g, "-");
    const sourceDash = this._state.dashboards.find(
      (d) => (d.url_path || "lovelace") === sourceSlug
    );
    const baseTitle = (sourceDash?.title || "Overview").replace(/\s*\(Default\)$/i, "");
    this.$("newTargetSlug").value = `${sourceSlug}-${safeCode}`;
    this.$("newTargetTitle").value = `${baseTitle} (${code.toUpperCase()})`;
  }

  _openAddTargetDialog() {
    const langSel = this.$("targetLangSelect");
    const usedLangs = new Set(
      (this._state.serverState?.targets || []).map((t) => (t.language || "").toLowerCase())
    );
    const langs = this._getAvailableLanguages();
    langSel.innerHTML = "";
    for (const l of langs) {
      const opt = document.createElement("option");
      opt.value = l.code;
      opt.dataset.name = l.englishName;
      const suffix = usedLangs.has(l.code.toLowerCase()) ? this._t("lang_added_suffix") : "";
      opt.textContent =
        l.nativeName !== l.englishName
          ? `${l.englishName} — ${l.nativeName} (${l.code})${suffix}`
          : `${l.englishName} (${l.code})${suffix}`;
      langSel.appendChild(opt);
    }
    const haLang = this._hass?.language || "en";
    const preferred =
      langs.find((l) => l.code === haLang && !usedLangs.has(l.code.toLowerCase())) ||
      langs.find((l) => !usedLangs.has(l.code.toLowerCase())) ||
      langs[0];
    if (preferred) langSel.value = preferred.code;

    const sel = this.$("targetDashboardSelect");
    sel.innerHTML = "";
    const existing = new Set((this._state.serverState?.targets || []).map((t) => t.url_path));
    const currentSource = this._state.serverState?.source_url_path || "";
    const candidates = this._state.dashboards.filter(
      (d) =>
        !d.is_default &&
        d.writable &&
        (d.url_path || "") !== currentSource &&
        !existing.has(d.url_path)
    );
    if (candidates.length === 0) {
      const opt = document.createElement("option");
      opt.value = "";
      opt.textContent = this._t("no_unconfigured_dashboards");
      sel.appendChild(opt);
    } else {
      for (const d of candidates) {
        const opt = document.createElement("option");
        opt.value = d.url_path;
        opt.textContent = `${d.title} (${d.url_path})`;
        sel.appendChild(opt);
      }
    }
    this._setAddTargetMode("new");
    this._autofillNewTargetFields();
    this.$("newTargetRequireAdmin").checked = this._sourceRequireAdmin();
    this.$("addTargetDialog").showModal();
  }

  _bindEvents() {
    this.$("btnMenu").addEventListener("click", () => {
      this.dispatchEvent(new CustomEvent("hass-toggle-menu", { bubbles: true, composed: true }));
    });

    this.$("sourceSelect").addEventListener("change", async (e) => {
      try {
        await this._api("POST", "/settings", { source_url_path: e.target.value || null });
        this._state.scan = null;
        await this._scanActiveTarget();
        this._toast(this._t("toast_source_updated"));
      } catch (err) {
        this._toast(err.message, true);
      }
    });

    this.$("btnScan").addEventListener("click", () => this._scanActiveTarget());
    this.$("btnSave").addEventListener("click", () => this._saveDictionary());
    this.$("btnSync").addEventListener("click", () => this._syncDashboard());
    this.$("btnBulk").addEventListener("click", () => this._openBulkDialog());
    this.$("btnAutoTranslate").addEventListener("click", () => this._runAutoTranslate());
    this.$("btnSettings").addEventListener("click", () => this._openSettingsDialog());
    this.$("btnAddTarget").addEventListener("click", () => this._openAddTargetDialog());

    this.$("btnBulkCopy").addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(this.$("bulkExportText").value);
        this._toast(this._t("toast_copied"));
      } catch {
        this.$("bulkExportText").select();
        document.execCommand("copy");
        this._toast(this._t("toast_copied"));
      }
    });
    this.$("bulkTarget").addEventListener("change", () => this._buildBulkExport());
    this.$("bulkScope").addEventListener("change", () => this._buildBulkExport());
    this.$("bulkFormat").addEventListener("change", () => this._buildBulkExport());
    this.$("bulkImportText").addEventListener("input", () => this._scheduleBulkParse());
    this.$("bulkImportText").addEventListener("paste", () => this._scheduleBulkParse());
    this.$("btnBulkPreview").addEventListener("click", () => this._previewBulkPaste(false));
    this.$("btnBulkApply").addEventListener("click", () => this._applyBulkPaste());

    this.$("btnCloseSettings").addEventListener("click", () => this.$("settingsDialog").close());
    this.$("btnCancelSettings").addEventListener("click", () => this.$("settingsDialog").close());
    this.$("btnClearAllData").addEventListener("click", async () => {
      if (!confirm(this._t("confirm_clear_all"))) return;
      try {
        await this._api("DELETE", "/settings");
        this.$("settingsDialog").close();
        this._state.activeTarget = null;
        this._state.scan = null;
        this._state.dirtyStrings = {};
        this._state.dirtyEntities = {};
        this._updateSaveBtn();
        await this._loadState();
        this._toast(this._t("toast_cleared"));
      } catch (err) {
        this._toast(err.message, true);
      }
    });
    this.$("settingsForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      try {
        const res = await this._api("POST", "/settings", {
          ai_task_entity_id: this.$("setAiTaskEntity").value,
        });
        this._state.serverState = res.state;
        this.$("settingsDialog").close();
        this._toast(this._t("toast_settings_saved"));
      } catch (err) {
        this._toast(err.message, true);
      }
    });

    this.$("modeCreateNew").addEventListener("click", () => this._setAddTargetMode("new"));
    this.$("modeUseExisting").addEventListener("click", () => this._setAddTargetMode("existing"));
    this.$("targetLangSelect").addEventListener("change", () => this._autofillNewTargetFields());
    this.$("btnCloseAddTarget").addEventListener("click", () => this.$("addTargetDialog").close());
    this.$("btnCancelAddTarget").addEventListener("click", () => this.$("addTargetDialog").close());
    this.$("addTargetForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const langSel = this.$("targetLangSelect");
      const langCode = langSel.value.trim();
      const selectedOpt = langSel.options[langSel.selectedIndex];
      const langName = (selectedOpt?.dataset?.name || langCode).trim();
      const autoSync = this.$("targetAutoSync").checked;

      let urlPath = "";
      let title = null;
      let requireAdmin = null;
      try {
        if (this._addTargetMode === "new") {
          urlPath = this.$("newTargetSlug").value.trim().toLowerCase();
          if (!urlPath || !urlPath.includes("-")) {
            this._toast(this._t("toast_slug_hyphen"), true);
            return;
          }
          title = this.$("newTargetTitle").value.trim() || `Overview (${langCode.toUpperCase()})`;
          requireAdmin = this.$("newTargetRequireAdmin").checked;
        } else {
          urlPath = this.$("targetDashboardSelect").value;
          if (!urlPath) {
            this._toast(this._t("toast_select_or_create"), true);
            return;
          }
        }

        await this._api("POST", "/targets", {
          url_path: urlPath,
          language: langCode,
          language_name: langName,
          auto_sync: autoSync,
          sidebar_title: title,
          require_admin: requireAdmin,
        });

        this.$("addTargetDialog").close();
        this._state.activeTarget = urlPath;
        this._state.scan = null;
        await this._loadState();
        this._toast(this._t("toast_added_target", { slug: urlPath }));
      } catch (err) {
        this._toast(err.message, true);
      }
    });

    this.shadowRoot.querySelectorAll(".tab").forEach((tab) => {
      tab.addEventListener("click", () => {
        this.shadowRoot.querySelectorAll(".tab").forEach((t) => {
          t.classList.remove("active");
          t.setAttribute("aria-selected", "false");
        });
        tab.classList.add("active");
        tab.setAttribute("aria-selected", "true");
        this._state.activeTab = tab.dataset.tab;
        this._renderTable();
      });
    });

    this.shadowRoot.querySelectorAll(".seg[data-filter]").forEach((seg) => {
      seg.addEventListener("click", () => {
        this.shadowRoot.querySelectorAll(".seg[data-filter]").forEach((s) => s.classList.remove("active"));
        seg.classList.add("active");
        this._state.filter = seg.dataset.filter;
        this._renderTable();
      });
    });

    this.$("searchInput").addEventListener("input", (e) => {
      this._state.search = e.target.value;
      this._renderTable();
    });

    this.$("btnExport").addEventListener("click", async () => {
      if (!this._state.activeTarget) return;
      try {
        const data = await this._api(
          "GET",
          `/targets/${encodeURIComponent(this._state.activeTarget)}/dictionary`
        );
        const blob = new Blob([JSON.stringify(data, null, 2)], { type: "application/json" });
        const a = document.createElement("a");
        a.href = URL.createObjectURL(blob);
        a.download = `${this._state.activeTarget}-dictionary.json`;
        a.click();
        URL.revokeObjectURL(a.href);
      } catch (err) {
        this._toast(err.message, true);
      }
    });

    this.$("fileImport").addEventListener("change", async (e) => {
      const file = e.target.files?.[0];
      if (!file || !this._state.activeTarget) return;
      try {
        const json = JSON.parse(await file.text());
        await this._api(
          "POST",
          `/targets/${encodeURIComponent(this._state.activeTarget)}/dictionary`,
          json
        );
        this._toast(this._t("toast_imported"));
        await this._scanActiveTarget();
        await this._loadState();
      } catch (err) {
        this._toast(this._t("toast_import_failed", { error: err.message }), true);
      } finally {
        e.target.value = "";
      }
    });
  }
}

if (!customElements.get("dashboard-translator-panel")) {
  customElements.define("dashboard-translator-panel", DashboardTranslatorPanel);
}
