"""Web UI - 组件化单文件结构 - KiroGate Edition"""

# ==================== CSS 样式 ====================
CSS_BASE = '''
* { margin: 0; padding: 0; box-sizing: border-box; }
:root {
  --bg: #f8fafc;
  --card: #ffffff;
  --border: #e2e8f0;
  --text: #0f172a;
  --muted: #64748b;
  --accent: #6366f1;
  --accent-hover: #4f46e5;
  --success: #10b981;
  --error: #ef4444;
  --warn: #f59e0b;
  --info: #0ea5e9;
  --gradient: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
}
@media (prefers-color-scheme: dark) {
  :root {
    --bg: #0f172a;
    --card: #1e293b;
    --border: #334155;
    --text: #f1f5f9;
    --muted: #94a3b8;
    --accent: #818cf8;
    --accent-hover: #a5b4fc;
  }
}
body { font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: var(--bg); color: var(--text); line-height: 1.6; }
.container { max-width: 1200px; margin: 0 auto; padding: 2rem 1.5rem; }
'''

CSS_LAYOUT = '''
header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 2rem; padding: 1.25rem 1.5rem; background: var(--gradient); border-radius: 16px; color: #fff; box-shadow: 0 4px 20px rgba(99, 102, 241, 0.3); }
h1 { font-size: 1.5rem; font-weight: 700; display: flex; align-items: center; gap: 0.75rem; letter-spacing: -0.02em; }
h1 img { width: 32px; height: 32px; filter: brightness(0) invert(1); }
.brand-badge { font-size: 0.65rem; padding: 0.2rem 0.5rem; background: rgba(255,255,255,0.2); border-radius: 4px; font-weight: 500; }
.status { font-size: 0.875rem; color: rgba(255,255,255,0.9); display: flex; align-items: center; gap: 1rem; }
.status-dot { width: 10px; height: 10px; border-radius: 50%; box-shadow: 0 0 8px currentColor; }
.status-dot.ok { background: #4ade80; color: #4ade80; }
.status-dot.err { background: #f87171; color: #f87171; }
.tabs { display: flex; gap: 0.5rem; margin-bottom: 1.5rem; flex-wrap: wrap; background: var(--card); padding: 0.5rem; border-radius: 12px; border: 1px solid var(--border); }
.tab { padding: 0.6rem 1.25rem; border: none; background: transparent; cursor: pointer; font-size: 0.875rem; font-weight: 500; transition: all 0.2s; border-radius: 8px; color: var(--muted); }
.tab:hover { background: var(--bg); color: var(--text); }
.tab.active { background: var(--accent); color: #fff; box-shadow: 0 2px 8px rgba(99, 102, 241, 0.3); }
.panel { display: none; animation: fadeIn 0.3s ease; }
.panel.active { display: block; }
@keyframes fadeIn { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: translateY(0); } }
.footer { text-align: center; color: var(--muted); font-size: 0.75rem; margin-top: 2rem; padding: 1rem; background: var(--card); border-radius: 12px; border: 1px solid var(--border); }
'''

CSS_COMPONENTS = '''
.card { background: var(--card); border: 1px solid var(--border); border-radius: 16px; padding: 1.5rem; margin-bottom: 1rem; box-shadow: 0 1px 3px rgba(0,0,0,0.05); transition: box-shadow 0.2s; }
.card:hover { box-shadow: 0 4px 12px rgba(0,0,0,0.08); }
.card h3 { font-size: 1rem; margin-bottom: 1rem; display: flex; justify-content: space-between; align-items: center; color: var(--text); font-weight: 600; }
.stats-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 1rem; margin-bottom: 1rem; }
.stat-item { text-align: center; padding: 1.25rem; background: var(--bg); border-radius: 12px; border: 1px solid var(--border); transition: transform 0.2s, box-shadow 0.2s; }
.stat-item:hover { transform: translateY(-2px); box-shadow: 0 4px 12px rgba(0,0,0,0.1); }
.stat-value { font-size: 1.75rem; font-weight: 700; background: var(--gradient); -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text; }
.stat-label { font-size: 0.75rem; color: var(--muted); margin-top: 0.25rem; font-weight: 500; }
.badge { display: inline-block; padding: 0.3rem 0.6rem; border-radius: 6px; font-size: 0.75rem; font-weight: 600; }
.badge.success { background: #dcfce7; color: #166534; }
.badge.error { background: #fee2e2; color: #991b1b; }
.badge.warn { background: #fef3c7; color: #92400e; }
.badge.info { background: #dbeafe; color: #1e40af; }
@media (prefers-color-scheme: dark) {
  .badge.success { background: #14532d; color: #86efac; }
  .badge.error { background: #7f1d1d; color: #fca5a5; }
  .badge.warn { background: #78350f; color: #fde68a; }
  .badge.info { background: #1e3a5f; color: #93c5fd; }
  .stat-value { background: linear-gradient(135deg, #a5b4fc 0%, #c4b5fd 100%); -webkit-background-clip: text; background-clip: text; }
}
'''

CSS_FORMS = '''
.input-row { display: flex; gap: 0.5rem; }
.input-row input, .input-row select { flex: 1; padding: 0.75rem 1rem; border: 1px solid var(--border); border-radius: 10px; background: var(--card); color: var(--text); font-size: 1rem; transition: border-color 0.2s, box-shadow 0.2s; }
.input-row input:focus, .input-row select:focus { outline: none; border-color: var(--accent); box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.15); }
button { padding: 0.75rem 1.5rem; background: var(--accent); color: #fff; border: none; border-radius: 10px; cursor: pointer; font-size: 0.875rem; font-weight: 600; transition: all 0.2s; }
button:hover { background: var(--accent-hover); transform: translateY(-1px); box-shadow: 0 4px 12px rgba(99, 102, 241, 0.3); }
button:disabled { opacity: 0.5; cursor: not-allowed; transform: none; box-shadow: none; }
button.secondary { background: var(--card); color: var(--text); border: 1px solid var(--border); }
button.secondary:hover { background: var(--bg); border-color: var(--accent); color: var(--accent); transform: translateY(-1px); box-shadow: 0 4px 12px rgba(0,0,0,0.1); }
button.small { padding: 0.35rem 0.75rem; font-size: 0.75rem; border-radius: 6px; }
select { padding: 0.5rem 1rem; border: 1px solid var(--border); border-radius: 10px; background: var(--card); color: var(--text); cursor: pointer; }
pre { background: var(--bg); border: 1px solid var(--border); border-radius: 10px; padding: 1rem; overflow-x: auto; font-size: 0.8rem; font-family: "JetBrains Mono", "Fira Code", monospace; }
table { width: 100%; border-collapse: collapse; font-size: 0.875rem; }
th, td { padding: 0.875rem; text-align: left; border-bottom: 1px solid var(--border); }
th { font-weight: 600; color: var(--muted); text-transform: uppercase; font-size: 0.75rem; letter-spacing: 0.05em; }
'''

CSS_ACCOUNTS = '''
.account-card { border: 1px solid var(--border); border-radius: 12px; padding: 1.25rem; margin-bottom: 0.75rem; background: var(--card); transition: all 0.2s; }
.account-card:hover { border-color: var(--accent); box-shadow: 0 4px 12px rgba(99, 102, 241, 0.1); }
.account-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.75rem; }
.account-name { font-weight: 600; display: flex; align-items: center; gap: 0.5rem; }
.account-meta { display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 0.5rem; font-size: 0.8rem; color: var(--muted); }
.account-meta-item { display: flex; justify-content: space-between; padding: 0.4rem 0.75rem; background: var(--bg); border-radius: 6px; }
.account-actions { display: flex; gap: 0.5rem; flex-wrap: wrap; margin-top: 0.75rem; padding-top: 0.75rem; border-top: 1px solid var(--border); }
'''

CSS_API = '''
.api-header { background: linear-gradient(135deg, var(--accent) 0%, #818cf8 100%); border-radius: 16px; padding: 1.5rem; margin-bottom: 1.5rem; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 1rem; }
.api-header-content { color: #fff; }
.api-title { font-size: 1.5rem; font-weight: 700; margin: 0; }
.api-subtitle { font-size: 0.875rem; opacity: 0.9; margin-top: 0.25rem; }
.api-base-url { display: flex; align-items: center; gap: 0.5rem; background: rgba(255,255,255,0.15); backdrop-filter: blur(10px); padding: 0.5rem 0.75rem; border-radius: 10px; }
.api-base-label { font-size: 0.75rem; color: rgba(255,255,255,0.8); font-weight: 500; }
.api-base-code { font-size: 0.875rem; color: #fff; background: none; padding: 0; }
.api-copy-btn { background: rgba(255,255,255,0.2); border: none; color: #fff; padding: 0.4rem; border-radius: 6px; cursor: pointer; display: flex; align-items: center; justify-content: center; transition: all 0.2s; }
.api-copy-btn:hover { background: rgba(255,255,255,0.3); }

.api-section { background: var(--card); border-radius: 12px; padding: 1.25rem; margin-bottom: 1rem; border: 1px solid var(--border); }
.api-section-title { display: flex; align-items: center; gap: 0.5rem; font-size: 1rem; font-weight: 600; margin: 0 0 1rem 0; color: var(--text); }
.api-section-title svg { color: var(--accent); }
.api-section-desc { font-size: 0.875rem; color: var(--muted); margin: -0.5rem 0 1rem 0; }

.api-endpoints { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 1rem; }
.api-endpoint-group { background: var(--bg); border-radius: 10px; padding: 1rem; }
.api-endpoint-header { font-size: 0.75rem; font-weight: 600; color: var(--muted); text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 0.75rem; }
.api-endpoint-item { display: flex; align-items: center; gap: 0.5rem; margin-bottom: 0.5rem; }
.api-endpoint-item:last-child { margin-bottom: 0; }
.api-method { padding: 0.25rem 0.5rem; border-radius: 4px; font-size: 0.65rem; font-weight: 700; text-transform: uppercase; }
.api-method.get { background: #dcfce7; color: #166534; }
.api-method.post { background: #fef3c7; color: #92400e; }
.api-endpoint-item code { font-size: 0.8rem; color: var(--text); background: none; padding: 0; }

.api-configs { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 1rem; }
.api-config-card { background: var(--bg); border-radius: 10px; padding: 1rem; text-align: center; }
.api-config-icon { width: 48px; height: 48px; background: linear-gradient(135deg, var(--accent), #818cf8); border-radius: 12px; display: flex; align-items: center; justify-content: center; margin: 0 auto 0.75rem; color: #fff; }
.api-config-name { font-weight: 600; margin-bottom: 0.75rem; color: var(--text); }
.api-config-code { text-align: left; background: var(--card); border: 1px solid var(--border); border-radius: 8px; padding: 0.75rem; margin: 0; font-size: 0.8rem; }
.api-config-code code { background: none; padding: 0; color: var(--text); }

.api-terminal-tabs { display: flex; gap: 0.5rem; margin-bottom: 1rem; flex-wrap: wrap; }
.api-terminal-tab { padding: 0.5rem 1rem; border-radius: 8px; border: 1px solid var(--border); background: var(--bg); color: var(--muted); font-size: 0.875rem; cursor: pointer; transition: all 0.2s; }
.api-terminal-tab:hover { border-color: var(--accent); color: var(--accent); }
.api-terminal-tab.active { background: var(--accent); color: #fff; border-color: var(--accent); }
.api-terminal-content { background: #1e1e2e; border-radius: 10px; padding: 1rem; }
.api-terminal-code { margin: 0 0 0.75rem 0; background: none; }
.api-terminal-code code { color: #a6e3a1; font-size: 0.8rem; background: none; padding: 0; }

@media (prefers-color-scheme: dark) {
  .api-method.get { background: #14532d; color: #86efac; }
  .api-method.post { background: #78350f; color: #fde68a; }
}
@media (max-width: 640px) {
  .api-header { flex-direction: column; align-items: flex-start; }
  .api-base-url { width: 100%; }
}

.endpoint { display: flex; align-items: center; gap: 0.5rem; margin-bottom: 0.5rem; padding: 0.5rem; background: var(--bg); border-radius: 8px; }
.method { padding: 0.3rem 0.6rem; border-radius: 6px; font-size: 0.7rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em; }
.method.get { background: #dcfce7; color: #166534; }
.method.post { background: #fef3c7; color: #92400e; }
@media (prefers-color-scheme: dark) {
  .method.get { background: #14532d; color: #86efac; }
  .method.post { background: #78350f; color: #fde68a; }
}
.copy-btn { padding: 0.35rem 0.75rem; font-size: 0.75rem; background: var(--card); border: 1px solid var(--border); color: var(--text); border-radius: 6px; }
.copy-btn:hover { border-color: var(--accent); color: var(--accent); }
.flow-filters { display: flex; gap: 1rem; margin-bottom: 1rem; flex-wrap: wrap; align-items: flex-end; padding: 1rem; background: var(--bg); border-radius: 10px; }
.filter-group { display: flex; flex-direction: column; gap: 0.25rem; }
.filter-label { font-size: 0.75rem; color: var(--muted); font-weight: 500; }
.filter-group select { padding: 0.5rem 0.75rem; border: 1px solid var(--border); border-radius: 6px; background: var(--card); color: var(--text); font-size: 0.875rem; min-width: 100px; }
.filter-group select:focus { outline: none; border-color: var(--accent); }
.search-group { flex: 1; min-width: 200px; }
.search-input-wrapper { display: flex; position: relative; }
.search-input-wrapper input { flex: 1; padding: 0.5rem 2.5rem 0.5rem 0.75rem; border: 1px solid var(--border); border-radius: 6px; background: var(--card); color: var(--text); font-size: 0.875rem; }
.search-input-wrapper input:focus { outline: none; border-color: var(--accent); }
.search-btn { position: absolute; right: 0.25rem; top: 50%; transform: translateY(-50%); padding: 0.35rem; background: transparent; border: none; color: var(--muted); cursor: pointer; border-radius: 4px; display: flex; align-items: center; justify-content: center; }
.search-btn:hover { color: var(--accent); background: var(--bg); }
.filter-actions { display: flex; gap: 0.5rem; align-items: center; }
@media (max-width: 640px) {
  .flow-filters { gap: 0.75rem; }
  .filter-group { width: calc(50% - 0.375rem); }
  .search-group { width: 100%; }
  .filter-actions { width: 100%; justify-content: flex-end; }
}
'''

