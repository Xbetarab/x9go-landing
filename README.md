# Multi-Account Telegram Automation & Engagement Engine

A high-performance Python-based automation tool for Telegram using the MTProto API (via Telethon). Manages multiple user accounts simultaneously to automate group posting and private message (DM) interactions.

## Features

- **Multi-Account Session Management** – Handle multiple `.session` files with concurrent async execution
- **Proxy Support** – SOCKS5/HTTP proxy per account to prevent IP-based rate limiting
- **Automated Posting** – Post to target groups with randomized or sequential message rotation
- **Auto-Responder DM Engine** – Listen for incoming PMs, reply with greetings or keyword-based responses
- **Anti-Ban Safety** – FloodWait auto-pause, human-like jitter, global kill-switch
- **CLI Dashboard** – Interactive menu with real-time Rich logging

## Project Structure

```
telegram-automation-engine/
├── main.py                          # Entry point
├── requirements.txt
├── config/
│   └── default_config.yaml          # Main configuration file
├── sessions/                        # .session files stored here
└── telegram_engine/
    ├── __init__.py
    ├── cli.py                       # CLI dashboard
    ├── modules/
    │   ├── engine.py                # Core orchestrator & kill-switch
    │   ├── poster.py                # Automated posting module
    │   ├── responder.py             # Auto-responder DM engine
    │   └── session_manager.py       # Multi-account session manager
    └── utils/
        ├── config_loader.py         # YAML config loader & validator
        └── logger.py                # Rich-based logging
```

## Setup

### 1. Prerequisites

- Python 3.10+
- A Telegram account (one or more)

### 2. Obtain API Credentials

1. Go to [https://my.telegram.org/apps](https://my.telegram.org/apps)
2. Log in with your Telegram phone number
3. Create a new application (any name/description)
4. Note down your **API ID** (integer) and **API Hash** (string)

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure

Edit `config/default_config.yaml`:

```yaml
api_id: 12345678
api_hash: "your_api_hash_here"

accounts:
  - session_name: "account1"
    phone: "+1234567890"
    proxy: null  # or { type: "socks5", host: "127.0.0.1", port: 1080 }

target_groups:
  - "https://t.me/your_group"

messages:
  - "Hello from the automation engine!"
  - "Check out our latest update!"
```

See the config file for all available options including posting mode, intervals, auto-responder keywords, and safety settings.

### 5. Authorize Sessions

On first run, each account will prompt you for the verification code sent to your phone:

```bash
python main.py
```

Select **option 1** to start the engine. You'll be prompted:

```
[account1] Enter the code sent to +1234567890: 12345
```

If 2FA is enabled, you'll also be asked for your password. The `.session` file is saved in `sessions/` for future runs.

## Usage

```bash
# Start with default config
python main.py

# Start with a custom config file
python main.py -c path/to/my_config.yaml
```

### CLI Menu Options

| Option | Description |
|--------|-------------|
| 1 | Start all modules (posting + auto-responder) |
| 2 | Start posting module only |
| 3 | Start auto-responder only |
| 4 | View account session status |
| 5 | Reload configuration |
| 0 | Exit |

### Global Kill-Switch

Press **Ctrl+C** at any time or send `SIGTERM` to immediately stop all active tasks across all accounts.

## Configuration Reference

### Posting Modes

- **`random`** – Messages are shuffled; each message is sent once before the cycle repeats
- **`sequential`** – Messages are sent in order from first to last, then repeat

### Auto-Responder

- **Default Greeting** – Sent when no keyword rules match an incoming DM
- **Keyword Responses** – Define keyword lists and corresponding replies; first match wins

### Safety Features

| Feature | Description |
|---------|-------------|
| `flood_wait_auto_pause` | Auto-pause when Telegram sends FloodWaitError |
| `max_flood_wait_seconds` | Maximum wait time to tolerate; exceeding stops the account |
| `human_like_jitter` | Adds ±N second variance to posting intervals |

### Proxy Configuration

Per-account proxy support (SOCKS5, SOCKS4, HTTP):

```yaml
accounts:
  - session_name: "account1"
    phone: "+1234567890"
    proxy:
      type: "socks5"
      host: "proxy.example.com"
      port: 1080
      username: "user"      # optional
      password: "pass"      # optional
```

## Important Notes

- **Rate Limits**: Telegram enforces strict rate limits. Use appropriate intervals (60s+ recommended) and enable jitter.
- **Session Security**: `.session` files contain auth tokens. Keep them secure and never share them.
- **Terms of Service**: Use this tool responsibly and in compliance with Telegram's Terms of Service.
