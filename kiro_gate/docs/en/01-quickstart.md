# Quick Start

## Installation

### Option 1: Download Pre-built Binary

Download the package for your platform from [Releases](https://github.com/petehsu/KiroGate/releases):

- **Windows**: `kiro-gate-windows.zip`
- **macOS**: `kiro-gate-macos.zip`
- **Linux**: `kiro-gate-linux.tar.gz`

Extract and double-click to run.

### Option 2: Run from Source

```bash
# Clone the project
git clone https://github.com/petehsu/KiroGate.git
cd KiroGate

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run (default port 8080)
python run.py

# Specify port
python run.py 8081
```

After startup, open http://localhost:8080 in your browser.

---

## Get Kiro Account

KiroGate needs Kiro account tokens to work. Two ways to get them:

### Option 1: Online Login (Recommended)

1. Open Web UI, click "Accounts" tab
2. Click "Online Login" button
3. Choose login method:
   - **Google** - Use Google account
   - **GitHub** - Use GitHub account
   - **AWS** - Use AWS Builder ID
4. Complete authorization in the browser popup
5. Account is automatically added to the proxy

### Option 2: Scan Local Tokens

If you've already logged into Kiro IDE:

1. Open Kiro IDE, make sure you're logged in
2. Return to Web UI, click "Scan Tokens"
3. System scans `~/.aws/sso/cache/` directory
4. Select token files to add

---

## Configure AI Client

### Claude Code (VSCode Plugin)

This is the recommended method. Tool calling has been verified to work.

1. Install Claude Code plugin
2. Open settings, add custom Provider:

```
Name: KiroGate
API Provider: Anthropic
API Key: any (any value works)
Base URL: http://localhost:8080
Model: claude-sonnet-4.5
```

3. Select KiroGate as current Provider

### Codex CLI

OpenAI official command line tool.

```bash
# Install
npm install -g @openai/codex

# Configure (~/.codex/config.toml)
model = "gpt-4o"
model_provider = "kiro"

[model_providers.kiro]
name = "KiroGate"
base_url = "http://localhost:8080/v1"
```

### Other Compatible Clients

Any client supporting OpenAI or Anthropic API can be used:

- **Base URL**: `http://localhost:8080` or `http://localhost:8080/v1`
- **API Key**: Any value (proxy doesn't verify)
- **Model**: See model mapping table below

---

## Model Mapping

| Kiro Model | Capability | Available Names |
|-----------|------|---------------------|
| `claude-sonnet-4.5` | ⭐⭐⭐⭐ Default | `sonnet`, `gpt-4o`, `gpt-4`, `gpt-4-turbo`, `o1-mini`, `claude-3-5-sonnet-*`, `claude-3-sonnet-*`, `gemini-1.5-pro`, `gemini-1.5-flash`, `gemini-2.0-flash` |
| `claude-haiku-4.5` | ⚡ Fast | `haiku`, `gpt-4o-mini`, `gpt-3.5-turbo`, `claude-3-5-haiku-*`, `claude-3-haiku-*` |
| `claude-opus-4.5` | ⭐⭐⭐⭐⭐ Strongest | `opus`, `o1`, `o1-preview`, `claude-3-opus-*`, `claude-4-opus`, `gemini-2.0-flash-thinking` |
| `auto` | 🤖 Auto | `auto` |

### Recommended Configuration by Client

| Client | Recommended Model | Actual Model Used |
|--------|-----------|---------|
| Claude Code | `claude-sonnet-4.5` or `auto` | Kiro native model name |
| Codex CLI | `gpt-4o` | Maps to claude-sonnet-4.5 |
| Gemini CLI | `gemini-1.5-pro` | Maps to claude-sonnet-4.5 |
| Other OpenAI clients | `gpt-4o` | Maps to claude-sonnet-4.5 |

> 💡 **Tip**: Use the default `claude-sonnet-4.5`, or let `auto` choose a model.