CSS_LOGS = '''
.logs-toolbar { display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem; padding: 0.75rem 1rem; background: var(--card); border-radius: 12px; border: 1px solid var(--border); }
.logs-toolbar-left { display: flex; gap: 0.5rem; align-items: center; }
.logs-toolbar-right { display: flex; gap: 0.5rem; align-items: center; }
.logs-filter-chip { padding: 0.4rem 0.875rem; border-radius: 20px; font-size: 0.8rem; font-weight: 500; cursor: pointer; transition: all 0.2s; background: var(--bg); color: var(--muted); border: 1px solid var(--border); display: flex; align-items: center; gap: 0.35rem; }
.logs-filter-chip:hover { border-color: var(--accent); color: var(--accent); }
.logs-filter-chip.active { background: var(--accent); color: #fff; border-color: var(--accent); }
.logs-dot { width: 8px; height: 8px; border-radius: 50%; }
.logs-dot.success { background: var(--success); }
.logs-dot.error { background: var(--error); }
.logs-icon-btn { padding: 0.5rem; border-radius: 8px; background: transparent; border: 1px solid var(--border); color: var(--muted); cursor: pointer; display: flex; align-items: center; justify-content: center; transition: all 0.2s; }
.logs-icon-btn:hover { border-color: var(--accent); color: var(--accent); background: var(--bg); }
.logs-summary { display: grid; grid-template-columns: repeat(4, 1fr); gap: 1rem; margin-bottom: 1rem; }
.logs-summary-item { text-align: center; padding: 1rem; background: var(--card); border-radius: 12px; border: 1px solid var(--border); }
.logs-summary-value { font-size: 1.5rem; font-weight: 700; background: var(--gradient); -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text; }
.logs-summary-value.success { background: var(--success); -webkit-background-clip: text; background-clip: text; }
.logs-summary-value.error { background: var(--error); -webkit-background-clip: text; background-clip: text; }
.logs-summary-label { font-size: 0.75rem; color: var(--muted); margin-top: 0.25rem; }
.logs-list { display: flex; flex-direction: column; gap: 0.5rem; }
.logs-item { display: flex; align-items: center; gap: 1rem; padding: 0.875rem 1rem; background: var(--card); border-radius: 10px; border: 1px solid var(--border); transition: all 0.2s; cursor: pointer; }
.logs-item:hover { border-color: var(--accent); box-shadow: 0 2px 8px rgba(99, 102, 241, 0.1); }
.logs-item-status { width: 10px; height: 10px; border-radius: 50%; flex-shrink: 0; }
.logs-item-status.success { background: var(--success); box-shadow: 0 0 6px var(--success); }
.logs-item-status.error { background: var(--error); box-shadow: 0 0 6px var(--error); }
.logs-item-status.warn { background: var(--warn); box-shadow: 0 0 6px var(--warn); }
.logs-item-main { flex: 1; min-width: 0; }
.logs-item-path { font-weight: 500; font-size: 0.875rem; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.logs-item-meta { display: flex; gap: 1rem; font-size: 0.75rem; color: var(--muted); margin-top: 0.25rem; }
.logs-item-meta span { display: flex; align-items: center; gap: 0.25rem; }
.logs-item-right { display: flex; align-items: center; gap: 1rem; flex-shrink: 0; }
.logs-item-duration { font-size: 0.875rem; font-weight: 600; color: var(--text); min-width: 60px; text-align: right; }
.logs-item-code { padding: 0.25rem 0.5rem; border-radius: 6px; font-size: 0.75rem; font-weight: 600; }
.logs-item-code.success { background: #dcfce7; color: #166534; }
.logs-item-code.error { background: #fee2e2; color: #991b1b; }
.logs-item-code.warn { background: #fef3c7; color: #92400e; }
.logs-empty { display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 3rem; color: var(--muted); gap: 1rem; }
@media (prefers-color-scheme: dark) {
  .logs-item-code.success { background: #14532d; color: #86efac; }
  .logs-item-code.error { background: #7f1d1d; color: #fca5a5; }
  .logs-item-code.warn { background: #78350f; color: #fde68a; }
}
@media (max-width: 640px) {
  .logs-summary { grid-template-columns: repeat(2, 1fr); }
  .logs-item { flex-wrap: wrap; }
  .logs-item-meta { flex-wrap: wrap; gap: 0.5rem; }
}
'''

CSS_DOCS = '''
.docs-container { display: flex; gap: 1.5rem; min-height: 500px; }
.docs-nav { width: 220px; flex-shrink: 0; }
.docs-nav-item { display: block; padding: 0.6rem 1rem; margin-bottom: 0.25rem; border-radius: 8px; cursor: pointer; font-size: 0.875rem; color: var(--text); text-decoration: none; transition: all 0.2s; font-weight: 500; }
.docs-nav-item:hover { background: var(--bg); color: var(--accent); }
.docs-nav-item.active { background: var(--accent); color: #fff; box-shadow: 0 2px 8px rgba(99, 102, 241, 0.3); }
.docs-content { flex: 1; min-width: 0; }
.docs-content h1 { font-size: 1.5rem; margin-bottom: 1rem; padding-bottom: 0.5rem; border-bottom: 2px solid var(--accent); color: var(--text); }
.docs-content h2 { font-size: 1.25rem; margin: 1.5rem 0 0.75rem; color: var(--text); }
.docs-content h3 { font-size: 1rem; margin: 1rem 0 0.5rem; color: var(--text); }
.docs-content h4 { font-size: 0.9rem; margin: 0.75rem 0 0.5rem; color: var(--muted); }
.docs-content p { margin: 0.5rem 0; }
.docs-content ul, .docs-content ol { margin: 0.5rem 0; padding-left: 1.5rem; }
.docs-content li { margin: 0.25rem 0; }
.docs-content code { background: var(--bg); padding: 0.2em 0.4em; border-radius: 4px; font-size: 0.9em; color: var(--accent); }
.docs-content pre { margin: 0.75rem 0; }
.docs-content pre code { background: none; padding: 0; color: inherit; }
.docs-content table { margin: 0.75rem 0; }
.docs-content blockquote { margin: 0.75rem 0; padding: 0.75rem 1rem; border-left: 4px solid var(--accent); color: var(--muted); background: var(--bg); border-radius: 0 8px 8px 0; }
.docs-content hr { margin: 1.5rem 0; border: none; border-top: 1px solid var(--border); }
.docs-content a { color: var(--accent); text-decoration: none; font-weight: 500; }
.docs-content a:hover { text-decoration: underline; }
@media (max-width: 768px) {
  .docs-container { flex-direction: column; }
  .docs-nav { width: 100%; display: flex; flex-wrap: wrap; gap: 0.5rem; }
  .docs-nav-item { margin-bottom: 0; }
}
'''

CSS_STYLES = CSS_BASE + CSS_LAYOUT + CSS_COMPONENTS + CSS_FORMS + CSS_ACCOUNTS + CSS_API + CSS_LOGS + CSS_DOCS


# ==================== HTML 模板 ====================
HTML_HEADER = '''
<header>
  <h1><img src="/assets/icon.svg" alt="KiroGate">KiroGate <span class="brand-badge">API Gateway</span></h1>
  <div class="status">
    <span class="status-dot" id="statusDot"></span>
    <span id="statusText">检查中...</span>
    <span id="portInfo" style="margin-left:0.5rem;opacity:0.8"></span>
    <span id="uptime"></span>
  </div>
</header>

<div class="tabs">
  <div class="tab active" data-tab="help">帮助</div>
  <div class="tab" data-tab="flows">流量</div>
  <div class="tab" data-tab="monitor">监控</div>
  <div class="tab" data-tab="accounts">账号</div>
  <div class="tab" data-tab="logs">日志</div>
  <div class="tab" data-tab="api">API</div>
  <div class="tab" data-tab="settings">设置</div>
</div>
'''

HTML_HELP = '''
<div class="panel active" id="help">
  <div class="card" style="padding:1rem">
    <div class="docs-container">
      <nav class="docs-nav" id="docsNav"></nav>
      <div class="docs-content" id="docsContent">
        <p style="color:var(--muted)">加载中...</p>
      </div>
    </div>
  </div>
</div>
'''

HTML_FLOWS = '''
<div class="panel" id="flows">
  <div class="card">
    <h3>Flow 统计 <button class="secondary small" onclick="loadFlowStats()">刷新</button></h3>
    <div class="stats-grid" id="flowStatsGrid"></div>
  </div>
  <div class="card">
    <h3>流量监控</h3>
    <div class="flow-filters">
      <div class="filter-group">
        <label class="filter-label">协议</label>
        <select id="flowProtocol" onchange="loadFlows()">
          <option value="">全部</option>
          <option value="anthropic">Anthropic</option>
          <option value="openai">OpenAI</option>
          <option value="gemini">Gemini</option>
        </select>
      </div>
      <div class="filter-group">
        <label class="filter-label">状态</label>
        <select id="flowState" onchange="loadFlows()">
          <option value="">全部</option>
          <option value="completed">完成</option>
          <option value="error">错误</option>
          <option value="streaming">流式中</option>
          <option value="pending">等待中</option>
        </select>
      </div>
      <div class="filter-group search-group">
        <label class="filter-label">搜索</label>
        <div class="search-input-wrapper">
          <input type="text" id="flowSearch" placeholder="输入关键词..." onkeydown="if(event.key==='Enter')loadFlows()">
          <button class="search-btn" onclick="loadFlows()" title="搜索">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.35-4.35"/></svg>
          </button>
        </div>
      </div>
      <div class="filter-actions">
        <button class="secondary small" onclick="clearFlowFilters()" title="清除筛选">清除</button>
        <button class="secondary small" onclick="exportFlows()" title="导出数据">导出</button>
      </div>
    </div>
    <div id="flowList"></div>
  </div>
  <div class="card" id="flowDetail" style="display:none">
    <h3>Flow 详情 <button class="secondary small" onclick="$('#flowDetail').style.display='none'">关闭</button></h3>
    <div id="flowDetailContent"></div>
  </div>
</div>
'''

HTML_MONITOR = '''
<div class="panel" id="monitor">
  <div class="card">
    <h3>服务状态 <button class="secondary small" onclick="loadStats()">刷新</button></h3>
    <div class="stats-grid" id="statsGrid"></div>
  </div>
  <div class="card">
    <h3>配额状态</h3>
    <div id="quotaStatus"></div>
  </div>
  <div class="card">
    <h3>速度测试</h3>
    <button onclick="runSpeedtest()" id="speedtestBtn">开始测试</button>
    <span id="speedtestResult" style="margin-left:1rem"></span>
  </div>
</div>
'''


HTML_ACCOUNTS = '''
<div class="panel" id="accounts">
  <div class="card">
    <h3>账号管理</h3>
    <div style="display:flex;gap:0.5rem;margin-bottom:1rem;flex-wrap:wrap">
      <button onclick="showLoginOptions()">在线登录</button>
      <button class="secondary" onclick="createRemoteLogin()">远程登录链接</button>
      <button class="secondary" onclick="scanTokens()">扫描 Token</button>
      <button class="secondary" onclick="showManualAdd()">手动添加</button>
      <button class="secondary" onclick="exportAccounts()">导出账号</button>
      <button class="secondary" onclick="importAccounts()">导入账号</button>
      <button class="secondary" onclick="refreshAllTokens()">刷新 Token</button>
    </div>
    <div id="accountList"></div>
  </div>
  <div class="card" id="loginOptions" style="display:none">
    <h3>选择登录方式 <button class="secondary small" onclick="$('#loginOptions').style.display='none'">关闭</button></h3>
    <div style="margin-bottom:1rem">
      <label style="display:flex;align-items:center;gap:0.5rem;cursor:pointer">
        <input type="checkbox" id="incognitoMode"> 无痕/隐私模式打开
      </label>
    </div>
    <div style="margin-bottom:1rem">
      <p style="color:var(--muted);font-size:0.875rem;margin-bottom:0.5rem">选择浏览器：</p>
      <div id="browserList" style="display:grid;grid-template-columns:repeat(auto-fill,minmax(120px,1fr));gap:0.5rem;margin-bottom:1rem"></div>
    </div>
    <div>
      <p style="color:var(--muted);font-size:0.875rem;margin-bottom:0.5rem">选择登录方式：</p>
      <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:0.5rem">
        <button class="secondary" onclick="startSocialLogin('google')" style="display:flex;align-items:center;justify-content:center;gap:0.5rem">
          <svg width="18" height="18" viewBox="0 0 24 24"><path fill="#4285F4" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"/><path fill="#34A853" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"/><path fill="#FBBC05" d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z"/><path fill="#EA4335" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z"/></svg>
          Google
        </button>
        <button class="secondary" onclick="startSocialLogin('github')" style="display:flex;align-items:center;justify-content:center;gap:0.5rem">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor"><path d="M12 0c-6.626 0-12 5.373-12 12 0 5.302 3.438 9.8 8.207 11.387.599.111.793-.261.793-.577v-2.234c-3.338.726-4.033-1.416-4.033-1.416-.546-1.387-1.333-1.756-1.333-1.756-1.089-.745.083-.729.083-.729 1.205.084 1.839 1.237 1.839 1.237 1.07 1.834 2.807 1.304 3.492.997.107-.775.418-1.305.762-1.604-2.665-.305-5.467-1.334-5.467-5.931 0-1.311.469-2.381 1.236-3.221-.124-.303-.535-1.524.117-3.176 0 0 1.008-.322 3.301 1.23.957-.266 1.983-.399 3.003-.404 1.02.005 2.047.138 3.006.404 2.291-1.552 3.297-1.23 3.297-1.23.653 1.653.242 2.874.118 3.176.77.84 1.235 1.911 1.235 3.221 0 4.609-2.807 5.624-5.479 5.921.43.372.823 1.102.823 2.222v3.293c0 .319.192.694.801.576 4.765-1.589 8.199-6.086 8.199-11.386 0-6.627-5.373-12-12-12z"/></svg>
          GitHub
        </button>
        <button class="secondary" onclick="startAwsLogin()" style="display:flex;align-items:center;justify-content:center;gap:0.5rem">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="#FF9900"><path d="M6.763 10.036c0 .296.032.535.088.71.064.176.144.368.256.576.04.063.056.127.056.183 0 .08-.048.16-.152.24l-.503.335a.383.383 0 0 1-.208.072c-.08 0-.16-.04-.239-.112a2.47 2.47 0 0 1-.287-.375 6.18 6.18 0 0 1-.248-.471c-.622.734-1.405 1.101-2.347 1.101-.67 0-1.205-.191-1.596-.574-.391-.384-.59-.894-.59-1.533 0-.678.239-1.23.726-1.644.487-.415 1.133-.623 1.955-.623.272 0 .551.024.846.064.296.04.6.104.918.176v-.583c0-.607-.127-1.03-.375-1.277-.255-.248-.686-.367-1.3-.367-.28 0-.568.031-.863.103-.296.072-.583.16-.862.272a2.287 2.287 0 0 1-.28.104.488.488 0 0 1-.127.023c-.112 0-.168-.08-.168-.247v-.391c0-.128.016-.224.056-.28a.597.597 0 0 1 .224-.167c.279-.144.614-.264 1.005-.36a4.84 4.84 0 0 1 1.246-.151c.95 0 1.644.216 2.091.647.439.43.662 1.085.662 1.963v2.586zm-3.24 1.214c.263 0 .534-.048.822-.144.287-.096.543-.271.758-.51.128-.152.224-.32.272-.512.047-.191.08-.423.08-.694v-.335a6.66 6.66 0 0 0-.735-.136 6.02 6.02 0 0 0-.75-.048c-.535 0-.926.104-1.19.32-.263.215-.39.518-.39.917 0 .375.095.655.295.846.191.2.47.296.838.296zm6.41.862c-.144 0-.24-.024-.304-.08-.064-.048-.12-.16-.168-.311L7.586 5.55a1.398 1.398 0 0 1-.072-.32c0-.128.064-.2.191-.2h.783c.151 0 .255.025.31.08.065.048.113.16.16.312l1.342 5.284 1.245-5.284c.04-.16.088-.264.151-.312a.549.549 0 0 1 .32-.08h.638c.152 0 .256.025.32.08.063.048.12.16.151.312l1.261 5.348 1.381-5.348c.048-.16.104-.264.16-.312a.52.52 0 0 1 .311-.08h.743c.127 0 .2.065.2.2 0 .04-.009.08-.017.128a1.137 1.137 0 0 1-.056.2l-1.923 6.17c-.048.16-.104.263-.168.311a.51.51 0 0 1-.303.08h-.687c-.151 0-.255-.024-.32-.08-.063-.056-.119-.16-.15-.32l-1.238-5.148-1.23 5.14c-.04.16-.087.264-.15.32-.065.056-.177.08-.32.08zm10.256.215c-.415 0-.83-.048-1.229-.143-.399-.096-.71-.2-.918-.32-.128-.071-.215-.151-.247-.223a.563.563 0 0 1-.048-.224v-.407c0-.167.064-.247.183-.247.048 0 .096.008.144.024.048.016.12.048.2.08.271.12.566.215.878.279.319.064.63.096.95.096.502 0 .894-.088 1.165-.264a.86.86 0 0 0 .415-.758.777.777 0 0 0-.215-.559c-.144-.151-.416-.287-.807-.415l-1.157-.36c-.583-.183-1.014-.454-1.277-.813a1.902 1.902 0 0 1-.4-1.158c0-.335.073-.63.216-.886.144-.255.335-.479.575-.654.24-.184.51-.32.83-.415.32-.096.655-.136 1.006-.136.175 0 .359.008.535.032.183.024.35.056.518.088.16.04.312.08.455.127.144.048.256.096.336.144a.69.69 0 0 1 .24.2.43.43 0 0 1 .071.263v.375c0 .168-.064.256-.184.256a.83.83 0 0 1-.303-.096 3.652 3.652 0 0 0-1.532-.311c-.455 0-.815.071-1.062.223-.248.152-.375.383-.375.71 0 .224.08.416.24.567.159.152.454.304.877.44l1.134.358c.574.184.99.44 1.237.767.247.327.367.702.367 1.117 0 .343-.072.655-.207.926-.144.272-.336.511-.583.703-.248.2-.543.343-.886.447-.36.111-.734.167-1.142.167zM21.698 16.207c-2.626 1.94-6.442 2.969-9.722 2.969-4.598 0-8.74-1.7-11.87-4.526-.247-.223-.024-.527.27-.351 3.384 1.963 7.559 3.153 11.877 3.153 2.914 0 6.114-.607 9.06-1.852.439-.2.814.287.385.607zM22.792 14.961c-.336-.43-2.22-.207-3.074-.103-.255.032-.295-.192-.063-.36 1.5-1.053 3.967-.75 4.254-.399.287.36-.08 2.826-1.485 4.007-.215.184-.423.088-.327-.151.32-.79 1.03-2.57.695-2.994z"/></svg>
          AWS
        </button>
      </div>
    </div>
  </div>
  <div class="card" id="loginPanel" style="display:none">
    <h3>Kiro 在线登录 <button class="secondary small" onclick="cancelKiroLogin()">取消</button></h3>
    <div id="loginContent"></div>
  </div>
  <div class="card" id="remoteLoginPanel" style="display:none">
    <h3>远程登录链接 <button class="secondary small" onclick="$('#remoteLoginPanel').style.display='none'">关闭</button></h3>
    <div id="remoteLoginContent"></div>
  </div>
  <div class="card" id="manualAddPanel" style="display:none">
    <h3>手动添加 Token <button class="secondary small" onclick="$('#manualAddPanel').style.display='none'">关闭</button></h3>
    <div style="margin-bottom:1rem">
      <label style="display:block;font-size:0.875rem;color:var(--muted);margin-bottom:0.25rem">账号名称</label>
      <input type="text" id="manualName" placeholder="我的账号" style="width:100%;padding:0.5rem;border:1px solid var(--border);border-radius:6px;background:var(--card);color:var(--text)">
    </div>
    <div style="margin-bottom:1rem">
      <label style="display:block;font-size:0.875rem;color:var(--muted);margin-bottom:0.25rem">Access Token *</label>
      <textarea id="manualAccessToken" placeholder="粘贴 accessToken..." style="width:100%;height:80px;padding:0.5rem;border:1px solid var(--border);border-radius:6px;background:var(--card);color:var(--text);font-family:monospace;font-size:0.8rem"></textarea>
    </div>
    <div style="margin-bottom:1rem">
      <label style="display:block;font-size:0.875rem;color:var(--muted);margin-bottom:0.25rem">Refresh Token（可选）</label>
      <textarea id="manualRefreshToken" placeholder="粘贴 refreshToken..." style="width:100%;height:80px;padding:0.5rem;border:1px solid var(--border);border-radius:6px;background:var(--card);color:var(--text);font-family:monospace;font-size:0.8rem"></textarea>
    </div>
    <p style="color:var(--muted);font-size:0.75rem;margin-bottom:1rem">Token 可从 ~/.aws/sso/cache/ 目录下的 JSON 文件中获取</p>
    <button onclick="submitManualToken()">添加账号</button>
  </div>
  <div class="card" id="scanResults" style="display:none">
    <h3>扫描结果</h3>
    <div id="scanList"></div>
  </div>
  <div class="card">
    <h3>登录方式</h3>
    <p style="color:var(--muted);font-size:0.875rem;margin-bottom:0.5rem">
      <strong>在线登录</strong> - 本机浏览器授权 | <strong>远程登录链接</strong> - 生成链接在其他机器授权
    </p>
    <p style="color:var(--muted);font-size:0.875rem;margin-bottom:0.5rem">
      <strong>扫描 Token</strong> - 从 Kiro IDE 扫描 | <strong>手动添加</strong> - 直接粘贴 Token
    </p>
    <p style="color:var(--muted);font-size:0.875rem">
      <strong>导入导出</strong> - 跨机器迁移账号配置
    </p>
  </div>
</div>
'''

HTML_LOGS = '''
<div class="panel" id="logs">
  <div class="logs-toolbar">
    <div class="logs-toolbar-left">
      <div class="logs-filter-chip active" data-filter="all" onclick="filterLogs('all')">全部</div>
      <div class="logs-filter-chip" data-filter="success" onclick="filterLogs('success')">
        <span class="logs-dot success"></span>成功
      </div>
      <div class="logs-filter-chip" data-filter="error" onclick="filterLogs('error')">
        <span class="logs-dot error"></span>错误
      </div>
    </div>
    <div class="logs-toolbar-right">
      <button class="logs-icon-btn" onclick="loadLogs()" title="刷新">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 12a9 9 0 1 1-9-9c2.52 0 4.93 1 6.74 2.74L21 8"/><path d="M21 3v5h-5"/></svg>
      </button>
      <button class="logs-icon-btn" onclick="clearLogs()" title="清空">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 6h18"/><path d="M8 6V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6"/></svg>
      </button>
    </div>
  </div>
  <div class="logs-summary" id="logsSummary">
    <div class="logs-summary-item">
      <span class="logs-summary-value" id="logsTotal">0</span>
      <span class="logs-summary-label">总请求</span>
    </div>
    <div class="logs-summary-item">
      <span class="logs-summary-value success" id="logsSuccess">0</span>
      <span class="logs-summary-label">成功</span>
    </div>
    <div class="logs-summary-item">
      <span class="logs-summary-value error" id="logsErrors">0</span>
      <span class="logs-summary-label">错误</span>
    </div>
    <div class="logs-summary-item">
      <span class="logs-summary-value" id="logsAvgTime">0ms</span>
      <span class="logs-summary-label">平均耗时</span>
    </div>
  </div>
  <div class="logs-list" id="logsList"></div>
  <div class="logs-empty" id="logsEmpty" style="display:none">
    <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="var(--muted)" stroke-width="1.5"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6"/><path d="M12 18v-6"/><path d="M9 15h6"/></svg>
    <p>暂无请求记录</p>
  </div>
</div>
'''

HTML_API = '''
<div class="panel" id="api">
  <div class="api-header">
    <div class="api-header-content">
      <h2 class="api-title">API 接入指南</h2>
      <p class="api-subtitle">支持 OpenAI、Anthropic、Gemini 三种协议，兼容主流 AI 工具</p>
    </div>
    <div class="api-base-url">
      <span class="api-base-label">Base URL</span>
      <code class="api-base-code" id="baseUrl"></code>
      <button class="api-copy-btn" onclick="copy(location.origin)" title="复制">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>
      </button>
    </div>
  </div>

  <div class="api-section">
    <h3 class="api-section-title">
      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/><polyline points="22,6 12,13 2,6"/></svg>
      API 端点
    </h3>
    <div class="api-endpoints">
      <div class="api-endpoint-group">
        <div class="api-endpoint-header">OpenAI 协议</div>
        <div class="api-endpoint-item"><span class="api-method post">POST</span><code>/v1/chat/completions</code></div>
        <div class="api-endpoint-item"><span class="api-method get">GET</span><code>/v1/models</code></div>
      </div>
      <div class="api-endpoint-group">
        <div class="api-endpoint-header">Anthropic 协议</div>
        <div class="api-endpoint-item"><span class="api-method post">POST</span><code>/v1/messages</code></div>
        <div class="api-endpoint-item"><span class="api-method post">POST</span><code>/v1/messages/count_tokens</code></div>
      </div>
      <div class="api-endpoint-group">
        <div class="api-endpoint-header">Gemini 协议</div>
        <div class="api-endpoint-item"><span class="api-method post">POST</span><code>/v1/models/{model}:generateContent</code></div>
      </div>
    </div>
  </div>

  <div class="api-section">
    <h3 class="api-section-title">
      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 2L2 7l10 5 10-5-10-5z"/><path d="M2 17l10 5 10-5"/><path d="M2 12l10 5 10-5"/></svg>
      快速配置
    </h3>
    <div class="api-configs">
      <div class="api-config-card">
        <div class="api-config-icon">
          <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor"><path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-1 17.93c-3.95-.49-7-3.85-7-7.93 0-.62.08-1.21.21-1.79L9 15v1c0 1.1.9 2 2 2v1.93zm6.9-2.54c-.26-.81-1-1.39-1.9-1.39h-1v-3c0-.55-.45-1-1-1H8v-2h2c.55 0 1-.45 1-1V7h2c1.1 0 2-.9 2-2v-.41c2.93 1.19 5 4.06 5 7.41 0 2.08-.8 3.97-2.1 5.39z"/></svg>
        </div>
        <div class="api-config-name">Claude Code</div>
        <pre class="api-config-code"><code>Base URL: <span class="pyUrl"></span>
API Key: any
模型: claude-sonnet-4.5</code></pre>
      </div>
      <div class="api-config-card">
        <div class="api-config-icon">
          <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor"><path d="M9.4 16.6L4.8 12l4.6-4.6L8 6l-6 6 6 6 1.4-1.4zm5.2 0l4.6-4.6-4.6-4.6L16 6l6 6-6 6-1.4-1.4z"/></svg>
        </div>
        <div class="api-config-name">Codex CLI</div>
        <pre class="api-config-code"><code>Endpoint: <span class="pyUrl"></span>/v1
API Key: any
模型: gpt-4o</code></pre>
      </div>
    </div>
  </div>

  <div class="api-section">
    <h3 class="api-section-title">
      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="4" y="4" width="16" height="16" rx="2"/><path d="M9 9h6v6H9z"/></svg>
      Claude Code 终端配置
    </h3>
    <p class="api-section-desc">终端版需要配置 <code>~/.claude/settings.json</code> 才能跳过登录使用代理</p>

    <div class="api-terminal-tabs">
      <button class="api-terminal-tab active" onclick="switchTerminalTab('temp')">临时生效</button>
      <button class="api-terminal-tab" onclick="switchTerminalTab('perm')">永久生效（推荐）</button>
      <button class="api-terminal-tab" onclick="switchTerminalTab('clear')">清除配置</button>
    </div>

    <div class="api-terminal-content" id="terminalTemp">
      <pre class="api-terminal-code"><code>export ANTHROPIC_BASE_URL="<span class="pyUrl"></span>"
export ANTHROPIC_AUTH_TOKEN="sk-any"
export CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1</code></pre>
      <button class="btn primary small" onclick="copyEnvTemp()">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>
        复制命令
      </button>
    </div>

    <div class="api-terminal-content" id="terminalPerm" style="display:none">
      <pre class="api-terminal-code"><code># 写入 Claude Code 配置文件
mkdir -p ~/.claude
cat > ~/.claude/settings.json << 'EOF'
{
  "env": {
    "ANTHROPIC_BASE_URL": "<span class="pyUrl"></span>",
    "ANTHROPIC_AUTH_TOKEN": "sk-any",
    "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1"
  }
}
EOF
echo "配置完成，请重新打开终端运行 claude"</code></pre>
      <button class="btn primary small" onclick="copyEnvPerm()">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>
        复制命令
      </button>
    </div>

    <div class="api-terminal-content" id="terminalClear" style="display:none">
      <pre class="api-terminal-code"><code># 删除 Claude Code 配置
rm -f ~/.claude/settings.json
unset ANTHROPIC_BASE_URL ANTHROPIC_AUTH_TOKEN CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC
echo "配置已清除"</code></pre>
      <button class="btn primary small" onclick="copyEnvClear()">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>
        复制命令
      </button>
    </div>
  </div>
</div>
'''

HTML_SETTINGS = '''
<div class="panel" id="settings">
  <div class="card">
    <h3>服务端口</h3>
    <p style="color:var(--muted);font-size:0.875rem;margin-bottom:1rem">
      当前服务运行在端口 <strong id="currentPort">--</strong>。修改端口需要重启服务。
    </p>
    <div style="display:flex;gap:0.5rem;align-items:center">
      <input type="number" id="newPort" value="8080" min="1024" max="65535" style="width:120px;padding:0.5rem;border:1px solid var(--border);border-radius:6px;background:var(--card);color:var(--text)">
      <button class="secondary" onclick="copyRestartCmd()">复制重启命令</button>
    </div>
    <p style="color:var(--muted);font-size:0.75rem;margin-top:0.5rem">
      💡 也可以使用启动器 UI 设置端口（双击 exe 或运行 python run.py）
    </p>
  </div>

  <div class="card">
    <h3>请求限速 <button class="secondary small" onclick="loadRateLimitConfig()">刷新</button></h3>
    <p style="color:var(--muted);font-size:0.875rem;margin-bottom:1rem">
      启用后会限制请求频率，并在遇到 429 错误时短暂冷却账号
    </p>
    
    <label style="display:flex;align-items:center;gap:0.5rem;margin-bottom:1rem;cursor:pointer">
      <input type="checkbox" id="rateLimitEnabled" onchange="updateRateLimitConfig()">
      <span><strong>启用限速</strong>（关闭时 429 错误不会导致账号冷却）</span>
    </label>
    
    <div id="rateLimitOptions" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:1rem;margin-bottom:1rem">
      <div>
        <label style="display:block;font-size:0.875rem;color:var(--muted);margin-bottom:0.25rem">最小请求间隔（秒）</label>
        <input type="number" id="minRequestInterval" value="0.5" min="0" max="10" step="0.1" style="width:100%;padding:0.5rem;border:1px solid var(--border);border-radius:6px;background:var(--card);color:var(--text)" onchange="updateRateLimitConfig()">
      </div>
      <div>
        <label style="display:block;font-size:0.875rem;color:var(--muted);margin-bottom:0.25rem">每账号每分钟最大请求</label>
        <input type="number" id="maxRequestsPerMinute" value="60" min="1" max="200" style="width:100%;padding:0.5rem;border:1px solid var(--border);border-radius:6px;background:var(--card);color:var(--text)" onchange="updateRateLimitConfig()">
      </div>
      <div>
        <label style="display:block;font-size:0.875rem;color:var(--muted);margin-bottom:0.25rem">全局每分钟最大请求</label>
        <input type="number" id="globalMaxRequestsPerMinute" value="120" min="1" max="300" style="width:100%;padding:0.5rem;border:1px solid var(--border);border-radius:6px;background:var(--card);color:var(--text)" onchange="updateRateLimitConfig()">
      </div>
      <div>
        <label style="display:block;font-size:0.875rem;color:var(--muted);margin-bottom:0.25rem">429 冷却时间（秒）</label>
        <input type="number" id="quotaCooldownSeconds" value="30" min="5" max="300" style="width:100%;padding:0.5rem;border:1px solid var(--border);border-radius:6px;background:var(--card);color:var(--text)" onchange="updateRateLimitConfig()">
      </div>
    </div>
    
    <div id="rateLimitStats" style="padding:0.75rem;background:var(--bg);border-radius:6px;font-size:0.875rem"></div>
  </div>

  <div class="card">
    <h3>历史消息管理 <button class="secondary small" onclick="loadHistoryConfig()">刷新</button></h3>
    <p style="color:var(--muted);font-size:0.875rem;margin-bottom:1rem">
      处理 Kiro API 的输入长度限制（CONTENT_LENGTH_EXCEEDS_THRESHOLD 错误）
    </p>
    
    <div style="margin-bottom:1rem">
      <p style="font-weight:500;margin-bottom:0.5rem">启用的策略（可多选）：</p>
      <label style="display:flex;align-items:center;gap:0.5rem;margin-bottom:0.5rem;cursor:pointer">
        <input type="checkbox" id="strategyAutoTruncate" onchange="onStrategyChange('auto_truncate', this.checked)">
        <span><strong>自动截断</strong> - 发送前优先保留最新上下文并摘要前文</span>
      </label>
      <label style="display:flex;align-items:center;gap:0.5rem;margin-bottom:0.5rem;cursor:pointer">
        <input type="checkbox" id="strategySmartSummary" onchange="onStrategyChange('smart_summary', this.checked)">
        <span><strong>智能摘要</strong> - 用 AI 生成早期对话摘要（需额外 API 调用）</span>
      </label>
      <label style="display:flex;align-items:center;gap:0.5rem;margin-bottom:0.5rem;cursor:pointer">
        <input type="checkbox" id="strategyErrorRetry" onchange="onStrategyChange('error_retry', this.checked)">
        <span><strong>错误重试</strong> - 遇到长度错误时截断后重试 <span style="color:var(--warn);font-size:0.75rem">（推荐）</span></span>
      </label>
      <label style="display:flex;align-items:center;gap:0.5rem;margin-bottom:0.5rem;cursor:pointer">
        <input type="checkbox" id="strategyPreEstimate" onchange="onStrategyChange('pre_estimate', this.checked)">
        <span><strong>预估检测</strong> - 发送前预估 token 数量</span>
      </label>
    </div>
    
    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:1rem;margin-bottom:1rem">
      <div>
        <label style="display:block;font-size:0.875rem;color:var(--muted);margin-bottom:0.25rem">最大消息数</label>
        <input type="number" id="maxMessages" value="30" min="5" max="100" style="width:100%;padding:0.5rem;border:1px solid var(--border);border-radius:6px;background:var(--card);color:var(--text)" onchange="updateHistoryConfig()">
      </div>
      <div>
        <label style="display:block;font-size:0.875rem;color:var(--muted);margin-bottom:0.25rem">最大字符数</label>
        <input type="number" id="maxChars" value="150000" min="10000" max="500000" step="10000" style="width:100%;padding:0.5rem;border:1px solid var(--border);border-radius:6px;background:var(--card);color:var(--text)" onchange="updateHistoryConfig()">
      </div>
      <div>
        <label style="display:block;font-size:0.875rem;color:var(--muted);margin-bottom:0.25rem">重试时保留消息数</label>
        <input type="number" id="retryMaxMessages" value="15" min="3" max="50" style="width:100%;padding:0.5rem;border:1px solid var(--border);border-radius:6px;background:var(--card);color:var(--text)" onchange="updateHistoryConfig()">
      </div>
      <div>
        <label style="display:block;font-size:0.875rem;color:var(--muted);margin-bottom:0.25rem">最大重试次数</label>
        <input type="number" id="maxRetries" value="2" min="1" max="5" style="width:100%;padding:0.5rem;border:1px solid var(--border);border-radius:6px;background:var(--card);color:var(--text)" onchange="updateHistoryConfig()">
      </div>
    </div>
    
    <div id="summaryOptions" style="display:none;margin-bottom:1rem;padding:1rem;background:var(--bg);border-radius:6px">
      <p style="font-weight:500;margin-bottom:0.5rem">智能摘要选项：</p>
      <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:1rem">
        <div>
          <label style="display:block;font-size:0.875rem;color:var(--muted);margin-bottom:0.25rem">保留最近消息数</label>
          <input type="number" id="summaryKeepRecent" value="10" min="3" max="30" style="width:100%;padding:0.5rem;border:1px solid var(--border);border-radius:6px;background:var(--card);color:var(--text)" onchange="updateHistoryConfig()">
        </div>
        <div>
          <label style="display:block;font-size:0.875rem;color:var(--muted);margin-bottom:0.25rem">触发摘要阈值（字符）</label>
          <input type="number" id="summaryThreshold" value="100000" min="50000" max="200000" step="10000" style="width:100%;padding:0.5rem;border:1px solid var(--border);border-radius:6px;background:var(--card);color:var(--text)" onchange="updateHistoryConfig()">
        </div>
        <div>
          <label style="display:block;font-size:0.875rem;color:var(--muted);margin-bottom:0.25rem">摘要缓存</label>
          <label style="display:flex;align-items:center;gap:0.5rem;cursor:pointer">
            <input type="checkbox" id="summaryCacheEnabled" onchange="updateHistoryConfig()">
            <span>启用摘要缓存</span>
          </label>
        </div>
        <div>
          <label style="display:block;font-size:0.875rem;color:var(--muted);margin-bottom:0.25rem">缓存刷新消息增量</label>
          <input type="number" id="summaryCacheDeltaMessages" value="3" min="1" max="20" style="width:100%;padding:0.5rem;border:1px solid var(--border);border-radius:6px;background:var(--card);color:var(--text)" onchange="updateHistoryConfig()">
        </div>
        <div>
          <label style="display:block;font-size:0.875rem;color:var(--muted);margin-bottom:0.25rem">缓存刷新字符增量</label>
          <input type="number" id="summaryCacheDeltaChars" value="4000" min="1000" max="50000" step="500" style="width:100%;padding:0.5rem;border:1px solid var(--border);border-radius:6px;background:var(--card);color:var(--text)" onchange="updateHistoryConfig()">
        </div>
        <div>
          <label style="display:block;font-size:0.875rem;color:var(--muted);margin-bottom:0.25rem">缓存最大复用秒数</label>
          <input type="number" id="summaryCacheMaxAge" value="180" min="30" max="3600" step="30" style="width:100%;padding:0.5rem;border:1px solid var(--border);border-radius:6px;background:var(--card);color:var(--text)" onchange="updateHistoryConfig()">
        </div>
      </div>
    </div>
    
    <label style="display:flex;align-items:center;gap:0.5rem;cursor:pointer">
      <input type="checkbox" id="addWarningHeader" onchange="updateHistoryConfig()">
      <span>截断时添加警告信息</span>
    </label>
    
    <div style="margin-top:1rem;padding:1rem;background:var(--bg);border-radius:6px">
      <p style="font-size:0.875rem;color:var(--muted)">
        <strong>策略说明：</strong><br>
        • <strong>自动截断</strong>：每次请求前优先保留最新上下文并摘要前文，必要时按数量/字符截断<br>
        • <strong>智能摘要</strong>：用 AI 生成早期对话摘要，保留关键信息（需额外 API 调用，增加延迟）<br>
        • <strong>错误重试</strong>：收到长度超限错误后，截断历史消息并自动重试<br>
        • <strong>预估检测</strong>：发送前估算 token 数量，超过阈值则预先截断<br>
        <br>
        推荐组合：<strong>错误重试</strong>（默认）或 <strong>智能摘要 + 错误重试</strong>
      </p>
    </div>
  </div>
</div>
'''

HTML_BODY = HTML_HEADER + HTML_HELP + HTML_FLOWS + HTML_MONITOR + HTML_ACCOUNTS + HTML_LOGS + HTML_API + HTML_SETTINGS


# ==================== JavaScript ====================
JS_UTILS = '''
const $=s=>document.querySelector(s);
const $$=s=>document.querySelectorAll(s);

function copy(text){
  navigator.clipboard.writeText(text).then(()=>{
    const toast=document.createElement('div');
    toast.textContent=_('common.copied');
    toast.style.cssText='position:fixed;bottom:2rem;left:50%;transform:translateX(-50%);background:var(--accent);color:var(--bg);padding:0.5rem 1rem;border-radius:6px;font-size:0.875rem;z-index:1000';
    document.body.appendChild(toast);
    setTimeout(()=>toast.remove(),1500);
  });
}

function copyEnvTemp(){
  const url=location.origin;
  copy(`export ANTHROPIC_BASE_URL="${url}"
export ANTHROPIC_AUTH_TOKEN="sk-any"
export CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1`);
}

function copyEnvPerm(){
  const url=location.origin;
  copy(`# 写入 Claude Code 配置文件（推荐）
mkdir -p ~/.claude
cat > ~/.claude/settings.json << 'EOF'
{
  "env": {
    "ANTHROPIC_BASE_URL": "${url}",
    "ANTHROPIC_AUTH_TOKEN": "sk-any",
    "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1"
  }
}
EOF
echo "配置完成，请重新打开终端运行 claude"`);
}

function copyEnvClear(){
  copy(`# 删除 Claude Code 配置
rm -f ~/.claude/settings.json
unset ANTHROPIC_BASE_URL ANTHROPIC_AUTH_TOKEN CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC
echo "配置已清除"`);
}

function switchTerminalTab(tab){
  const tabs = document.querySelectorAll('.api-terminal-tab');
  tabs.forEach(t => t.classList.remove('active'));
  event.target.classList.add('active');

  document.getElementById('terminalTemp').style.display = tab === 'temp' ? 'block' : 'none';
  document.getElementById('terminalPerm').style.display = tab === 'perm' ? 'block' : 'none';
  document.getElementById('terminalClear').style.display = tab === 'clear' ? 'block' : 'none';
}

function formatUptime(s){
  if(s<60)return s+_('time.seconds');
  if(s<3600)return Math.floor(s/60)+_('time.minutes');
  return Math.floor(s/3600)+_('time.hours')+Math.floor((s%3600)/60)+_('time.minutes');
}

function escapeHtml(text){
  const div=document.createElement('div');
  div.textContent=text;
  return div.innerHTML;
}
'''

JS_TABS = '''
// Tabs
$$('.tab').forEach(t=>t.onclick=()=>{
  $$('.tab').forEach(x=>x.classList.remove('active'));
  $$('.panel').forEach(x=>x.classList.remove('active'));
  t.classList.add('active');
  $('#'+t.dataset.tab).classList.add('active');
  if(t.dataset.tab==='monitor'){loadStats();loadQuota();}
  if(t.dataset.tab==='logs')loadLogs();
  if(t.dataset.tab==='accounts')loadAccounts();
  if(t.dataset.tab==='flows'){loadFlowStats();loadFlows();}
});
'''

JS_STATUS = '''
// Status
async function checkStatus(){
  try{
    const r=await fetch('/api/status');
    const d=await r.json();
    $('#statusDot').className='status-dot '+(d.ok?'ok':'err');
    const statusMsg = d.ok ? (d.has_accounts ? _('status.connected') : _('status.noAccounts')) : _('status.disconnected');
    $('#statusText').textContent=statusMsg;
    if(d.port) {
      $('#portInfo').textContent=_('status.port')+' '+d.port;
      if($('#currentPort'))$('#currentPort').textContent=d.port;
      if($('#newPort'))$('#newPort').value=d.port;
    }
    if(d.stats)$('#uptime').textContent=_('status.running')+' '+formatUptime(d.stats.uptime_seconds);
  }catch(e){
    $('#statusDot').className='status-dot err';
    $('#statusText').textContent=_('status.failed');
  }
}
checkStatus();
setInterval(checkStatus,30000);

function copyRestartCmd(){
  const port=$('#newPort').value;
  const isWindows=navigator.platform.indexOf('Win')>-1;
  const cmd=isWindows?`python run.py ${port}`:`python run.py ${port}`;
  copy(cmd);
}

// URLs
$('#baseUrl').textContent=location.origin;
$$('.pyUrl').forEach(e=>e.textContent=location.origin);
'''

JS_DOCS = '''
// 文档浏览
let docsData = [];
let currentDoc = null;

// 简单的 Markdown 渲染
function renderMarkdown(text) {
  // 先处理表格，使用更精确的表格解析
  text = text.replace(/^\\|(.+)\\|\\n\\|[-:\\s|]+\\|\\n((?:\\|.+\\|\\n?)+)/gm, function(match, header, body) {
    const headerCells = header.split('|').map(c => c.trim()).filter(c => c);
    const headerRow = '<tr>' + headerCells.map(c => '<th>' + c + '</th>').join('') + '</tr>';
    const bodyRows = body.trim().split('\\n').map(row => {
      const cells = row.split('|').map(c => c.trim()).filter(c => c);
      return '<tr>' + cells.map(c => '<td>' + c + '</td>').join('') + '</tr>';
    }).join('');
    return '<table><thead>' + headerRow + '</thead><tbody>' + bodyRows + '</tbody></table>';
  });

  return text
    .replace(/```(\\w*)\\n([\\s\\S]*?)```/g, '<pre><code class="lang-$1">$2</code></pre>')
    .replace(/`([^`]+)`/g, '<code>$1</code>')
    .replace(/^#### (.+)$/gm, '<h4>$1</h4>')
    .replace(/^### (.+)$/gm, '<h3>$1</h3>')
    .replace(/^## (.+)$/gm, '<h2>$1</h2>')
    .replace(/^# (.+)$/gm, '<h1>$1</h1>')
    .replace(/\\*\\*(.+?)\\*\\*/g, '<strong>$1</strong>')
    .replace(/\\*(.+?)\\*/g, '<em>$1</em>')
    .replace(/\\[([^\\]]+)\\]\\(([^)]+)\\)/g, '<a href="$2" target="_blank">$1</a>')
    .replace(/^- (.+)$/gm, '<li>$1</li>')
    .replace(/(<li>.*<\\/li>\\n?)+/g, '<ul>$&</ul>')
    .replace(/^\\d+\\. (.+)$/gm, '<li>$1</li>')
    .replace(/^> (.+)$/gm, '<blockquote>$1</blockquote>')
    .replace(/^---$/gm, '<hr>')
    .replace(/\\n\\n/g, '</p><p>')
    .replace(/\\n/g, '<br>');
}

async function loadDocs() {
  try {
    const r = await fetch('/api/docs');
    const d = await r.json();
    docsData = d.docs || [];
    
    // 渲染导航
    $('#docsNav').innerHTML = docsData.map((doc, i) => 
      '<a class="docs-nav-item' + (i === 0 ? ' active' : '') + '" data-id="' + doc.id + '" onclick="showDoc(\\'' + doc.id + '\\')">' + doc.title + '</a>'
    ).join('');
    
    // 显示第一个文档
    if (docsData.length > 0) {
      showDoc(docsData[0].id);
    }
  } catch (e) {
    $('#docsContent').innerHTML = '<p style="color:var(--error)">加载文档失败</p>';
  }
}

async function showDoc(id) {
  // 更新导航状态
  $$('.docs-nav-item').forEach(item => {
    item.classList.toggle('active', item.dataset.id === id);
  });
  
  // 获取文档内容
  try {
    const r = await fetch('/api/docs/' + id);
    const d = await r.json();
    currentDoc = d;
    $('#docsContent').innerHTML = renderMarkdown(d.content);
  } catch (e) {
    $('#docsContent').innerHTML = '<p style="color:var(--error)">'+_('docs.loadFailed')+'</p>';
  }
}

// 页面加载时加载文档
loadDocs();
'''

JS_STATS = '''
// Stats
async function loadStats(){
  try{
    const r=await fetch('/api/stats');
    const d=await r.json();
    $('#statsGrid').innerHTML=`
      <div class="stat-item"><div class="stat-value">${d.total_requests}</div><div class="stat-label">${_('monitor.totalRequests')}</div></div>
      <div class="stat-item"><div class="stat-value">${d.total_errors}</div><div class="stat-label">${_('monitor.errorCount')}</div></div>
      <div class="stat-item"><div class="stat-value">${d.error_rate}</div><div class="stat-label">${_('monitor.errorRate')}</div></div>
      <div class="stat-item"><div class="stat-value">${d.accounts_available}/${d.accounts_total}</div><div class="stat-label">${_('monitor.availableAccounts')}</div></div>
      <div class="stat-item"><div class="stat-value">${d.accounts_cooldown||0}</div><div class="stat-label">${_('monitor.cooldownAccounts')}</div></div>
    `;
  }catch(e){console.error(e)}
}

// Quota
async function loadQuota(){
  try{
    const r=await fetch('/api/quota');
    const d=await r.json();
    if(d.exceeded_credentials&&d.exceeded_credentials.length>0){
      $('#quotaStatus').innerHTML=d.exceeded_credentials.map(c=>`
        <div style="display:flex;justify-content:space-between;align-items:center;padding:0.5rem;background:var(--bg);border-radius:4px;margin-bottom:0.5rem">
          <span><span class="badge warn">${_('accounts.cooldown')}</span> ${c.credential_id}</span>
          <span style="color:var(--muted);font-size:0.8rem">${_('monitor.remaining')} ${c.remaining_seconds}${_('time.seconds')}</span>
          <button class="secondary small" onclick="restoreAccount('${c.credential_id}')">${_('common.restore')}</button>
        </div>
      `).join('');
    }else{
      $('#quotaStatus').innerHTML='<p style="color:var(--muted)">'+_('monitor.noCooldown')+'</p>';
    }
  }catch(e){console.error(e)}
}

// Speedtest
async function runSpeedtest(){
  $('#speedtestBtn').disabled=true;
  $('#speedtestResult').textContent=_('monitor.testing');
  try{
    const r=await fetch('/api/speedtest',{method:'POST'});
    const d=await r.json();
    $('#speedtestResult').textContent=d.ok?`${_('monitor.latency')}: ${d.latency_ms.toFixed(0)}ms (${d.account_id})`:_('monitor.testFailed')+': '+d.error;
  }catch(e){$('#speedtestResult').textContent=_('monitor.testFailed')}
  $('#speedtestBtn').disabled=false;
}
'''

JS_LOGS = '''
// Logs
let logsData = [];
let logsFilter = 'all';

async function loadLogs(){
  try{
    const r=await fetch('/api/logs?limit=100');
    const d=await r.json();
    logsData = d.logs || [];
    updateLogsSummary();
    renderLogs();
  }catch(e){console.error(e)}
}

function updateLogsSummary(){
  const total = logsData.length;
  const success = logsData.filter(l => l.status < 400).length;
  const errors = logsData.filter(l => l.status >= 400).length;
  const avgTime = total > 0 ? (logsData.reduce((sum, l) => sum + (l.duration_ms || 0), 0) / total).toFixed(0) : 0;

  $('#logsTotal').textContent = total;
  $('#logsSuccess').textContent = success;
  $('#logsErrors').textContent = errors;
  $('#logsAvgTime').textContent = avgTime + 'ms';
}

function filterLogs(filter){
  logsFilter = filter;
  $$('.logs-filter-chip').forEach(chip => {
    chip.classList.toggle('active', chip.dataset.filter === filter);
  });
  renderLogs();
}

function renderLogs(){
  let filtered = logsData;
  if(logsFilter === 'success') filtered = logsData.filter(l => l.status < 400);
  else if(logsFilter === 'error') filtered = logsData.filter(l => l.status >= 400);

  if(filtered.length === 0){
    $('#logsList').innerHTML = '';
    $('#logsEmpty').style.display = 'flex';
    return;
  }

  $('#logsEmpty').style.display = 'none';
  $('#logsList').innerHTML = filtered.map(l => {
    const statusClass = l.status < 400 ? 'success' : l.status < 500 ? 'warn' : 'error';
    const time = new Date(l.timestamp * 1000).toLocaleTimeString();
    const duration = (l.duration_ms || 0).toFixed(0);
    return `
      <div class="logs-item" onclick="showLogDetail(${l.timestamp})">
        <div class="logs-item-status ${statusClass}"></div>
        <div class="logs-item-main">
          <div class="logs-item-path">${escapeHtml(l.path)}</div>
          <div class="logs-item-meta">
            <span>${time}</span>
            <span>${l.model || '-'}</span>
            <span>${l.account_id || '-'}</span>
          </div>
        </div>
        <div class="logs-item-right">
          <span class="logs-item-duration">${duration}ms</span>
          <span class="logs-item-code ${statusClass}">${l.status}</span>
        </div>
      </div>
    `;
  }).join('');
}

async function clearLogs(){
  if(!confirm('确定清空所有日志记录？')) return;
  try{
    await fetch('/api/logs', {method: 'DELETE'});
    logsData = [];
    updateLogsSummary();
    renderLogs();
  }catch(e){alert('清空失败: ' + e.message)}
}

function showLogDetail(timestamp){
  const log = logsData.find(l => l.timestamp === timestamp);
  if(!log) return;
  alert(`路径: ${log.path}\\n状态: ${log.status}\\n模型: ${log.model || '-'}\\n账号: ${log.account_id || '-'}\\n耗时: ${log.duration_ms?.toFixed(0) || 0}ms\\n时间: ${new Date(log.timestamp * 1000).toLocaleString()}`);
}
'''


JS_ACCOUNTS = '''
// Accounts
async function loadAccounts(){
  try{
    const r=await fetch('/api/accounts');
    const d=await r.json();
    if(!d.accounts||d.accounts.length===0){
      $('#accountList').innerHTML='<p style="color:var(--muted)">'+_('accounts.noAccounts')+'</p>';
      return;
    }
    $('#accountList').innerHTML=d.accounts.map(a=>{
      const statusBadge=a.status==='active'?'success':a.status==='cooldown'?'warn':a.status==='suspended'?'error':'error';
      const statusTextMap={active:_('accounts.available'),cooldown:_('accounts.cooldown'),unhealthy:_('accounts.unhealthy'),disabled:_('common.disabled'),suspended:_('accounts.suspended')};
      const statusText=statusTextMap[a.status]||a.status;
      const authBadge=(a.auth_method||'').toLowerCase()==='idc'?'info':'success';
      const authText=(a.auth_method||'').toLowerCase()==='idc'?'IdC':'Social';
      const tokenStatus=a.token_expired?_('accounts.tokenExpired'):a.token_expiring_soon?_('accounts.tokenExpiring'):_('accounts.tokenValid');
      const tokenBadge=a.token_expired?'error':a.token_expiring_soon?'warn':'success';
      return `
        <div class="account-card">
          <div class="account-header">
            <div class="account-name">
              <span class="badge ${statusBadge}">${statusText}</span>
              <span class="badge ${authBadge}">${authText}</span>
              <span>${a.name}</span>
            </div>
            <span style="color:var(--muted);font-size:0.75rem">${a.id}</span>
          </div>
          <div class="account-meta">
            <div class="account-meta-item"><span>${_('accounts.requests')}</span><span>${a.request_count}</span></div>
            <div class="account-meta-item"><span>${_('accounts.errors')}</span><span>${a.error_count}</span></div>
            <div class="account-meta-item"><span>${_('accounts.token')}</span><span class="badge ${tokenBadge}">${tokenStatus}</span></div>
            ${a.cooldown_remaining?`<div class="account-meta-item"><span>${_('accounts.cooldown')}</span><span>${a.cooldown_remaining}s</span></div>`:''}
          </div>
          <div id="usage-${a.id}" class="account-usage" style="display:none;margin-top:0.75rem;padding:0.75rem;background:var(--bg);border-radius:6px"></div>
          <div class="account-actions">
            <button class="secondary small" onclick="queryUsage('${a.id}')">${_('accounts.queryUsage')}</button>
            <button class="secondary small" onclick="refreshToken('${a.id}')">${_('accounts.refreshToken')}</button>
            <button class="secondary small" onclick="viewAccountDetail('${a.id}')">${_('accounts.details')}</button>
            ${a.status==='cooldown'?`<button class="secondary small" onclick="restoreAccount('${a.id}')">${_('accounts.restore')}</button>`:''}
            <button class="secondary small" onclick="toggleAccount('${a.id}')">${a.enabled?_('common.disabled'):_('common.enabled')}</button>
            <button class="secondary small" onclick="deleteAccount('${a.id}')" style="color:var(--error)">${_('common.delete')}</button>
          </div>
        </div>
      `;
    }).join('');
  }catch(e){console.error(e)}
}

async function queryUsage(id){
  const usageDiv=$('#usage-'+id);
  usageDiv.style.display='block';
  usageDiv.innerHTML='<span style="color:var(--muted)">查询中...</span>';
  try{
    const r=await fetch('/api/accounts/'+id+'/usage');
    const d=await r.json();
    if(d.ok){
      const u=d.usage;
      const pct=u.usage_limit>0?((u.current_usage/u.usage_limit)*100).toFixed(1):0;
      const barColor=u.is_low_balance?'var(--error)':'var(--success)';
      usageDiv.innerHTML=`
        <div style="display:flex;justify-content:space-between;margin-bottom:0.5rem">
          <span style="font-weight:500">${u.subscription_title}</span>
          <span class="badge ${u.is_low_balance?'error':'success'}">${u.is_low_balance?'余额不足':'正常'}</span>
        </div>
        <div style="background:var(--border);border-radius:4px;height:8px;margin-bottom:0.5rem;overflow:hidden">
          <div style="background:${barColor};height:100%;width:${pct}%;transition:width 0.3s"></div>
        </div>
        <div style="display:grid;grid-template-columns:repeat(2,1fr);gap:0.5rem;font-size:0.8rem">
          <div><span style="color:var(--muted)">已用:</span> ${u.current_usage.toFixed(2)}</div>
          <div><span style="color:var(--muted)">总额:</span> ${u.usage_limit.toFixed(2)}</div>
          <div><span style="color:var(--muted)">余额:</span> ${u.balance.toFixed(2)}</div>
          <div><span style="color:var(--muted)">使用率:</span> ${pct}%</div>
        </div>
      `;
    }else if(d.unsupported){
      // IdC 认证暂不支持用量查询
      usageDiv.innerHTML=`
        <div style="display:flex;align-items:center;gap:0.5rem">
          <span class="badge warn">不支持</span>
          <span style="color:var(--muted)">IdC 认证暂不支持用量查询</span>
        </div>
        <div style="margin-top:0.5rem;font-size:0.8rem;color:var(--muted)">
          AWS IdC (IAM Identity Center) 登录的账号目前无法通过 API 查询用量信息。
          您可以在 AWS 控制台查看用量。
        </div>
      `;
    }else{
      usageDiv.innerHTML=`<span style="color:var(--error)">查询失败: ${d.error}</span>`;
    }
  }catch(e){
    usageDiv.innerHTML=`<span style="color:var(--error)">查询失败: ${e.message}</span>`;
  }
}

async function refreshToken(id){
  try{
    const r=await fetch('/api/accounts/'+id+'/refresh',{method:'POST'});
    const d=await r.json();
    alert(d.ok?'刷新成功':'刷新失败: '+d.message);
    loadAccounts();
  }catch(e){alert('刷新失败: '+e.message)}
}

async function refreshAllTokens(){
  try{
    const r=await fetch('/api/accounts/refresh-all',{method:'POST'});
    const d=await r.json();
    alert(`刷新完成: ${d.refreshed} 个账号`);
    loadAccounts();
  }catch(e){alert('刷新失败: '+e.message)}
}

async function restoreAccount(id){
  try{
    await fetch('/api/accounts/'+id+'/restore',{method:'POST'});
    loadAccounts();
    loadQuota();
  }catch(e){alert('恢复失败: '+e.message)}
}

async function viewAccountDetail(id){
  try{
    const r=await fetch('/api/accounts/'+id);
    const d=await r.json();
    alert(`账号: ${d.name}\\nID: ${d.id}\\n状态: ${d.status}\\n请求数: ${d.request_count}\\n错误数: ${d.error_count}`);
  }catch(e){alert('获取详情失败: '+e.message)}
}

async function toggleAccount(id){
  await fetch('/api/accounts/'+id+'/toggle',{method:'POST'});
  loadAccounts();
}

async function deleteAccount(id){
  if(confirm('确定删除此账号?')){
    await fetch('/api/accounts/'+id,{method:'DELETE'});
    loadAccounts();
  }
}

function showAddAccount(){
  const path=prompt('输入 Token 文件路径:');
  if(path){
    const name=prompt('账号名称:','账号');
    fetch('/api/accounts',{
      method:'POST',
      headers:{'Content-Type':'application/json'},
      body:JSON.stringify({name,token_path:path})
    }).then(r=>r.json()).then(d=>{
      if(d.ok)loadAccounts();
      else alert(d.detail||'添加失败');
    });
  }
}

async function scanTokens(){
  try{
    const r=await fetch('/api/token/scan');
    const d=await r.json();
    const panel=$('#scanResults');
    const list=$('#scanList');
    if(d.tokens&&d.tokens.length>0){
      panel.style.display='block';
      list.innerHTML=d.tokens.map(t=>{
        const path=encodeURIComponent(t.path||'');
        const name=encodeURIComponent(t.name||'');
        return `
        <div style="display:flex;justify-content:space-between;align-items:center;padding:0.75rem;border:1px solid var(--border);border-radius:6px;margin-bottom:0.5rem">
          <div>
            <div>${t.name}</div>
            <div style="color:var(--muted);font-size:0.75rem">${t.path}</div>
          </div>
          ${t.already_added?'<span class="badge info">已添加</span>':`<button class="secondary small" data-path="${path}" data-name="${name}" onclick="addFromScan(decodeURIComponent(this.dataset.path),decodeURIComponent(this.dataset.name))">添加</button>`}
        </div>
        `;
      }).join('');
    }else{
      alert('未找到 Token 文件');
    }
  }catch(e){alert('扫描失败: '+e.message)}
}

async function addFromScan(path,name){
  try{
    const r=await fetch('/api/token/add-from-scan',{
      method:'POST',
      headers:{'Content-Type':'application/json'},
      body:JSON.stringify({path,name})
    });
    const d=await r.json();
    if(d.ok){
      loadAccounts();
      scanTokens();
    }else{
      alert(d.detail||'添加失败');
    }
  }catch(e){alert('添加失败: '+e.message)}
}

async function checkTokens(){
  try{
    const r=await fetch('/api/token/refresh-check',{method:'POST'});
    const d=await r.json();
    let msg='Token 状态:\\n\\n';
    (d.accounts||[]).forEach(a=>{
      const status=a.valid?'✅ 有效':'❌ 无效';
      msg+=`${a.name}: ${status}\\n`;
    });
    alert(msg);
  }catch(e){alert('检查失败: '+e.message)}
}

// 远程登录链接
let remoteLoginPollTimer=null;

async function createRemoteLogin(){
  try{
    const r=await fetch('/api/remote-login/create',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({})});
    const d=await r.json();
    if(!d.ok){alert('创建失败: '+d.error);return;}
    $('#remoteLoginPanel').style.display='block';
    $('#remoteLoginContent').innerHTML=`
      <div style="text-align:center;padding:1rem">
        <p style="margin-bottom:1rem">将此链接发送到有浏览器的机器上完成登录：</p>
        <div style="background:var(--bg);padding:1rem;border-radius:8px;margin-bottom:1rem;word-break:break-all;font-family:monospace;font-size:0.875rem">${d.login_url}</div>
        <button onclick="copy('${d.login_url}')">复制链接</button>
        <p style="color:var(--muted);font-size:0.75rem;margin-top:1rem">链接有效期 10 分钟</p>
        <p style="color:var(--muted);font-size:0.875rem;margin-top:0.5rem" id="remoteLoginStatus">等待登录...</p>
      </div>
    `;
    startRemoteLoginPoll(d.session_id);
  }catch(e){alert('创建失败: '+e.message)}
}

function startRemoteLoginPoll(sessionId){
  if(remoteLoginPollTimer)clearInterval(remoteLoginPollTimer);
  remoteLoginPollTimer=setInterval(async()=>{
    try{
      const r=await fetch('/api/remote-login/'+sessionId+'/status');
      const d=await r.json();
      if(d.status==='completed'){
        $('#remoteLoginStatus').textContent='✅ 登录成功！';
        $('#remoteLoginStatus').style.color='var(--success)';
        clearInterval(remoteLoginPollTimer);
        setTimeout(()=>{$('#remoteLoginPanel').style.display='none';loadAccounts();},1500);
      }else if(d.status==='failed'){
        $('#remoteLoginStatus').textContent='❌ 登录失败';
        $('#remoteLoginStatus').style.color='var(--error)';
        clearInterval(remoteLoginPollTimer);
      }
    }catch(e){}
  },3000);
}

// 手动添加 Token
function showManualAdd(){
  $('#manualAddPanel').style.display='block';
  $('#manualName').value='';
  $('#manualAccessToken').value='';
  $('#manualRefreshToken').value='';
}

async function submitManualToken(){
  const name=$('#manualName').value||'手动添加账号';
  const accessToken=$('#manualAccessToken').value.trim();
  const refreshToken=$('#manualRefreshToken').value.trim();
  if(!accessToken){alert('请输入 Access Token');return;}
  try{
    const r=await fetch('/api/accounts/manual',{
      method:'POST',
      headers:{'Content-Type':'application/json'},
      body:JSON.stringify({name,access_token:accessToken,refresh_token:refreshToken})
    });
    const d=await r.json();
    if(d.ok){
      alert('添加成功');
      $('#manualAddPanel').style.display='none';
      loadAccounts();
    }else{
      alert(d.detail||'添加失败');
    }
  }catch(e){alert('添加失败: '+e.message)}
}

// 导出账号
async function exportAccounts(){
  try{
    const r=await fetch('/api/accounts/export');
    const d=await r.json();
    if(!d.ok){alert('导出失败');return;}
    const blob=new Blob([JSON.stringify(d,null,2)],{type:'application/json'});
    const url=URL.createObjectURL(blob);
    const a=document.createElement('a');
    a.href=url;
    a.download='kiro-accounts-'+new Date().toISOString().slice(0,10)+'.json';
    a.click();
  }catch(e){alert('导出失败: '+e.message)}
}

// 导入账号
function importAccounts(){
  const input=document.createElement('input');
  input.type='file';
  input.accept='.json';
  input.onchange=async(e)=>{
    const file=e.target.files[0];
    if(!file)return;
    try{
      const text=await file.text();
      const data=JSON.parse(text);
      const r=await fetch('/api/accounts/import',{
        method:'POST',
        headers:{'Content-Type':'application/json'},
        body:JSON.stringify(data)
      });
      const d=await r.json();
      if(d.ok){
        alert(`导入成功: ${d.imported} 个账号`+(d.errors?.length?`\\n错误: ${d.errors.join(', ')}`:''));
        loadAccounts();
      }else{
        alert('导入失败');
      }
    }catch(e){alert('导入失败: '+e.message)}
  };
  input.click();
}
'''

JS_LOGIN = '''
// Kiro 在线登录
let loginPollTimer=null;
let selectedBrowser='default';

async function showLoginOptions(){
  try{
    const r=await fetch('/api/browsers');
    const d=await r.json();
    const browsers=d.browsers||[];
    if(browsers.length>0){
      $('#browserList').innerHTML=browsers.map(b=>`
        <button class="${b.id==='default'?'':'secondary'} small" onclick="selectBrowser('${b.id}',this)" data-browser="${b.id}">${b.name}</button>
      `).join('');
    }
    selectedBrowser='default';
    $('#loginOptions').style.display='block';
  }catch(e){
    $('#loginOptions').style.display='block';
  }
}

function selectBrowser(id,btn){
  selectedBrowser=id;
  $$('#browserList button').forEach(b=>b.classList.add('secondary'));
  btn.classList.remove('secondary');
}

async function startSocialLogin(provider){
  const incognito=$('#incognitoMode')?.checked||false;
  $('#loginOptions').style.display='none';
  try{
    const r=await fetch('/api/kiro/social/start',{
      method:'POST',
      headers:{'Content-Type':'application/json'},
      body:JSON.stringify({provider,browser:selectedBrowser,incognito})
    });
    const d=await r.json();
    if(!d.ok){alert('启动登录失败: '+d.error);return;}
    showSocialLoginPanel(d.provider);
  }catch(e){alert('启动登录失败: '+e.message)}
}

function showSocialLoginPanel(provider){
  $('#loginPanel').style.display='block';
  $('#loginContent').innerHTML=`
    <div style="text-align:center;padding:1rem">
      <p style="margin-bottom:1rem">正在使用 ${provider} 登录...</p>
      <p style="color:var(--muted);font-size:0.875rem">请在浏览器中完成授权</p>
      <p style="color:var(--muted);font-size:0.875rem;margin-top:1rem">授权完成后，请将浏览器地址栏中的完整 URL 粘贴到下方：</p>
      <input type="text" id="callbackUrl" placeholder="粘贴回调 URL..." style="width:100%;margin-top:0.5rem">
      <button onclick="handleSocialCallback()" style="margin-top:0.5rem">提交</button>
      <p style="color:var(--muted);font-size:0.75rem;margin-top:0.5rem" id="loginStatus"></p>
    </div>
  `;
}

async function handleSocialCallback(){
  const url=$('#callbackUrl').value;
  if(!url){alert('请粘贴回调 URL');return;}
  try{
    const urlObj=new URL(url);
    const code=urlObj.searchParams.get('code');
    const state=urlObj.searchParams.get('state');
    if(!code||!state){alert('无效的回调 URL');return;}
    $('#loginStatus').textContent='正在交换 Token...';
    const r=await fetch('/api/kiro/social/exchange',{
      method:'POST',
      headers:{'Content-Type':'application/json'},
      body:JSON.stringify({code,state})
    });
    const d=await r.json();
    if(d.ok&&d.completed){
      $('#loginStatus').textContent='✅ '+d.message;
      $('#loginStatus').style.color='var(--success)';
      setTimeout(()=>{$('#loginPanel').style.display='none';loadAccounts();},1500);
    }else{
      $('#loginStatus').textContent='❌ '+(d.error||'登录失败');
      $('#loginStatus').style.color='var(--error)';
    }
  }catch(e){alert('处理回调失败: '+e.message)}
}

async function startAwsLogin(){
  $('#loginOptions').style.display='none';
  startKiroLogin(selectedBrowser);
}

async function startKiroLogin(browser='default'){
  const incognito=$('#incognitoMode')?.checked||false;
  try{
    const r=await fetch('/api/kiro/login/start',{
      method:'POST',
      headers:{'Content-Type':'application/json'},
      body:JSON.stringify({browser,incognito})
    });
    const d=await r.json();
    if(!d.ok){alert('启动登录失败: '+d.error);return;}
    showLoginPanel(d);
    startLoginPoll();
  }catch(e){alert('启动登录失败: '+e.message)}
}

function showLoginPanel(data){
  $('#loginPanel').style.display='block';
  $('#loginContent').innerHTML=`
    <div style="text-align:center;padding:1rem">
      <p style="margin-bottom:1rem">请在浏览器中完成 AWS Builder ID 授权：</p>
      <div style="font-size:2rem;font-weight:bold;letter-spacing:0.5rem;padding:1rem;background:var(--bg);border-radius:8px;margin-bottom:1rem">${data.user_code}</div>
      <p style="margin-bottom:1rem">
        <a href="${data.verification_uri}" target="_blank" style="color:var(--info);text-decoration:underline">点击打开授权页面</a>
        <button class="secondary small" style="margin-left:0.5rem" onclick="copy('${data.verification_uri}')">复制链接</button>
      </p>
      <p style="color:var(--muted);font-size:0.875rem">授权码有效期: ${Math.floor(data.expires_in/60)} 分钟</p>
      <p style="color:var(--muted);font-size:0.875rem;margin-top:0.5rem" id="loginStatus">等待授权...</p>
    </div>
  `;
}

function startLoginPoll(){
  if(loginPollTimer)clearInterval(loginPollTimer);
  loginPollTimer=setInterval(pollLogin,3000);
}

async function pollLogin(){
  try{
    const r=await fetch('/api/kiro/login/poll');
    const d=await r.json();
    if(!d.ok){$('#loginStatus').textContent='错误: '+d.error;stopLoginPoll();return;}
    if(d.completed){
      $('#loginStatus').textContent='✅ 登录成功！';
      $('#loginStatus').style.color='var(--success)';
      stopLoginPoll();
      setTimeout(()=>{$('#loginPanel').style.display='none';loadAccounts();},1500);
    }
  }catch(e){$('#loginStatus').textContent='轮询失败: '+e.message}
}

function stopLoginPoll(){
  if(loginPollTimer){clearInterval(loginPollTimer);loginPollTimer=null;}
}

async function cancelKiroLogin(){
  stopLoginPoll();
  await fetch('/api/kiro/login/cancel',{method:'POST'});
  $('#loginPanel').style.display='none';
}
'''


JS_FLOWS = '''
// Flow Monitor
async function loadFlowStats(){
  try{
    const r=await fetch('/api/flows/stats');
    const d=await r.json();
    $('#flowStatsGrid').innerHTML=`
      <div class="stat-item"><div class="stat-value">${d.total_flows}</div><div class="stat-label">${_('flows.totalRequests')}</div></div>
      <div class="stat-item"><div class="stat-value">${d.completed}</div><div class="stat-label">${_('flows.completed')}</div></div>
      <div class="stat-item"><div class="stat-value">${d.errors}</div><div class="stat-label">${_('flows.error')}</div></div>
      <div class="stat-item"><div class="stat-value">${d.error_rate}</div><div class="stat-label">${_('flows.errorRate')}</div></div>
      <div class="stat-item"><div class="stat-value">${d.avg_duration_ms.toFixed(0)}ms</div><div class="stat-label">${_('flows.avgLatency')}</div></div>
      <div class="stat-item"><div class="stat-value">${d.total_tokens_in}</div><div class="stat-label">${_('flows.inputTokens')}</div></div>
      <div class="stat-item"><div class="stat-value">${d.total_tokens_out}</div><div class="stat-label">${_('flows.outputTokens')}</div></div>
    `;
  }catch(e){console.error(e)}
}

function clearFlowFilters(){
  $('#flowProtocol').value='';
  $('#flowState').value='';
  $('#flowSearch').value='';
  loadFlows();
}

async function loadFlows(){
  try{
    const protocol=$('#flowProtocol').value;
    const state=$('#flowState').value;
    const search=$('#flowSearch').value;
    let url='/api/flows?limit=50';
    if(protocol)url+=`&protocol=${protocol}`;
    if(state)url+=`&state=${state}`;
    if(search)url+=`&search=${encodeURIComponent(search)}`;
    const r=await fetch(url);
    const d=await r.json();
    if(!d.flows||d.flows.length===0){
      $('#flowList').innerHTML='<p style="color:var(--muted)">'+_('flows.noRecords')+'</p>';
      return;
    }
    $('#flowList').innerHTML=d.flows.map(f=>{
      const stateBadge={completed:'success',error:'error',streaming:'info',pending:'warn'}[f.state]||'info';
      const stateTextMap={completed:_('flows.completed'),error:_('flows.error'),streaming:_('flows.streaming'),pending:_('flows.pending')};
      const stateText=stateTextMap[f.state]||f.state;
      const time=new Date(f.timing.created_at*1000).toLocaleTimeString();
      const duration=f.timing.duration_ms?f.timing.duration_ms.toFixed(0)+'ms':'-';
      const model=f.request?.model||'-';
      const tokens=f.response?.usage?(f.response.usage.input_tokens+'/'+f.response.usage.output_tokens):'-';
      return `
        <div style="display:flex;justify-content:space-between;align-items:center;padding:0.75rem;border:1px solid var(--border);border-radius:6px;margin-bottom:0.5rem;cursor:pointer" onclick="viewFlow('${f.id}')">
          <div style="flex:1">
            <div style="display:flex;align-items:center;gap:0.5rem">
              <span class="badge ${stateBadge}">${stateText}</span>
              <span style="font-weight:500">${model}</span>
              ${f.bookmarked?'<span style="color:var(--warn)">★</span>':''}
            </div>
            <div style="color:var(--muted);font-size:0.75rem;margin-top:0.25rem">
              ${time} · ${duration} · ${tokens} tokens · ${f.protocol}
            </div>
          </div>
          <button class="secondary small" onclick="event.stopPropagation();toggleBookmark('${f.id}',${!f.bookmarked})">${f.bookmarked?_('flows.unbookmark'):_('flows.bookmark')}</button>
        </div>
      `;
    }).join('');
  }catch(e){console.error(e)}
}

async function viewFlow(id){
  try{
    const r=await fetch('/api/flows/'+id);
    const f=await r.json();
    let html=`<div style="margin-bottom:1rem"><strong>ID:</strong> ${f.id}<br><strong>协议:</strong> ${f.protocol}<br><strong>状态:</strong> ${f.state}<br><strong>时间:</strong> ${new Date(f.timing.created_at*1000).toLocaleString()}<br><strong>延迟:</strong> ${f.timing.duration_ms?f.timing.duration_ms.toFixed(0)+'ms':'N/A'}</div>`;
    if(f.request){
      html+=`<h4 style="margin-bottom:0.5rem">请求</h4><div style="margin-bottom:1rem"><strong>模型:</strong> ${f.request.model}<br><strong>流式:</strong> ${f.request.stream?'是':'否'}</div>`;
    }
    if(f.response){
      html+=`<h4 style="margin-top:1rem;margin-bottom:0.5rem">响应</h4><div><strong>状态码:</strong> ${f.response.status_code}<br><strong>Token:</strong> ${f.response.usage?.input_tokens||0} in / ${f.response.usage?.output_tokens||0} out</div>`;
    }
    if(f.error){
      html+=`<h4 style="margin-top:1rem;margin-bottom:0.5rem;color:var(--error)">错误</h4><div><strong>类型:</strong> ${f.error.type}<br><strong>消息:</strong> ${f.error.message}</div>`;
    }
    $('#flowDetailContent').innerHTML=html;
    $('#flowDetail').style.display='block';
  }catch(e){alert('获取详情失败: '+e.message)}
}

async function toggleBookmark(id,bookmarked){
  await fetch('/api/flows/'+id+'/bookmark',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({bookmarked})});
  loadFlows();
}

async function exportFlows(){
  try{
    const r=await fetch('/api/flows/export',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({format:'json'})});
    const d=await r.json();
    const blob=new Blob([d.content],{type:'application/json'});
    const url=URL.createObjectURL(blob);
    const a=document.createElement('a');
    a.href=url;
    a.download='flows_'+new Date().toISOString().slice(0,10)+'.json';
    a.click();
  }catch(e){alert('导出失败: '+e.message)}
}
'''

JS_SETTINGS = '''
// 设置页面

// 策略警告信息 - 使用 i18n
function getStrategyWarnings() {
  return {
    error_retry: {
      title: _('warning.errorRetry.title'),
      message: _('warning.errorRetry.message')
    },
    auto_truncate: {
      title: _('warning.autoTruncate.title'),
      message: _('warning.autoTruncate.message')
    },
    smart_summary: {
      title: _('warning.smartSummary.title'),
      message: _('warning.smartSummary.message')
    },
    pre_estimate: {
      title: _('warning.preEstimate.title'),
      message: _('warning.preEstimate.message')
    }
  };
}

function onStrategyChange(strategy, checked) {
  const strategyWarnings = getStrategyWarnings();
  if (!checked && strategyWarnings[strategy]) {
    const warning = strategyWarnings[strategy];
    const confirmed = confirm(warning.title + '\\n\\n' + warning.message.replace(/<[^>]+>/g, ''));
    if (!confirmed) {
      // 用户取消，恢复勾选
      if (strategy === 'error_retry') $('#strategyErrorRetry').checked = true;
      else if (strategy === 'auto_truncate') $('#strategyAutoTruncate').checked = true;
      else if (strategy === 'smart_summary') $('#strategySmartSummary').checked = true;
      else if (strategy === 'pre_estimate') $('#strategyPreEstimate').checked = true;
      return;
    }
  }
  // 显示/隐藏摘要选项
  $('#summaryOptions').style.display = $('#strategySmartSummary').checked ? 'block' : 'none';
  updateHistoryConfig();
}

async function loadHistoryConfig(){
  try{
    const r=await fetch('/api/settings/history');
    const d=await r.json();
    // 默认启用错误重试
    const strategies = d.strategies || ['error_retry'];
    $('#strategyAutoTruncate').checked=strategies.includes('auto_truncate');
    $('#strategySmartSummary').checked=strategies.includes('smart_summary');
    $('#strategyErrorRetry').checked=strategies.includes('error_retry');
    $('#strategyPreEstimate').checked=strategies.includes('pre_estimate');
    $('#maxMessages').value=d.max_messages||30;
    $('#maxChars').value=d.max_chars||150000;
    $('#retryMaxMessages').value=d.retry_max_messages||20;
    $('#maxRetries').value=d.max_retries||2;
    $('#summaryKeepRecent').value=d.summary_keep_recent||10;
    $('#summaryThreshold').value=d.summary_threshold||100000;
    $('#summaryCacheEnabled').checked=d.summary_cache_enabled!==false;
    $('#summaryCacheDeltaMessages').value=d.summary_cache_min_delta_messages||3;
    $('#summaryCacheDeltaChars').value=d.summary_cache_min_delta_chars||4000;
    $('#summaryCacheMaxAge').value=d.summary_cache_max_age_seconds||180;
    $('#addWarningHeader').checked=d.add_warning_header!==false;
    // 显示/隐藏摘要选项
    $('#summaryOptions').style.display=$('#strategySmartSummary').checked?'block':'none';
  }catch(e){console.error('加载配置失败:',e)}
}

async function updateHistoryConfig(){
  const strategies=[];
  if($('#strategyAutoTruncate').checked)strategies.push('auto_truncate');
  if($('#strategySmartSummary').checked)strategies.push('smart_summary');
  if($('#strategyErrorRetry').checked)strategies.push('error_retry');
  if($('#strategyPreEstimate').checked)strategies.push('pre_estimate');
  if(strategies.length===0)strategies.push('none');
  // 显示/隐藏摘要选项
  $('#summaryOptions').style.display=$('#strategySmartSummary').checked?'block':'none';
  const config={
    strategies,
    max_messages:parseInt($('#maxMessages').value)||30,
    max_chars:parseInt($('#maxChars').value)||150000,
    retry_max_messages:parseInt($('#retryMaxMessages').value)||15,
    max_retries:parseInt($('#maxRetries').value)||2,
    summary_keep_recent:parseInt($('#summaryKeepRecent').value)||10,
    summary_threshold:parseInt($('#summaryThreshold').value)||100000,
    summary_cache_enabled:$('#summaryCacheEnabled').checked,
    summary_cache_min_delta_messages:parseInt($('#summaryCacheDeltaMessages').value)||3,
    summary_cache_min_delta_chars:parseInt($('#summaryCacheDeltaChars').value)||4000,
    summary_cache_max_age_seconds:parseInt($('#summaryCacheMaxAge').value)||180,
    add_warning_header:$('#addWarningHeader').checked
  };
  try{
    await fetch('/api/settings/history',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(config)});
  }catch(e){console.error('保存配置失败:',e)}
}

// 限速配置
async function loadRateLimitConfig(){
  try{
    const r=await fetch('/api/settings/rate-limit');
    const d=await r.json();
    $('#rateLimitEnabled').checked=d.enabled;
    $('#minRequestInterval').value=d.min_request_interval||0.5;
    $('#maxRequestsPerMinute').value=d.max_requests_per_minute||60;
    $('#globalMaxRequestsPerMinute').value=d.global_max_requests_per_minute||120;
    $('#quotaCooldownSeconds').value=d.quota_cooldown_seconds||30;
    // 更新统计
    const stats=d.stats||{};
    $('#rateLimitStats').innerHTML=`
      <div style="display:flex;justify-content:space-between;flex-wrap:wrap;gap:0.5rem">
        <span>${_('settings.status')}: <span class="badge ${d.enabled?'success':'warn'}">${d.enabled?_('common.enabled'):_('common.disabled')}</span></span>
        <span>${_('settings.globalRPM')}: ${stats.global_rpm||0}</span>
        <span>${_('settings.cooldownLabel')}: ${d.enabled?(d.quota_cooldown_seconds||30)+_('time.seconds'):_('common.disabled')}</span>
      </div>
    `;
  }catch(e){console.error('Load rate limit config failed:',e)}
}

async function updateRateLimitConfig(){
  const config={
    enabled:$('#rateLimitEnabled').checked,
    min_request_interval:parseFloat($('#minRequestInterval').value)||0.5,
    max_requests_per_minute:parseInt($('#maxRequestsPerMinute').value)||60,
    global_max_requests_per_minute:parseInt($('#globalMaxRequestsPerMinute').value)||120,
    quota_cooldown_seconds:parseInt($('#quotaCooldownSeconds').value)||30
  };
  try{
    await fetch('/api/settings/rate-limit',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(config)});
    loadRateLimitConfig();
  }catch(e){console.error('Save rate limit config failed:',e)}
}

// 页面加载时加载设置
loadHistoryConfig();
loadRateLimitConfig();
'''

JS_SCRIPTS = JS_UTILS + JS_TABS + JS_STATUS + JS_DOCS + JS_STATS + JS_LOGS + JS_ACCOUNTS + JS_LOGIN + JS_FLOWS + JS_SETTINGS


# ==================== 组装最终 HTML ====================
def get_html_page() -> str:
    """生成带有 i18n 翻译的 HTML 页面"""
    from .i18n import t, get_current_lang
    
    lang = get_current_lang()
    
    # 转义 JavaScript 字符串中的特殊字符
    def js_escape(s):
        return s.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n').replace('\r', '')
    
    # 生成 JavaScript 中的翻译函数
    js_i18n = f'''
// i18n 翻译
const LANG = "{lang}";
const I18N = {{
  "status.connected": "{js_escape(t('status.connected'))}",
  "status.noAccounts": "{js_escape(t('status.noAccounts'))}",
  "status.disconnected": "{js_escape(t('status.disconnected'))}",
  "status.failed": "{js_escape(t('status.failed'))}",
  "status.port": "{js_escape(t('status.port'))}",
  "status.running": "{js_escape(t('status.running'))}",
  "common.copied": "{js_escape(t('common.copied'))}",
  "common.enabled": "{js_escape(t('common.enabled'))}",
  "common.disabled": "{js_escape(t('common.disabled'))}",
  "common.delete": "{js_escape(t('common.delete'))}",
  "common.loading": "{js_escape(t('common.loading'))}",
  "common.restore": "{js_escape(t('accounts.restore'))}",
  "accounts.available": "{js_escape(t('accounts.available'))}",
  "accounts.cooldown": "{js_escape(t('accounts.cooldown'))}",
  "accounts.unhealthy": "{js_escape(t('accounts.unhealthy'))}",
  "accounts.suspended": "{js_escape(t('accounts.suspended'))}",
  "accounts.requests": "{js_escape(t('accounts.requests'))}",
  "accounts.errors": "{js_escape(t('accounts.errors'))}",
  "accounts.token": "{js_escape(t('accounts.token'))}",
  "accounts.tokenValid": "{js_escape(t('accounts.tokenValid'))}",
  "accounts.tokenExpiring": "{js_escape(t('accounts.tokenExpiring'))}",
  "accounts.tokenExpired": "{js_escape(t('accounts.tokenExpired'))}",
  "accounts.queryUsage": "{js_escape(t('accounts.queryUsage'))}",
  "accounts.refreshToken": "{js_escape(t('accounts.refreshToken'))}",
  "accounts.details": "{js_escape(t('accounts.details'))}",
  "accounts.restore": "{js_escape(t('accounts.restore'))}",
  "accounts.noAccounts": "{js_escape(t('accounts.noAccounts'))}",
  "accounts.scan": "{js_escape(t('accounts.scan'))}",
  "accounts.alreadyAdded": "{js_escape(t('accounts.alreadyAdded'))}",
  "msg.confirmDelete": "{js_escape(t('msg.confirmDelete'))}",
  "msg.refreshSuccess": "{js_escape(t('msg.refreshSuccess'))}",
  "msg.refreshFailed": "{js_escape(t('msg.refreshFailed'))}",
  "msg.scanFailed": "{js_escape(t('msg.scanFailed'))}",
  "msg.noTokensFound": "{js_escape(t('msg.noTokensFound'))}",
  "time.seconds": "{js_escape(t('time.seconds'))}",
  "time.minutes": "{js_escape(t('time.minutes'))}",
  "time.hours": "{js_escape(t('time.hours'))}",
  "monitor.totalRequests": "{js_escape(t('monitor.totalRequests'))}",
  "monitor.errorCount": "{js_escape(t('monitor.errorCount'))}",
  "monitor.errorRate": "{js_escape(t('monitor.errorRate') if t('monitor.errorRate') != 'monitor.errorRate' else 'Error Rate')}",
  "monitor.availableAccounts": "{js_escape(t('monitor.availableAccounts'))}",
  "monitor.cooldownAccounts": "{js_escape(t('accounts.cooldown'))}",
  "monitor.noCooldown": "{js_escape(t('monitor.noCooldown') if t('monitor.noCooldown') != 'monitor.noCooldown' else 'No accounts in cooldown')}",
  "monitor.testing": "{js_escape(t('monitor.testing') if t('monitor.testing') != 'monitor.testing' else 'Testing...')}",
  "monitor.testFailed": "{js_escape(t('monitor.testFailed') if t('monitor.testFailed') != 'monitor.testFailed' else 'Test failed')}",
  "monitor.latency": "{js_escape(t('monitor.latency') if t('monitor.latency') != 'monitor.latency' else 'Latency')}",
  "monitor.remaining": "{js_escape(t('monitor.remaining') if t('monitor.remaining') != 'monitor.remaining' else 'Remaining')}",
  "flows.totalRequests": "{js_escape(t('monitor.totalRequests'))}",
  "flows.completed": "{js_escape(t('flows.completed'))}",
  "flows.error": "{js_escape(t('flows.error'))}",
  "flows.errorRate": "{js_escape(t('monitor.errorRate') if t('monitor.errorRate') != 'monitor.errorRate' else 'Error Rate')}",
  "flows.avgLatency": "{js_escape(t('flows.avgLatency') if t('flows.avgLatency') != 'flows.avgLatency' else 'Avg Latency')}",
  "flows.inputTokens": "{js_escape(t('flows.inputTokens') if t('flows.inputTokens') != 'flows.inputTokens' else 'Input Tokens')}",
  "flows.outputTokens": "{js_escape(t('flows.outputTokens') if t('flows.outputTokens') != 'flows.outputTokens' else 'Output Tokens')}",
  "flows.noRecords": "{js_escape(t('flows.noRecords') if t('flows.noRecords') != 'flows.noRecords' else 'No request records')}",
  "flows.streaming": "{js_escape(t('flows.streaming'))}",
  "flows.pending": "{js_escape(t('flows.pending'))}",
  "flows.bookmark": "{js_escape(t('flows.bookmark') if t('flows.bookmark') != 'flows.bookmark' else 'Bookmark')}",
  "flows.unbookmark": "{js_escape(t('flows.unbookmark') if t('flows.unbookmark') != 'flows.unbookmark' else 'Unbookmark')}",
  "logs.path": "{js_escape(t('logs.path') if t('logs.path') != 'logs.path' else 'Path')}",
  "logs.status": "{js_escape(t('logs.status') if t('logs.status') != 'logs.status' else 'Status')}",
  "settings.status": "{js_escape(t('settings.status') if t('settings.status') != 'settings.status' else 'Status')}",
  "settings.globalRPM": "{js_escape(t('settings.globalRPM') if t('settings.globalRPM') != 'settings.globalRPM' else 'Global RPM')}",
  "settings.cooldownLabel": "{js_escape(t('settings.cooldownLabel') if t('settings.cooldownLabel') != 'settings.cooldownLabel' else '429 Cooldown')}",
  "settings.cooldownDisabled": "{js_escape(t('settings.cooldownDisabled') if t('settings.cooldownDisabled') != 'settings.cooldownDisabled' else '429 Cooldown: Disabled')}",
  "docs.loadFailed": "{js_escape(t('docs.loadFailed') if t('docs.loadFailed') != 'docs.loadFailed' else 'Failed to load document')}",
  "warning.errorRetry.title": "{'⚠️ Disable Error Retry Strategy' if lang == 'en' else '⚠️ 关闭错误重试策略'}",
  "warning.errorRetry.message": "{'When disabled, the proxy will not auto-truncate and retry when conversation history is too long. Manual fix: Use /clear in Claude Code.' if lang == 'en' else '关闭此策略后，当对话历史过长时，代理将不会自动截断重试。手动处理：在 Claude Code 中输入 /clear 清空历史。'}",
  "warning.autoTruncate.title": "{'⚠️ Disable Auto Truncate Strategy' if lang == 'en' else '⚠️ 关闭自动截断策略'}",
  "warning.autoTruncate.message": "{'When disabled, the proxy will not auto-truncate long history before sending. Recommend: Enable Error Retry if disabling this.' if lang == 'en' else '关闭此策略后，代理将不会在发送前自动截断过长的历史消息。建议：如果关闭此策略，请启用错误重试。'}",
  "warning.smartSummary.title": "{'Disable Smart Summary Strategy' if lang == 'en' else '关闭智能摘要策略'}",
  "warning.smartSummary.message": "{'When disabled, the proxy will not use AI to summarize early conversations. No extra API calls will be made.' if lang == 'en' else '关闭此策略后，代理将不会用 AI 生成早期对话摘要。不会产生额外的 API 调用。'}",
  "warning.preEstimate.title": "{'Disable Pre-estimate Strategy' if lang == 'en' else '关闭预估检测策略'}",
  "warning.preEstimate.message": "{'When disabled, the proxy will not estimate token count before sending. Recommend: Enable Error Retry if disabling this.' if lang == 'en' else '关闭此策略后，代理将不会在发送前预估 token 数量。建议：如果关闭此策略，请启用错误重试。'}"
}};
function _(key) {{ return I18N[key] || key; }}
'''
    
    # 替换 HTML 中的文本
    html_header = f'''
<header>
  <h1><img src="/assets/icon.svg" alt="KiroGate">KiroGate <span class="brand-badge">API Gateway</span></h1>
  <div class="status">
    <span class="status-dot" id="statusDot"></span>
    <span id="statusText">{t('status.checking')}</span>
    <span id="portInfo" style="margin-left:0.5rem;opacity:0.8"></span>
    <span id="uptime"></span>
  </div>
</header>

<div class="tabs">
  <div class="tab active" data-tab="help">{t('tab.help')}</div>
  <div class="tab" data-tab="flows">{t('tab.flows')}</div>
  <div class="tab" data-tab="monitor">{t('tab.monitor')}</div>
  <div class="tab" data-tab="accounts">{t('tab.accounts')}</div>
  <div class="tab" data-tab="logs">{t('tab.logs')}</div>
  <div class="tab" data-tab="api">API</div>
  <div class="tab" data-tab="settings">{t('tab.settings')}</div>
</div>
'''

    # 翻译静态 HTML 内容
    translations = {
        # Flows
        '>Flow 统计 <': f'>{t("flows.title")} <',
        '>流量监控<': f'>{t("flows.monitor")}<',
        '>全部<': f'>{t("flows.all")}<',
        '>完成<': f'>{t("flows.completed")}<',
        '>错误<': f'>{t("flows.error")}<',
        '>流式中<': f'>{t("flows.streaming")}<',
        '>等待中<': f'>{t("flows.pending")}<',
        'placeholder="输入关键词..."': f'placeholder="{t("flows.searchPlaceholder")}"',
        '>Flow 详情 <': f'>{t("flows.detail")} <',
        '>协议<': f'>{t("flows.protocol")}<',
        '>状态<': f'>{t("flows.state")}<',
        '>搜索<': f'>{t("common.search")}<',
        '>导出<': f'>{t("common.export")}<',
        '>刷新<': f'>{t("common.refresh")}<',
        '>关闭<': f'>{t("common.close")}<',
        '>清除<': f'>{t("flows.clear")}<',
        # Monitor
        '>服务状态 <': f'>{t("monitor.serviceStatus")} <',
        '>配额状态<': f'>{t("monitor.quotaStatus")}<',
        '>速度测试<': f'>{t("monitor.speedTest")}<',
        '>开始测试<': f'>{t("monitor.startTest")}<',
        # Accounts
        '>账号管理<': f'>{t("accounts.title")}<',
        '>在线登录<': f'>{t("accounts.onlineLogin")}<',
        '>远程登录链接<': f'>{t("accounts.remoteLogin")}<',
        '>扫描 Token<': f'>{t("accounts.scan")}<',
        '>手动添加<': f'>{t("accounts.manualAdd")}<',
        '>导出账号<': f'>{t("accounts.exportAccounts")}<',
        '>导入账号<': f'>{t("accounts.importAccounts")}<',
        '>刷新 Token<': f'>{t("accounts.refreshAll")}<',
        '>选择登录方式 <': f'>{t("accounts.selectLoginMethod")} <',
        '> 无痕/隐私模式打开': f'> {t("accounts.incognitoMode")}',
        '>选择浏览器：<': f'>{t("accounts.selectBrowser")}<',
        '>选择登录方式：<': f'>{t("accounts.selectLoginType")}<',
        '>Kiro 在线登录 <': f'>{t("accounts.kiroOnlineLogin")} <',
        '>取消<': f'>{t("common.cancel")}<',
        '>远程登录链接 <': f'>{t("accounts.remoteLogin")} <',
        '>手动添加 Token <': f'>{t("accounts.manualAddToken")} <',
        '>账号名称<': f'>{t("accounts.accountName")}<',
        'placeholder="我的账号"': f'placeholder="{t("accounts.myAccount")}"',
        '>Access Token *<': f'>{t("accounts.accessToken")}<',
        'placeholder="粘贴 accessToken..."': f'placeholder="{t("accounts.pasteAccessToken")}"',
        '>Refresh Token（可选）<': f'>{t("accounts.refreshTokenOptional")}<',
        'placeholder="粘贴 refreshToken..."': f'placeholder="{t("accounts.pasteRefreshToken")}"',
        '>Token 可从 ~/.aws/sso/cache/ 目录下的 JSON 文件中获取<': f'>{t("accounts.tokenHint")}<',
        '>添加账号<': f'>{t("accounts.add")}<',
        '>扫描结果<': f'>{t("accounts.scanResults")}<',
        # Logs
        '>请求日志 <': f'>{t("logs.title")} <',
        '>清空<': f'>{t("logs.clear")}<',
        '>时间<': f'>{t("logs.time")}<',
        '>模型<': f'>{t("logs.model")}<',
        '>账号<': f'>{t("logs.account")}<',
        '>状态<': f'>{"Status" if lang == "en" else "状态"}<',
        '>耗时<': f'>{t("logs.duration")}<',
        # Settings - Port
        '>服务端口<': f'>{t("settings.port")}<',
        '当前服务运行在端口': f'{"Current service running on port" if lang == "en" else "当前服务运行在端口"}',
        '。修改端口需要重启服务。': f'{". Changing port requires restart." if lang == "en" else "。修改端口需要重启服务。"}',
        '>复制重启命令<': f'>{"Copy Restart Command" if lang == "en" else "复制重启命令"}<',
        '💡 也可以使用启动器 UI 设置端口（双击 exe 或运行 python run.py）': f'💡 {"You can also set port via launcher UI (double-click exe or run python run.py)" if lang == "en" else "也可以使用启动器 UI 设置端口（双击 exe 或运行 python run.py）"}',
        # Settings - Rate Limit
        '>请求限速 <': f'>{"Rate Limiting" if lang == "en" else "请求限速"} <',
        '启用后会限制请求频率，并在遇到 429 错误时短暂冷却账号': f'{"When enabled, limits request frequency and briefly cools down accounts on 429 errors" if lang == "en" else "启用后会限制请求频率，并在遇到 429 错误时短暂冷却账号"}',
        '>启用限速<': f'>{"Enable Rate Limiting" if lang == "en" else "启用限速"}<',
        '（关闭时 429 错误不会导致账号冷却）': "(When off, 429 errors won't cooldown accounts)" if lang == "en" else "（关闭时 429 错误不会导致账号冷却）",
        '>最小请求间隔（秒）<': f'>{"Min Request Interval (sec)" if lang == "en" else "最小请求间隔（秒）"}<',
        '>每账号每分钟最大请求<': f'>{"Max Requests Per Minute Per Account" if lang == "en" else "每账号每分钟最大请求"}<',
        '>全局每分钟最大请求<': f'>{"Global Max Requests Per Minute" if lang == "en" else "全局每分钟最大请求"}<',
        '>429 冷却时间（秒）<': f'>{"429 Cooldown Time (sec)" if lang == "en" else "429 冷却时间（秒）"}<',
        # Settings - History
        '>历史消息管理 <': f'>{"History Management" if lang == "en" else "历史消息管理"} <',
        '处理 Kiro API 的输入长度限制（CONTENT_LENGTH_EXCEEDS_THRESHOLD 错误）': f'{"Handle Kiro API input length limits (CONTENT_LENGTH_EXCEEDS_THRESHOLD error)" if lang == "en" else "处理 Kiro API 的输入长度限制（CONTENT_LENGTH_EXCEEDS_THRESHOLD 错误）"}',
        '>启用的策略（可多选）：<': f'>{"Enabled Strategies (multi-select):" if lang == "en" else "启用的策略（可多选）："}<',
        '<strong>自动截断</strong> - 发送前优先保留最新上下文并摘要前文': f'<strong>{"Auto Truncate" if lang == "en" else "自动截断"}</strong> - {"Prioritize recent context before sending" if lang == "en" else "发送前优先保留最新上下文并摘要前文"}',
        '<strong>智能摘要</strong> - 用 AI 生成早期对话摘要（需额外 API 调用）': f'<strong>{"Smart Summary" if lang == "en" else "智能摘要"}</strong> - {"Use AI to summarize early conversations (requires extra API calls)" if lang == "en" else "用 AI 生成早期对话摘要（需额外 API 调用）"}',
        '<strong>错误重试</strong> - 遇到长度错误时截断后重试': f'<strong>{"Error Retry" if lang == "en" else "错误重试"}</strong> - {"Truncate and retry on length error" if lang == "en" else "遇到长度错误时截断后重试"}',
        '（推荐）': f'{"(Recommended)" if lang == "en" else "（推荐）"}',
        '<strong>预估检测</strong> - 发送前预估 token 数量': f'<strong>{"Pre-estimate" if lang == "en" else "预估检测"}</strong> - {"Estimate token count before sending" if lang == "en" else "发送前预估 token 数量"}',
        '>最大消息数<': f'>{"Max Messages" if lang == "en" else "最大消息数"}<',
        '>最大字符数<': f'>{"Max Characters" if lang == "en" else "最大字符数"}<',
        '>重试时保留消息数<': f'>{"Messages to Keep on Retry" if lang == "en" else "重试时保留消息数"}<',
        '>最大重试次数<': f'>{"Max Retries" if lang == "en" else "最大重试次数"}<',
        '>智能摘要选项：<': f'>{"Smart Summary Options:" if lang == "en" else "智能摘要选项："}<',
        '>保留最近消息数<': f'>{"Keep Recent Messages" if lang == "en" else "保留最近消息数"}<',
        '>触发摘要阈值（字符）<': f'>{"Summary Threshold (chars)" if lang == "en" else "触发摘要阈值（字符）"}<',
        '>摘要缓存<': f'>{"Summary Cache" if lang == "en" else "摘要缓存"}<',
        '>启用摘要缓存<': f'>{"Enable Summary Cache" if lang == "en" else "启用摘要缓存"}<',
        '>缓存刷新消息增量<': f'>{"Cache Refresh Message Delta" if lang == "en" else "缓存刷新消息增量"}<',
        '>缓存刷新字符增量<': f'>{"Cache Refresh Char Delta" if lang == "en" else "缓存刷新字符增量"}<',
        '>缓存最大复用秒数<': f'>{"Cache Max Age (sec)" if lang == "en" else "缓存最大复用秒数"}<',
        '>截断时添加警告信息<': f'>{"Add Warning on Truncate" if lang == "en" else "截断时添加警告信息"}<',
        # Logs - path header
        '>路径<': f'>{t("logs.path") if t("logs.path") != "logs.path" else "Path"}<',
        # Accounts - login methods
        '>登录方式<': f'>{"Login Methods" if lang == "en" else "登录方式"}<',
        '<strong>在线登录</strong> - 本机浏览器授权 | <strong>远程登录链接</strong> - 生成链接在其他机器授权': f'<strong>{"Online Login" if lang == "en" else "在线登录"}</strong> - {"Local browser auth" if lang == "en" else "本机浏览器授权"} | <strong>{"Remote Login Link" if lang == "en" else "远程登录链接"}</strong> - {"Generate link for other machines" if lang == "en" else "生成链接在其他机器授权"}',
        '<strong>扫描 Token</strong> - 从 Kiro IDE 扫描 | <strong>手动添加</strong> - 直接粘贴 Token': f'<strong>{"Scan Tokens" if lang == "en" else "扫描 Token"}</strong> - {"Scan from Kiro IDE" if lang == "en" else "从 Kiro IDE 扫描"} | <strong>{"Manual Add" if lang == "en" else "手动添加"}</strong> - {"Paste Token directly" if lang == "en" else "直接粘贴 Token"}',
        '<strong>导入导出</strong> - 跨机器迁移账号配置': f'<strong>{"Export/Import" if lang == "en" else "导入导出"}</strong> - {"Migrate configs across machines" if lang == "en" else "跨机器迁移账号配置"}',
        # API page
        '>API 端点<': f'>{"API Endpoints" if lang == "en" else "API 端点"}<',
        '>支持 OpenAI、Anthropic、Gemini 三种协议<': f'>{"Supports OpenAI, Anthropic, Gemini protocols" if lang == "en" else "支持 OpenAI、Anthropic、Gemini 三种协议"}<',
        '>OpenAI 协议<': f'>{"OpenAI Protocol" if lang == "en" else "OpenAI 协议"}<',
        '>Anthropic 协议<': f'>{"Anthropic Protocol" if lang == "en" else "Anthropic 协议"}<',
        '>Gemini 协议<': f'>{"Gemini Protocol" if lang == "en" else "Gemini 协议"}<',
        '>复制<': f'>{"Copy" if lang == "en" else "复制"}<',
        '>配置示例<': f'>{"Config Examples" if lang == "en" else "配置示例"}<',
        '模型: claude-sonnet-4.5': f'{"Model" if lang == "en" else "模型"}: claude-sonnet-4.5',
        '模型: gpt-4o': f'{"Model" if lang == "en" else "模型"}: gpt-4o',
        '>Claude Code 终端配置<': f'>{"Claude Code Terminal Setup" if lang == "en" else "Claude Code 终端配置"}<',
        '>Claude Code 终端版需要配置 <code>~/.claude/settings.json</code> 才能跳过登录使用代理<': f'>{"Claude Code terminal requires" if lang == "en" else "Claude Code 终端版需要配置"} <code>~/.claude/settings.json</code> {"to skip login and use proxy" if lang == "en" else "才能跳过登录使用代理"}<',
        '>临时生效（当前终端）<': f'>{"Temporary (Current Terminal)" if lang == "en" else "临时生效（当前终端）"}<',
        '>复制命令<': f'>{"Copy Command" if lang == "en" else "复制命令"}<',
        '>永久生效（推荐，写入配置文件）<': f'>{"Permanent (Recommended, write to config)" if lang == "en" else "永久生效（推荐，写入配置文件）"}<',
        '>清除配置<': f'>{"Clear Config" if lang == "en" else "清除配置"}<',
        '>模型映射<': f'>{"Model Mapping" if lang == "en" else "模型映射"}<',
        '>支持多种模型名称，自动映射到 Kiro 模型<': f'>{"Supports multiple model names, auto-mapped to Kiro models" if lang == "en" else "支持多种模型名称，自动映射到 Kiro 模型"}<',
        '>Kiro 模型<': f'>{"Kiro Model" if lang == "en" else "Kiro 模型"}<',
        '>能力<': f'>{"Capability" if lang == "en" else "能力"}<',
        '>可用名称<': f'>{"Available Names" if lang == "en" else "可用名称"}<',
        '⭐⭐⭐ 推荐': f'⭐⭐⭐ {"Recommended" if lang == "en" else "推荐"}',
        '⭐⭐⭐⭐ 默认': f'⭐⭐⭐⭐ {"Default" if lang == "en" else "默认"}',
        '⭐⭐⭐⭐ 更强': f'⭐⭐⭐⭐ {"Stronger" if lang == "en" else "更强"}',
        '⚡ 快速': f'⚡ {"Fast" if lang == "en" else "快速"}',
        '⭐⭐⭐⭐⭐ 最强': f'⭐⭐⭐⭐⭐ {"Strongest" if lang == "en" else "最强"}',
        '🤖 自动': f'🤖 {"Auto" if lang == "en" else "自动"}',
        '>💡 可直接使用 claude-sonnet-4.5、auto 或任意映射名称<': f'>💡 {"Use claude-sonnet-4.5, auto, or any mapped name directly" if lang == "en" else "可直接使用 claude-sonnet-4.5、auto 或任意映射名称"}<',
        # Settings - Strategy explanation box
        '<strong>策略说明：</strong>': f'<strong>{"Strategy Guide:" if lang == "en" else "策略说明："}</strong>',
        '• <strong>自动截断</strong>：每次请求前优先保留最新上下文并摘要前文，必要时按数量/字符截断': f'• <strong>{"Auto Truncate" if lang == "en" else "自动截断"}</strong>{"：" if lang == "zh" else ": "}{"Prioritize recent context, truncate by count/chars when needed" if lang == "en" else "每次请求前优先保留最新上下文并摘要前文，必要时按数量/字符截断"}',
        '• <strong>智能摘要</strong>：用 AI 生成早期对话摘要，保留关键信息（需额外 API 调用，增加延迟）': f'• <strong>{"Smart Summary" if lang == "en" else "智能摘要"}</strong>{"：" if lang == "zh" else ": "}{"Use AI to summarize early conversations (extra API call, adds latency)" if lang == "en" else "用 AI 生成早期对话摘要，保留关键信息（需额外 API 调用，增加延迟）"}',
        '• <strong>错误重试</strong>：收到长度超限错误后，截断历史消息并自动重试': f'• <strong>{"Error Retry" if lang == "en" else "错误重试"}</strong>{"：" if lang == "zh" else ": "}{"Truncate and auto-retry on length error" if lang == "en" else "收到长度超限错误后，截断历史消息并自动重试"}',
        '• <strong>预估检测</strong>：发送前估算 token 数量，超过阈值则预先截断': f'• <strong>{"Pre-estimate" if lang == "en" else "预估检测"}</strong>{"：" if lang == "zh" else ": "}{"Estimate tokens before sending, pre-truncate if exceeds" if lang == "en" else "发送前估算 token 数量，超过阈值则预先截断"}',
        '推荐组合：<strong>错误重试</strong>（默认）或 <strong>智能摘要 + 错误重试</strong>': f'{"Recommended: " if lang == "en" else "推荐组合："}<strong>{"Error Retry" if lang == "en" else "错误重试"}</strong>{"(default) or " if lang == "en" else "（默认）或 "}<strong>{"Smart Summary + Error Retry" if lang == "en" else "智能摘要 + 错误重试"}</strong>',
        # API page - comments and tips
        '# 写入 Claude Code 配置文件': f'# {"Write to Claude Code config file" if lang == "en" else "写入 Claude Code 配置文件"}',
        '# 删除 Claude Code 配置': f'# {"Delete Claude Code config" if lang == "en" else "删除 Claude Code 配置"}',
        '使用 <code>ANTHROPIC_AUTH_TOKEN</code> + <code>CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1</code> 可跳过登录': f'{"Use " if lang == "en" else "使用 "}<code>ANTHROPIC_AUTH_TOKEN</code> + <code>CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1</code> {"to skip login" if lang == "en" else "可跳过登录"}',
    }
    
    # 组装并翻译 HTML
    html_content = HTML_HELP + HTML_FLOWS + HTML_MONITOR + HTML_ACCOUNTS + HTML_LOGS + HTML_API + HTML_SETTINGS
    for zh, translated in translations.items():
        html_content = html_content.replace(zh, translated)
    
    html_body = html_header + html_content
    
    return f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>KiroGate - API Gateway</title>
<link rel="icon" type="image/svg+xml" href="/assets/icon.svg">
<style>
{CSS_STYLES}
</style>
</head>
<body>
<div class="container">
{html_body}
<div class="footer">KiroGate v2.12.51522 · Powered by Kiro API</div>
</div>
<script>
{js_i18n}
{JS_SCRIPTS}
</script>
</body>
</html>'''


# 保持向后兼容 - 默认中文页面
HTML_PAGE = get_html_page() if False else f'''<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>KiroGate - API Gateway</title>
<link rel="icon" type="image/svg+xml" href="/assets/icon.svg">
<style>
{CSS_STYLES}
</style>
</head>
<body>
<div class="container">
{HTML_BODY}
<div class="footer">KiroGate v2.12.51522 · Powered by Kiro API</div>
</div>
<script>
{JS_SCRIPTS}
</script>
</body>
</html>'''

